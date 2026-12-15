
-- ============================================================
-- Reasoning Asset Store (RAS)
-- Standard Observation Views v0.1.0
--
-- Organization: Kazene Research Institute
-- Target: PostgreSQL 15+
-- Status: Experimental
--
-- Prerequisites:
--   1. sql/schema.sql
--   2. sql/constraints.sql
--   3. sql/indexes.sql
--
-- Standard views:
--   v_latest_entry
--   v_active_entry
--   v_review_queue
--   v_usage_summary
--   v_resource_savings
--   v_verification_history
--   v_metabolism_history
--   v_dependency_graph
--
-- Design principles:
--   - Storage is not verification.
--   - Active state is not universal eligibility.
--   - Historical certificates are immutable snapshots.
--   - Unknown values must remain unknown.
--   - Corrected observations must not be double-counted.
--   - Resource accounting requires compatible measurements.
--   - Observation views do not authorize execution.
-- ============================================================

BEGIN;


-- ============================================================
-- 1. LATEST REASONING ASSET
--
-- View: v_latest_entry
--
-- Select one latest stored version per logical asset.
--
-- Important:
--   Latest does not mean verified.
--   Latest does not mean active.
--   Latest does not mean eligible.
--
-- No automatic fallback to an older active version.
-- ============================================================

CREATE VIEW v_latest_entry AS

WITH ranked_entries AS (

    SELECT
        e.*,

        ROW_NUMBER() OVER (
            PARTITION BY e.asset_id
            ORDER BY e.version DESC
        ) AS version_rank,

        COUNT(*) OVER (
            PARTITION BY e.asset_id
        ) AS version_count

    FROM sie_entry e

)

SELECT
    e.id AS record_id,

    e.asset_id,
    e.version,
    e.version_count,

    e.type,
    e.title,
    e.summary,
    e.problem_statement,
    e.conclusion,

    e.confidence,
    e.applicability,
    e.permissions,

    e.creator,
    e.source_type,
    e.origin_created_at,

    e.validation_status,
    e.metabolic_status,
    e.state_revision,

    e.review_required,
    e.last_verified_at,
    e.review_due_at,
    e.finalized_at,

    e.created_at,
    e.updated_at,

    e.validation_status = 'verified'
        AS is_verified,

    e.metabolic_status = 'active'
        AS is_active,

    e.finalized_at IS NOT NULL
        AS is_finalized,

    CASE

        WHEN e.review_due_at IS NULL
            THEN NULL

        ELSE e.review_due_at <= statement_timestamp()

    END AS review_deadline_reached

FROM ranked_entries e

WHERE e.version_rank = 1;


-- ============================================================
-- 2. ACTIVE REASONING CANDIDATES
--
-- View: v_active_entry
--
-- Local operational prefilter.
--
-- This view excludes expired, globally blocked and
-- review-required assets.
--
-- Context-specific restrictions, certificate freshness,
-- mandatory assumptions and dependency eligibility
-- require further evaluation.
--
-- All stored versions may appear in this view.
-- ============================================================

CREATE VIEW v_active_entry AS

SELECT
    e.id AS record_id,

    e.asset_id,
    e.version,

    e.type,
    e.title,
    e.summary,

    e.confidence,
    e.applicability,
    e.permissions,

    e.validation_status,
    e.metabolic_status,
    e.state_revision,

    e.last_verified_at,
    e.review_due_at,

    c.certificate_id
        AS latest_candidate_certificate_id,

    c.context_id
        AS certificate_context_id,

    c.policy_id,
    c.policy_version,

    c.formula_profile,
    c.formula_version,

    c.recorded_at
        AS certificate_recorded_at,

    restrictions.open_restriction_count,

    restrictions.has_scoped_restriction,

    (
        NOT EXISTS (
            SELECT 1
            FROM sie_entry newer
            WHERE newer.asset_id = e.asset_id
              AND newer.version > e.version
        )
    ) AS is_latest_version,

    'local-prefilter'::TEXT
        AS eligibility_stage,

    TRUE
        AS requires_vgs_evaluation,

    e.created_at,
    e.updated_at

FROM sie_entry e

-- Select a candidate certificate for discovery only.
-- It is not necessarily applicable to the next request.

JOIN LATERAL (

    SELECT
        v.certificate_id,
        v.context_id,
        v.policy_id,
        v.policy_version,
        v.formula_profile,
        v.formula_version,
        v.recorded_at

    FROM sie_validation_event v

    WHERE v.entry_id = e.id

      AND v.event_type = 'verification_decision'

      AND v.result = 'pass'

      AND v.certificate_id IS NOT NULL

      AND v.critical_falsification IS FALSE

      AND v.certificate ->> 'evaluation_basis'
            = 'empirical'

      AND v.certificate ->> 'evaluation_mode'
            = 'standard'

      AND v.certificate
            -> 'decision'
            ->> 'status' = 'eligible'

      AND v.certificate
            -> 'decision'
            ->> 'authorized_reuse_mode' = 'normal'

      AND v.recorded_at <= statement_timestamp()

      AND ras_validation_observation_is_current(v.id)

      AND NOT EXISTS (

          SELECT 1

          FROM sie_validation_event newer

          WHERE newer.entry_id = v.entry_id

            AND newer.recorded_at
                <= statement_timestamp()

            AND (
                newer.certificate
                    -> 'provenance'
                    -> 'supersedes_certificate_refs'
            ) ? v.certificate_id::TEXT

      )

    ORDER BY
        v.recorded_at DESC,
        v.id DESC

    LIMIT 1

) c ON TRUE

CROSS JOIN LATERAL (

    SELECT

        COUNT(*) AS open_restriction_count,

        COALESCE(

            BOOL_OR(
                r.scope ->> 'scope_type'
                    IN ('asset-wide', 'unresolved')
            ),

            FALSE

        ) AS has_global_restriction,

        COALESCE(

            BOOL_OR(
                r.scope ->> 'scope_type'
                    IN ('context', 'component')
            ),

            FALSE

        ) AS has_scoped_restriction

    FROM ras_open_restrictions(e.id) r

) restrictions

WHERE e.validation_status = 'verified'

  AND e.metabolic_status = 'active'

  AND e.finalized_at IS NOT NULL

  AND e.review_required = FALSE

  AND e.permissions -> 'normal_reuse'
        = 'true'::JSONB

  AND e.review_due_at IS NOT NULL

  AND e.review_due_at > statement_timestamp()

  AND restrictions.has_global_restriction = FALSE;


-- ============================================================
-- 3. REVIEW AND MAINTENANCE QUEUE
--
-- View: v_review_queue
--
-- Derived maintenance candidates.
-- This is not a durable task queue.
--
-- P0: Immediate protection and integrity investigation
-- P1: Mandatory reevaluation
-- P2: Discretionary maintenance
--
-- The view does not automatically modify asset state.
-- ============================================================

CREATE VIEW v_review_queue AS

WITH observations AS (

    SELECT
        e.id AS record_id,

        e.asset_id,
        e.version,

        e.type,
        e.title,

        e.validation_status,
        e.metabolic_status,
        e.state_revision,

        e.review_required,
        e.last_verified_at,
        e.review_due_at,
        e.finalized_at,

        e.created_at,
        e.updated_at,

        usage_history.last_executed_reuse_at,

        usage_history.executed_reuse_count,

        COALESCE(
            usage_history.last_executed_reuse_at,
            e.finalized_at,
            e.created_at
        ) AS inactivity_reference_at,

        restrictions.open_restriction_count,

        restrictions.has_global_restriction,

        protection.unprotected_critical_count

    FROM sie_entry e

    CROSS JOIN LATERAL (

        SELECT

            MAX(u.occurred_at)
                AS last_executed_reuse_at,

            COUNT(*)
                AS executed_reuse_count

        FROM sie_usage u

        WHERE u.entry_id = e.id

          AND u.reuse_type IN ('full', 'partial')

          AND u.outcome_basis = 'empirical'

          AND u.recorded_at <= statement_timestamp()

          AND ras_usage_observation_is_current(u.id)

    ) usage_history

    CROSS JOIN LATERAL (

        SELECT

            COUNT(*) AS open_restriction_count,

            COALESCE(

                BOOL_OR(
                    r.scope ->> 'scope_type'
                        IN ('asset-wide', 'unresolved')
                ),

                FALSE

            ) AS has_global_restriction

        FROM ras_open_restrictions(e.id) r

    ) restrictions

    CROSS JOIN LATERAL (

        SELECT COUNT(*) AS unprotected_critical_count

        FROM sie_validation_event v

        WHERE v.entry_id = e.id

          AND v.critical_falsification IS TRUE

          AND v.recorded_at <= statement_timestamp()

          AND NOT EXISTS (

              SELECT 1

              FROM sie_metabolism_event m

              WHERE m.entry_id = v.entry_id

                AND m.validation_event_ref = v.id

                AND m.event_type = 'invalidation'

                AND m.payload ->> 'restriction_action'
                    = 'block'

                AND m.payload -> 'critical_falsification'
                    = 'true'::JSONB

                AND m.payload ->> 'priority_class'
                    = 'P0'

                AND m.payload -> 'scope'
                    = v.payload -> 'affected_scope'

          )

    ) protection

),

review_flags AS (

    SELECT
        o.*,

        CASE

            WHEN o.review_due_at IS NULL
                THEN FALSE

            ELSE o.review_due_at
                <= statement_timestamp()

        END AS deadline_reached,

        (
            o.validation_status = 'verified'

            AND (
                o.last_verified_at IS NULL
                OR o.review_due_at IS NULL
            )

        ) AS review_metadata_unresolved,

        -- UTC calendar-year calculation.
        -- Three years is the v0.1 reference policy value.
        -- This is an archival candidate, not authorization.

        (
            (
                (
                    o.inactivity_reference_at
                        AT TIME ZONE 'UTC'
                ) + INTERVAL '3 years'
            ) AT TIME ZONE 'UTC'
        ) <= statement_timestamp()

            AS inactivity_threshold_reached,

        CASE

            WHEN o.last_verified_at IS NULL
                THEN NULL

            WHEN o.last_verified_at
                    > statement_timestamp()
                THEN NULL

            ELSE

                EXTRACT(
                    EPOCH FROM (
                        statement_timestamp()
                        - o.last_verified_at
                    )
                ) / 86400::NUMERIC

        END AS verification_age_days

    FROM observations o

),

classified AS (

    SELECT
        f.*,

        ARRAY_REMOVE(

            ARRAY[

                CASE

                    WHEN f.unprotected_critical_count > 0

                    THEN 'CRITICAL_RESTRICTION_MISSING'

                END,

                CASE

                    WHEN f.metabolic_status = 'active'
                         AND f.has_global_restriction

                    THEN 'ACTIVE_GLOBAL_RESTRICTION_CONFLICT'

                END,

                CASE

                    WHEN f.review_required

                    THEN 'REVIEW_REQUIRED'

                END,

                CASE

                    WHEN f.deadline_reached

                    THEN 'REVIEW_DEADLINE_REACHED'

                END,

                CASE

                    WHEN f.review_metadata_unresolved

                    THEN 'REVIEW_METADATA_UNRESOLVED'

                END,

                CASE

                    WHEN f.validation_status = 'candidate'

                    THEN 'VERIFICATION_PENDING'

                END,

                CASE

                    WHEN f.validation_status = 'review'

                    THEN 'VERIFICATION_IN_PROGRESS'

                END,

                CASE

                    WHEN f.metabolic_status = 'stale'

                    THEN 'STALE_ASSET'

                END,

                CASE

                    WHEN f.open_restriction_count > 0

                    THEN 'OPEN_RESTRICTION_REVIEW'

                END,

                CASE

                    WHEN f.inactivity_threshold_reached

                         AND f.metabolic_status NOT IN (
                             'archived',
                             'obsolete'
                         )

                    THEN 'INACTIVITY_ARCHIVAL_CANDIDATE'

                END

            ]::TEXT[],

            NULL::TEXT

        ) AS reason_codes

    FROM review_flags f

)

SELECT
    c.*,

    CASE

        WHEN c.unprotected_critical_count > 0

             OR (
                 c.metabolic_status = 'active'
                 AND c.has_global_restriction
             )

            THEN 'P0'

        WHEN c.review_required

             OR c.deadline_reached

             OR c.review_metadata_unresolved

             OR c.validation_status IN (
                 'candidate',
                 'review'
             )

             OR c.metabolic_status = 'stale'

             OR c.open_restriction_count > 0

            THEN 'P1'

        ELSE 'P2'

    END AS priority_class,

    CASE

        WHEN c.unprotected_critical_count > 0

             OR (
                 c.metabolic_status = 'active'
                 AND c.has_global_restriction
             )

            THEN 0

        WHEN c.review_required

             OR c.deadline_reached

             OR c.review_metadata_unresolved

             OR c.validation_status IN (
                 'candidate',
                 'review'
             )

             OR c.metabolic_status = 'stale'

             OR c.open_restriction_count > 0

            THEN 1

        ELSE 2

    END AS priority_rank,

    'VGS-DEFAULT-001'::TEXT AS reference_policy_id,

    '0.1.0'::TEXT AS reference_policy_version,

    TRUE AS requires_authorized_maintenance,

    TRUE AS requires_usage_history_confirmation,

    statement_timestamp() AS observed_at

FROM classified c

WHERE CARDINALITY(c.reason_codes) > 0

  AND (

      c.metabolic_status NOT IN (
          'archived',
          'obsolete'
      )

      OR c.unprotected_critical_count > 0

      OR c.review_required

  );


-- ============================================================
-- 4. USAGE SUMMARY
--
-- View: v_usage_summary
--
-- Aggregate current, non-superseded usage observations.
--
-- Population dimensions are preserved:
--   exact record
--   context
--   policy
--   reuse mode
--   reuse type
--   outcome basis
--   outcome criteria
--   component selection
--
-- The calculated UR is a candidate arithmetic ratio.
-- Full VGS population validation remains mandatory.
-- ============================================================

CREATE VIEW v_usage_summary AS

WITH current_usage AS (

    SELECT u.*

    FROM sie_usage u

    WHERE u.recorded_at <= statement_timestamp()

      AND ras_usage_observation_is_current(u.id)

),

aggregated AS (

    SELECT

        u.entry_id AS record_id,

        u.context_id,

        u.policy_id,
        u.policy_version,

        u.reuse_mode,
        u.reuse_type,

        u.outcome_basis,
        u.outcome_criteria,

        u.component_refs,

        COUNT(*) AS observation_count,

        COUNT(*) FILTER (

            WHERE u.reuse_type IN (
                'full',
                'partial'
            )

        ) AS executed_count,

        COUNT(*) FILTER (

            WHERE u.reuse_type IN (
                'full',
                'partial'
            )

              AND u.outcome = 'success'

        ) AS successful_usage,

        COUNT(*) FILTER (

            WHERE u.reuse_type IN (
                'full',
                'partial'
            )

              AND u.outcome = 'failure'

        ) AS failed_usage,

        COUNT(*) FILTER (

            WHERE u.reuse_type IN (
                'full',
                'partial'
            )

              AND u.outcome = 'unknown'

        ) AS unknown_usage,

        COUNT(*) FILTER (

            WHERE u.reuse_type = 'rejected'

              AND u.metadata ->> 'decision_status'
                    = 'rejected'

        ) AS rejected_usage,

        COUNT(*) FILTER (

            WHERE u.reuse_type = 'rejected'

              AND u.metadata ->> 'decision_status'
                    = 'deferred'

        ) AS deferred_usage,

        COUNT(*) FILTER (

            WHERE u.reuse_type = 'rejected'

              AND (

                  u.metadata ->> 'decision_status'
                      IS NULL

                  OR u.metadata ->> 'decision_status'
                      NOT IN ('rejected', 'deferred')

              )

        ) AS unresolved_rejection_classification,

        MIN(u.occurred_at)
            AS first_observation_at,

        MAX(u.occurred_at)
            AS last_observation_at,

        MAX(u.occurred_at) FILTER (

            WHERE u.reuse_type IN (
                'full',
                'partial'
            )

        ) AS last_executed_reuse_at

    FROM current_usage u

    GROUP BY

        u.entry_id,
        u.context_id,
        u.policy_id,
        u.policy_version,
        u.reuse_mode,
        u.reuse_type,
        u.outcome_basis,
        u.outcome_criteria,
        u.component_refs

)

SELECT

    a.record_id,

    e.asset_id,
    e.version,
    e.title,

    a.context_id,

    a.policy_id,
    a.policy_version,

    a.reuse_mode,
    a.reuse_type,

    a.outcome_basis,
    a.outcome_criteria,
    a.component_refs,

    a.observation_count,
    a.executed_count,

    a.successful_usage,
    a.failed_usage,
    a.unknown_usage,

    a.rejected_usage,
    a.deferred_usage,
    a.unresolved_rejection_classification,

    a.successful_usage + a.failed_usage
        AS known_usage_outcomes,

    CASE

        WHEN a.reuse_type = 'rejected'
            THEN NULL

        ELSE

            a.successful_usage::NUMERIC

            / NULLIF(
                a.successful_usage::NUMERIC
                + a.failed_usage::NUMERIC,
                0
            )

    END AS usage_reliability_candidate,

    (
        a.outcome_basis = 'empirical'

        AND a.reuse_type = 'full'

        AND a.outcome_criteria IS NOT NULL

        AND a.outcome_criteria ~ '[^[:space:]]'

        AND a.policy_id = 'VGS-DEFAULT-001'

        AND a.policy_version = '0.1.0'

    ) IS TRUE AS default_empirical_population_candidate,

    (
        a.successful_usage::NUMERIC
        + a.failed_usage::NUMERIC
    ) >= 10 AS reference_minimum_usage_count_met,

    a.first_observation_at,
    a.last_observation_at,
    a.last_executed_reuse_at,

    FALSE AS population_validated,

    TRUE AS requires_population_validation

FROM aggregated a

JOIN sie_entry e
    ON e.id = a.record_id;


-- ============================================================
-- 5. RESOURCE SAVINGS
--
-- View: v_resource_savings
--
-- Aggregate resource observations within matching declared
-- resource units, accounting contexts and measurement classes.
--
-- Successful reuse is kept separate from failed reuse.
-- Simulation is kept separate from empirical outcomes.
--
-- Numerical comparability is not established solely by
-- grouping equal accounting-context JSON values.
--
-- All savings remain candidate accounting results.
-- ============================================================

CREATE VIEW v_resource_savings AS

WITH current_usage AS (

    SELECT u.*

    FROM sie_usage u

    WHERE u.recorded_at <= statement_timestamp()

      AND ras_usage_observation_is_current(u.id)

),

aggregated AS (

    SELECT

        u.entry_id AS record_id,

        u.context_id,

        u.policy_id,
        u.policy_version,

        u.reuse_mode,
        u.reuse_type,

        u.outcome,
        u.outcome_basis,
        u.outcome_criteria,

        u.component_refs,

        u.cost_unit,
        u.measurement_type,
        u.accounting_context,

        COUNT(*) AS observation_count,

        COUNT(*) FILTER (

            WHERE u.baseline_cost IS NOT NULL

              AND u.actual_cost IS NOT NULL

              AND u.cost_unit IS NOT NULL

              AND u.measurement_type IS NOT NULL

              AND u.accounting_context IS NOT NULL

        ) AS paired_cost_count,

        COUNT(*) FILTER (

            WHERE u.actual_cost IS NOT NULL

        ) AS known_actual_cost_count,

        -- Sum paired measurements only.

        SUM(u.baseline_cost) FILTER (

            WHERE u.baseline_cost IS NOT NULL

              AND u.actual_cost IS NOT NULL

              AND u.cost_unit IS NOT NULL

              AND u.measurement_type IS NOT NULL

              AND u.accounting_context IS NOT NULL

        ) AS paired_baseline_cost,

        SUM(u.actual_cost) FILTER (

            WHERE u.baseline_cost IS NOT NULL

              AND u.actual_cost IS NOT NULL

              AND u.cost_unit IS NOT NULL

              AND u.measurement_type IS NOT NULL

              AND u.accounting_context IS NOT NULL

        ) AS paired_actual_cost,

        SUM(u.actual_cost)
            AS known_actual_cost_total,

        MIN(u.occurred_at)
            AS first_observation_at,

        MAX(u.occurred_at)
            AS last_observation_at

    FROM current_usage u

    GROUP BY

        u.entry_id,
        u.context_id,
        u.policy_id,
        u.policy_version,

        u.reuse_mode,
        u.reuse_type,
        u.outcome,
        u.outcome_basis,
        u.outcome_criteria,
        u.component_refs,

        u.cost_unit,
        u.measurement_type,
        u.accounting_context

)

SELECT

    a.record_id,

    e.asset_id,
    e.version,
    e.title,

    a.context_id,

    a.policy_id,
    a.policy_version,

    a.reuse_mode,
    a.reuse_type,

    a.outcome,
    a.outcome_basis,
    a.outcome_criteria,

    a.component_refs,

    a.cost_unit,
    a.measurement_type,
    a.accounting_context,

    a.observation_count,

    a.paired_cost_count,

    a.observation_count - a.paired_cost_count
        AS unpaired_cost_count,

    a.known_actual_cost_count,

    a.paired_baseline_cost,
    a.paired_actual_cost,

    a.known_actual_cost_total,

    -- Resource difference may be negative.
    -- Rejected decisions are not successful reuse savings.

    CASE

        WHEN a.reuse_type = 'rejected'
            THEN NULL

        WHEN a.paired_cost_count = 0
            THEN NULL

        ELSE

            a.paired_baseline_cost
            - a.paired_actual_cost

    END AS observed_resource_difference_candidate,

    -- Ratio of sums, not mean of individual ratios.

    CASE

        WHEN a.reuse_type = 'rejected'
            THEN NULL

        WHEN a.paired_cost_count = 0
            THEN NULL

        WHEN a.paired_baseline_cost <= 0
            THEN NULL

        ELSE

            (
                a.paired_baseline_cost
                - a.paired_actual_cost
            )

            / a.paired_baseline_cost

    END AS resource_reduction_rate_candidate,

    -- Successful reuse savings remain separate.

    CASE

        WHEN a.reuse_type IN ('full', 'partial')

             AND a.outcome = 'success'

             AND a.paired_cost_count > 0

        THEN

            a.paired_baseline_cost
            - a.paired_actual_cost

        ELSE NULL

    END AS successful_reuse_savings_candidate,

    a.paired_cost_count::NUMERIC

        / NULLIF(
            a.observation_count,
            0
        ) AS paired_cost_coverage,

    a.known_actual_cost_count::NUMERIC

        / NULLIF(
            a.observation_count,
            0
        ) AS actual_cost_coverage,

    a.paired_cost_count = a.observation_count
        AS all_cost_pairs_present,

    -- Complete lifecycle costs are not available
    -- from usage observations alone.

    NULL::NUMERIC AS net_resource_benefit,

    FALSE AS lifecycle_accounting_complete,

    FALSE AS measurement_comparability_validated,

    TRUE AS requires_accounting_validation,

    a.first_observation_at,
    a.last_observation_at

FROM aggregated a

JOIN sie_entry e
    ON e.id = a.record_id;


-- ============================================================
-- 6. VERIFICATION HISTORY
--
-- View: v_verification_history
--
-- Preserve every validation observation and certificate.
--
-- Corrected and superseded observations remain visible.
--
-- Historical result is distinct from current asset state.
-- ============================================================

CREATE VIEW v_verification_history AS

SELECT

    v.id AS event_id,

    v.entry_id AS record_id,

    e.asset_id,
    e.version,
    e.title,

    v.event_type,
    v.context_id,
    v.actor,

    v.evaluation_profile,

    v.policy_id,
    v.policy_version,

    v.formula_profile,
    v.formula_version,

    v.result,

    v.valid_trials,
    v.successful_trials,

    v.critical_falsification,

    v.evidence_level,
    v.evidence_quality,
    v.context_compatibility,

    CASE

        WHEN v.event_type = 'reproduction'

             AND v.valid_trials > 0

        THEN

            v.successful_trials::NUMERIC
            / v.valid_trials

        ELSE NULL

    END AS event_reproducibility_ratio,

    CASE

        WHEN v.event_type = 'falsification'

             AND v.valid_trials > 0

        THEN

            v.successful_trials::NUMERIC
            / v.valid_trials

        ELSE NULL

    END AS event_falsification_resistance_ratio,

    v.resource_cost,
    v.cost_unit,
    v.measurement_type,

    v.payload ->> 'outcome_basis'
        AS observation_basis,

    v.evaluated_state_revision,

    v.certificate_id,

    v.certificate ->> 'evaluation_mode'
        AS certificate_evaluation_mode,

    v.certificate ->> 'evaluation_basis'
        AS certificate_evaluation_basis,

    v.certificate -> 'scores'
        AS certificate_scores,

    v.certificate -> 'hard_gates'
        AS certificate_hard_gates,

    v.certificate -> 'observations'
        AS certificate_observations,

    v.certificate -> 'applicability'
        AS certificate_applicability,

    v.certificate -> 'review'
        AS certificate_review,

    v.certificate
        -> 'decision'
        ->> 'status'

        AS certificate_decision_status,

    v.certificate
        -> 'decision'
        ->> 'authorized_reuse_mode'

        AS certificate_candidate_reuse_mode,

    v.certificate
        -> 'review'
        ->> 'review_due_at'

        AS certificate_review_due_at,

    v.certificate
        ->> 'evaluated_at'

        AS certificate_evaluated_at,

    v.certificate
        ->> 'issued_at'

        AS certificate_issued_at,

    v.certificate
        -> 'provenance'
        -> 'supersedes_certificate_refs'

        AS supersedes_certificate_refs,

    v.supersedes_event_id,
    v.correction_reason,

    ras_validation_observation_is_current(v.id)
        AS is_current_observation,

    CASE

        WHEN v.certificate_id IS NULL

            THEN NULL

        ELSE EXISTS (

            SELECT 1

            FROM sie_validation_event newer

            WHERE newer.entry_id = v.entry_id

              AND newer.recorded_at
                    <= statement_timestamp()

              AND (

                  newer.certificate
                      -> 'provenance'
                      -> 'supersedes_certificate_refs'

              ) ? v.certificate_id::TEXT

        )

    END AS certificate_explicitly_superseded,

    -- Historical protection record exists.
    -- This does not imply the restriction remains open.

    CASE

        WHEN v.critical_falsification IS DISTINCT FROM TRUE

            THEN NULL

        ELSE EXISTS (

            SELECT 1

            FROM sie_metabolism_event m

            WHERE m.entry_id = v.entry_id

              AND m.validation_event_ref = v.id

              AND m.event_type = 'invalidation'

              AND m.payload ->> 'restriction_action'
                    = 'block'

              AND m.payload -> 'critical_falsification'
                    = 'true'::JSONB

              AND m.payload ->> 'priority_class'
                    = 'P0'

              AND m.payload -> 'scope'
                    = v.payload -> 'affected_scope'

        )

    END AS critical_protection_recorded,

    e.validation_status
        AS current_validation_status,

    e.metabolic_status
        AS current_metabolic_status,

    e.state_revision
        AS current_state_revision,

    v.certificate,

    v.payload,
    v.provenance,
    v.metadata,

    v.occurred_at,
    v.recorded_at

FROM sie_validation_event v

JOIN sie_entry e
    ON e.id = v.entry_id;


-- ============================================================
-- 7. METABOLISM HISTORY
--
-- View: v_metabolism_history
--
-- Reconstruct operational transitions and restriction history.
--
-- State revision is authoritative for event ordering.
-- ============================================================

CREATE VIEW v_metabolism_history AS

SELECT

    m.id AS event_id,

    m.entry_id AS record_id,

    e.asset_id,
    e.version,
    e.title,

    m.event_type,
    m.context_id,

    m.previous_validation_status,
    m.new_validation_status,

    m.previous_metabolic_status,
    m.new_metabolic_status,

    m.previous_state_revision,
    m.new_state_revision,

    (
        m.previous_validation_status
            <> m.new_validation_status

    ) AS validation_state_changed,

    (
        m.previous_metabolic_status
            <> m.new_metabolic_status

    ) AS metabolic_state_changed,

    (
        m.previous_metadata
            IS DISTINCT FROM m.new_metadata

    ) AS metadata_snapshot_changed,

    m.trigger,
    m.reason,

    m.policy_id,
    m.policy_version,

    m.actor,
    m.authorization_ref,

    m.validation_event_ref,

    v.result AS supporting_validation_result,

    v.certificate_id AS supporting_certificate_id,

    m.payload ->> 'metabolic_function'
        AS metabolic_function,

    m.payload ->> 'priority_class'
        AS priority_class,

    m.payload ->> 'restriction_action'
        AS restriction_action,

    m.payload ->> 'restriction_id'
        AS restriction_id,

    m.payload -> 'scope'
        AS restriction_scope,

    m.payload -> 'scope' ->> 'scope_type'
        AS restriction_scope_type,

    m.payload
        -> 'scope'
        -> 'component_refs'

        AS restricted_components,

    CASE

        WHEN m.payload ->> 'restriction_action'
                NOT IN ('block', 'release')

            THEN NULL

        ELSE EXISTS (

            SELECT 1

            FROM ras_open_restrictions(
                m.entry_id
            ) r

            WHERE r.restriction_id
                = m.payload ->> 'restriction_id'

        )

    END AS restriction_currently_open,

    CASE

        WHEN m.payload ->> 'restriction_action'
                = 'block'

        THEN EXISTS (

            SELECT 1

            FROM sie_metabolism_event r

            WHERE r.entry_id = m.entry_id

              AND r.payload ->> 'restriction_action'
                    = 'release'

              AND r.payload ->> 'restriction_id'
                    = m.payload ->> 'restriction_id'

              AND r.new_state_revision
                    > m.new_state_revision

        )

        ELSE NULL

    END AS restriction_subsequently_released,

    m.previous_metadata,
    m.new_metadata,

    m.payload,
    m.provenance,
    m.metadata,

    e.validation_status
        AS current_validation_status,

    e.metabolic_status
        AS current_metabolic_status,

    e.state_revision
        AS current_state_revision,

    m.new_state_revision = e.state_revision
        AS is_latest_operational_event,

    m.occurred_at,
    m.recorded_at

FROM sie_metabolism_event m

JOIN sie_entry e
    ON e.id = m.entry_id

LEFT JOIN sie_validation_event v

    ON v.entry_id = m.entry_id

   AND v.id = m.validation_event_ref;


-- ============================================================
-- 8. DEPENDENCY GRAPH
--
-- View: v_dependency_graph
--
-- Expose exact-version relationships.
--
-- depends_on:
--   Mandatory runtime dependency.
--
-- derived_from:
--   Historical lineage, not automatically a runtime dependency.
--
-- supports / contradicts / extends:
--   Semantic relationships.
--
-- This view contains direct edges only.
-- Recursive graph traversal is handled separately.
-- ============================================================

CREATE VIEW v_dependency_graph AS

SELECT

    l.id AS link_id,

    l.relation,
    l.description,

    source.id AS source_record_id,

    source.asset_id AS source_asset_id,

    source.version AS source_version,

    source.title AS source_title,

    source.type AS source_type,

    source.validation_status
        AS source_validation_status,

    source.metabolic_status
        AS source_metabolic_status,

    source.state_revision
        AS source_state_revision,

    target.id AS target_record_id,

    target.asset_id AS target_asset_id,

    target.version AS target_version,

    target.title AS target_title,

    target.type AS target_type,

    target.validation_status
        AS target_validation_status,

    target.metabolic_status
        AS target_metabolic_status,

    target.state_revision
        AS target_state_revision,

    target.review_required
        AS target_review_required,

    target.review_due_at
        AS target_review_due_at,

    l.relation = 'depends_on'
        AS is_runtime_dependency,

    l.relation = 'derived_from'
        AS is_derivation,

    l.relation IN (
        'depends_on',
        'derived_from'
    ) AS belongs_to_acyclic_graph,

    -- Local readiness only.
    -- No context or recursive certificate evaluation here.

    (

        target.validation_status = 'verified'

        AND target.metabolic_status = 'active'

        AND target.review_required = FALSE

        AND target.review_due_at IS NOT NULL

        AND target.review_due_at
            > statement_timestamp()

        AND target.permissions -> 'normal_reuse'
            = 'true'::JSONB

        AND NOT EXISTS (

            SELECT 1

            FROM ras_open_restrictions(target.id) r

            WHERE r.scope ->> 'scope_type'
                IN ('asset-wide', 'unresolved')

        )

    ) IS TRUE AS target_local_readiness,

    CASE

        WHEN l.relation <> 'depends_on'

            THEN NULL

        ELSE NOT (

            target.validation_status = 'verified'

            AND target.metabolic_status = 'active'

            AND target.review_required = FALSE

            AND target.review_due_at IS NOT NULL

            AND target.review_due_at
                > statement_timestamp()

            AND target.permissions -> 'normal_reuse'
                = 'true'::JSONB

            AND NOT EXISTS (

                SELECT 1

                FROM ras_open_restrictions(target.id) r

                WHERE r.scope ->> 'scope_type'
                    IN ('asset-wide', 'unresolved')

            )

        ) IS TRUE

    END AS runtime_dependency_block_candidate,

    NOT EXISTS (

        SELECT 1

        FROM sie_entry newer

        WHERE newer.asset_id = target.asset_id

          AND newer.version > target.version

    ) AS target_is_latest_version,

    l.metadata,
    l.created_at

FROM sie_entry_link l

JOIN sie_entry source
    ON source.id = l.source_entry_id

JOIN sie_entry target
    ON target.id = l.target_entry_id;


-- ============================================================
-- 9. VIEW DOCUMENTATION
-- ============================================================

COMMENT ON VIEW v_latest_entry IS
    'Latest stored version per logical asset; not necessarily verified or active.';


COMMENT ON VIEW v_active_entry IS
    'Local normal-reuse discovery candidates requiring complete VGS evaluation.';


COMMENT ON VIEW v_review_queue IS
    'Derived protection and maintenance candidates; not a durable task queue.';


COMMENT ON VIEW v_usage_summary IS
    'Current usage observations grouped by declared population dimensions.';


COMMENT ON VIEW v_resource_savings IS
    'Candidate resource differences and reduction rates with accounting coverage.';


COMMENT ON VIEW v_verification_history IS
    'Historical validation observations and immutable certificate snapshots.';


COMMENT ON VIEW v_metabolism_history IS
    'Operational transitions and current restriction status derived from history.';


COMMENT ON VIEW v_dependency_graph IS
    'Direct exact-version dependency, derivation and semantic relationship edges.';


COMMENT ON COLUMN
    v_active_entry.requires_vgs_evaluation

IS
    'Always true: discovery does not establish current operational eligibility.';


COMMENT ON COLUMN
    v_usage_summary.usage_reliability_candidate

IS
    'Arithmetic success ratio requiring population validation before use as UR.';


COMMENT ON COLUMN
    v_resource_savings.resource_reduction_rate_candidate

IS
    'Ratio of paired aggregate costs; may be negative or undefined.';


COMMENT ON COLUMN
    v_resource_savings.net_resource_benefit

IS
    'Unknown until complete compatible lifecycle accounting is available.';


COMMENT ON COLUMN
    v_dependency_graph.target_local_readiness

IS
    'Local state prefilter, not context-specific dependency eligibility.';


-- ============================================================
-- 10. IMPLEMENTATION BOUNDARY
--
-- These views do not:
--
--   - Authorize operational reasoning reuse
--   - Establish evidence authenticity
--   - Establish certificate freshness
--   - Resolve arbitrary context compatibility
--   - Execute lifecycle transitions
--   - Release restrictions
--   - Recalculate certificate VQS or CVS
--   - Establish complete lifecycle resource accounting
--   - Replace role-based access control
--
-- The review queue uses the v0.1 reference policy's
-- three-calendar-year inactivity threshold.
--
-- Registry synchronization must be verified externally.
--
-- Historical point-in-time reconstruction requires
-- dedicated cutoff-aware queries.
--
-- Views expose data to trusted application roles only.
-- ============================================================

COMMIT;

-- ============================================================
-- END OF STANDARD OBSERVATION VIEWS
-- ============================================================
