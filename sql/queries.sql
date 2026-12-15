
-- ============================================================
-- Reasoning Asset Store (RAS)
-- Standard Query Catalog v0.1.0
--
-- Organization: Kazene Research Institute
-- Target: PostgreSQL 15+
-- Status: Experimental
--
-- Prerequisites:
--   1. sql/schema.sql
--   2. sql/constraints.sql
--   3. sql/indexes.sql
--   4. sql/views.sql
--
-- This file is a reference query catalog.
-- It is NOT an installation or migration script.
--
-- Execute individual queries through a parameterized
-- PostgreSQL client.
--
-- Parameters:
--   $1, $2, ... are PostgreSQL positional parameters.
--   Parameter numbering is local to each query.
--
-- Security:
--   Never concatenate untrusted input into SQL.
--   Query results do not authorize reasoning execution.
--   Apply access control outside this catalog.
--
-- All queries are read-only.
-- ============================================================


-- ============================================================
-- Q01: LATEST LOGICAL ASSETS
--
-- Parameters:
--   $1 INTEGER: limit
-- ============================================================

SELECT
    record_id,
    asset_id,
    version,
    version_count,
    type,
    title,
    validation_status,
    metabolic_status,
    state_revision,
    updated_at
FROM v_latest_entry
ORDER BY
    updated_at DESC,
    record_id
LIMIT LEAST(
    GREATEST($1::INTEGER, 1),
    100
);


-- ============================================================
-- Q02: EXACT ASSET VERSION
--
-- Parameters:
--   $1 UUID: logical asset identity
--   $2 INTEGER: version
-- ============================================================

SELECT
    e.*
FROM sie_entry e
WHERE e.asset_id = $1::UUID
  AND e.version = $2::INTEGER;


-- ============================================================
-- Q03: FULL-TEXT REASONING SEARCH
--
-- Parameters:
--   $1 TEXT: search terms
--   $2 INTEGER: limit
--
-- Search rank is not reasoning quality.
-- ============================================================

WITH search_query AS (

    SELECT plainto_tsquery(
        'simple',
        $1::TEXT
    ) AS query

)

SELECT
    e.id AS record_id,
    e.asset_id,
    e.version,
    e.type,
    e.title,
    e.summary,
    e.validation_status,
    e.metabolic_status,

    ts_rank(
        e.search_vector,
        q.query
    ) AS search_rank

FROM sie_entry e

CROSS JOIN search_query q

WHERE e.search_vector @@ q.query

  AND e.metabolic_status NOT IN (
      'archived',
      'obsolete'
  )

ORDER BY
    search_rank DESC,
    e.updated_at DESC,
    e.id

LIMIT LEAST(
    GREATEST($2::INTEGER, 1),
    100
);


-- ============================================================
-- Q04: LITERAL SUBSTRING SEARCH
--
-- Parameters:
--   $1 TEXT: literal search term
--   $2 INTEGER: limit
--
-- Supports supplementary Japanese-language discovery.
-- Escape LIKE wildcard characters explicitly.
-- ============================================================

WITH search_pattern AS (

    SELECT
        '%' ||
        replace(
            replace(
                replace(
                    $1::TEXT,
                    chr(92),
                    chr(92) || chr(92)
                ),
                '%',
                chr(92) || '%'
            ),
            '_',
            chr(92) || '_'
        )
        || '%' AS pattern

)

SELECT
    e.id AS record_id,
    e.asset_id,
    e.version,
    e.type,
    e.title,
    e.summary,
    e.validation_status,
    e.metabolic_status

FROM sie_entry e

CROSS JOIN search_pattern p

WHERE btrim($1::TEXT) <> ''

  AND (
      e.title::TEXT ILIKE p.pattern
          ESCAPE E'\\'

      OR e.summary ILIKE p.pattern
          ESCAPE E'\\'

      OR e.problem_statement ILIKE p.pattern
          ESCAPE E'\\'
  )

  AND e.metabolic_status NOT IN (
      'archived',
      'obsolete'
  )

ORDER BY
    e.updated_at DESC,
    e.id

LIMIT LEAST(
    GREATEST($2::INTEGER, 1),
    100
);


-- ============================================================
-- Q05: TAG AND DOMAIN SEARCH
--
-- Parameters:
--   $1 TEXT: exact tag
--   $2 TEXT: applicability domain
--   $3 INTEGER: limit
-- ============================================================

SELECT
    e.id AS record_id,
    e.asset_id,
    e.version,
    e.type,
    e.title,
    e.applicability,
    e.validation_status,
    e.metabolic_status

FROM sie_entry e

JOIN sie_entry_tag et
    ON et.entry_id = e.id

JOIN sie_tag t
    ON t.id = et.tag_id

WHERE t.name = $1::TEXT

  AND e.applicability ->> 'domain'
        = $2::TEXT

ORDER BY
    e.updated_at DESC,
    e.id

LIMIT LEAST(
    GREATEST($3::INTEGER, 1),
    100
);


-- ============================================================
-- Q06: CONTEXT-AWARE NORMAL REUSE PREFILTER
--
-- Parameters:
--   $1 TEXT: context identity
--   $2 TEXT: applicability domain
--   $3 INTEGER: limit
--
-- This is discovery, not authorization.
-- ============================================================

SELECT
    a.record_id,
    a.asset_id,
    a.version,
    a.title,
    a.state_revision,

    c.certificate_id,
    c.context_id,
    c.policy_id,
    c.policy_version,

    a.review_due_at,

    TRUE AS requires_vgs_evaluation

FROM v_active_entry a

JOIN LATERAL (

    SELECT
        v.certificate_id,
        v.context_id,
        v.policy_id,
        v.policy_version

    FROM sie_validation_event v

    WHERE v.entry_id = a.record_id

      AND v.context_id = $1::TEXT

      AND v.event_type = 'verification_decision'

      AND v.result = 'pass'

      AND v.certificate_id IS NOT NULL

      AND v.critical_falsification IS FALSE

      AND v.certificate ->> 'evaluation_basis'
            = 'empirical'

      AND v.certificate ->> 'evaluation_mode'
            = 'standard'

      AND v.certificate -> 'decision' ->> 'status'
            = 'eligible'

      AND v.certificate
            -> 'decision'
            ->> 'authorized_reuse_mode' = 'normal'

      AND v.certificate
            -> 'applicability'
            -> 'component_refs' = '[]'::JSONB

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
        v.id

    LIMIT 1

) c ON TRUE

WHERE a.applicability ->> 'domain'
        = $2::TEXT

  AND ras_operational_candidate(
      a.record_id,
      $1::TEXT,
      statement_timestamp()
  )

ORDER BY
    a.updated_at DESC,
    a.record_id

LIMIT LEAST(
    GREATEST($3::INTEGER, 1),
    100
);


-- ============================================================
-- Q07: STRUCTURAL DNA
--
-- Parameters:
--   $1 UUID: exact record identity
-- ============================================================

SELECT
    e.id AS record_id,
    e.asset_id,
    e.version,
    e.title,

    e.problem_statement,
    e.conclusion,

    jsonb_build_object(

        'input',
        e.structural_input,

        'process',
        e.structural_process,

        'output',
        e.structural_output,

        'failure_conditions',
        e.failure_conditions,

        'assumptions',

        COALESCE(

            (
                SELECT jsonb_agg(
                    jsonb_build_object(
                        'assumption_id',
                        a.assumption_id,

                        'statement',
                        a.statement,

                        'mandatory',
                        a.mandatory
                    )
                    ORDER BY a.assumption_id
                )
                FROM sie_assumption a
                WHERE a.entry_id = e.id
            ),

            '[]'::JSONB
        )

    ) AS structural_dna,

    e.applicability,
    e.invalidation_conditions,
    e.finalized_at

FROM sie_entry e

WHERE e.id = $1::UUID;


-- ============================================================
-- Q08: ORDERED REASONING COMPONENTS
--
-- Parameters:
--   $1 UUID: exact record identity
-- ============================================================

SELECT
    s.entry_id AS record_id,
    s.step_no,
    s.statement,
    s.basis,
    s.assumption_refs,
    s.evidence_refs,
    s.metadata

FROM sie_reasoning_step s

WHERE s.entry_id = $1::UUID

ORDER BY s.step_no;


-- ============================================================
-- Q09: PARTIAL REUSE COMPONENT PREFILTER
--
-- Parameters:
--   $1 UUID: exact record identity
--   $2 INTEGER[]: requested step numbers
--   $3 TEXT: context identity
--
-- Uses the integer-array representation in constraints.sql.
-- No component dependency closure is established here.
-- ============================================================

SELECT
    e.id AS record_id,
    e.asset_id,
    e.version,
    e.state_revision,

    s.step_no,
    s.statement,
    s.basis,
    s.assumption_refs,
    s.evidence_refs,

    NOT ras_has_blocking_restriction(
        e.id,
        $3::TEXT,
        jsonb_build_array(s.step_no)
    ) AS component_locally_unblocked,

    TRUE AS requires_component_closure_validation,

    TRUE AS requires_certificate_scope_validation

FROM sie_entry e

JOIN sie_reasoning_step s
    ON s.entry_id = e.id

WHERE e.id = $1::UUID

  AND s.step_no = ANY($2::INTEGER[])

  AND e.validation_status = 'verified'

  AND e.metabolic_status = 'active'

  AND e.review_required = FALSE

  AND e.review_due_at > statement_timestamp()

  AND e.permissions -> 'normal_reuse'
        = 'true'::JSONB

  AND e.permissions -> 'partial_reuse'
        = 'true'::JSONB

  AND $3::TEXT IS NOT NULL

ORDER BY s.step_no;


-- ============================================================
-- Q10: EVIDENCE AND SOURCE PROVENANCE
--
-- Parameters:
--   $1 UUID: exact record identity
-- ============================================================

SELECT
    e.entry_id AS record_id,
    e.evidence_id,
    e.level,
    e.relation,
    e.description,

    e.source_ref,
    e.locator,

    s.title AS source_title,
    s.source_type,
    s.uri AS source_uri,

    e.metadata AS evidence_metadata,
    s.metadata AS source_metadata

FROM sie_evidence e

LEFT JOIN sie_source s

    ON s.entry_id = e.entry_id

   AND s.source_id = e.source_ref

WHERE e.entry_id = $1::UUID

ORDER BY
    e.relation,
    e.evidence_id;


-- ============================================================
-- Q11: EXACT VERIFICATION CERTIFICATE
--
-- Parameters:
--   $1 UUID: exact record identity
--   $2 TEXT: certificate identity
-- ============================================================

SELECT
    event_id,
    record_id,
    asset_id,
    version,

    context_id,
    policy_id,
    policy_version,

    formula_profile,
    formula_version,

    certificate_id,
    certificate_evaluation_mode,
    certificate_evaluation_basis,

    certificate_scores,
    certificate_hard_gates,
    certificate_observations,

    certificate_decision_status,
    certificate_explicitly_superseded,

    certificate,

    occurred_at,
    recorded_at

FROM v_verification_history

WHERE record_id = $1::UUID

  AND certificate_id = $2::TEXT;


-- ============================================================
-- Q12: COMPATIBLE CERTIFICATE CANDIDATES
--
-- Parameters:
--   $1 UUID: exact record identity
--   $2 TEXT: context identity
--   $3 TEXT: policy identity
--   $4 TEXT: policy version
--   $5 INTEGER: limit
--
-- Current certificate candidates, not historical replay.
-- ============================================================

SELECT
    v.event_id,
    v.record_id,
    v.certificate_id,

    v.certificate_evaluation_mode,
    v.certificate_evaluation_basis,

    v.certificate_scores,
    v.certificate_hard_gates,

    v.certificate_review_due_at,

    v.certificate,

    v.recorded_at

FROM v_verification_history v

WHERE v.record_id = $1::UUID

  AND v.context_id = $2::TEXT

  AND v.policy_id = $3::TEXT

  AND v.policy_version = $4::TEXT

  AND v.certificate_id IS NOT NULL

  AND v.result = 'pass'

  AND v.critical_falsification IS FALSE

  AND v.certificate_evaluation_basis = 'empirical'

  AND v.certificate_explicitly_superseded IS FALSE

  AND v.is_current_observation

  AND v.recorded_at <= statement_timestamp()

ORDER BY
    v.recorded_at DESC,
    v.event_id

LIMIT LEAST(
    GREATEST($5::INTEGER, 1),
    100
);


-- ============================================================
-- Q13: REPRODUCTION AND FALSIFICATION OBSERVATIONS
--
-- Parameters:
--   $1 UUID: exact record identity
--   $2 TEXT: context identity
--   $3 TEXT: evaluation profile
--   $4 TEXT: policy identity
--   $5 TEXT: policy version
--   $6 TIMESTAMPTZ: observation window start
--   $7 TIMESTAMPTZ: evaluation cutoff
--
-- Historical cutoff-aware correction resolution.
-- These are raw candidate counts, not validated VGS inputs.
-- ============================================================

SELECT
    v.event_type,

    COUNT(*) AS observation_events,

    SUM(v.valid_trials)
        AS candidate_valid_trials,

    SUM(v.successful_trials)
        AS candidate_successful_trials,

    SUM(v.successful_trials)::NUMERIC

        / NULLIF(
            SUM(v.valid_trials),
            0
        ) AS candidate_ratio,

    COUNT(*) FILTER (

        WHERE v.critical_falsification IS TRUE

    ) AS critical_findings

FROM sie_validation_event v

WHERE v.entry_id = $1::UUID

  AND v.context_id = $2::TEXT

  AND v.evaluation_profile = $3::TEXT

  AND v.policy_id = $4::TEXT

  AND v.policy_version = $5::TEXT

  AND v.event_type IN (
      'reproduction',
      'falsification'
  )

  AND v.payload ->> 'outcome_basis'
        = 'empirical'

  AND v.result IN ('pass', 'fail')

  AND v.valid_trials IS NOT NULL

  AND v.occurred_at >= $6::TIMESTAMPTZ

  AND v.occurred_at <= $7::TIMESTAMPTZ

  AND v.recorded_at <= $7::TIMESTAMPTZ

  AND NOT EXISTS (

      SELECT 1

      FROM sie_validation_event correction

      WHERE correction.supersedes_event_id = v.id

        AND correction.recorded_at
              <= $7::TIMESTAMPTZ

  )

GROUP BY v.event_type

ORDER BY v.event_type;


-- ============================================================
-- Q14: EVIDENCE REVIEW AND CRITICAL FINDINGS
--
-- Parameters:
--   $1 UUID: exact record identity
--   $2 INTEGER: limit
--
-- Do not discard historical critical findings.
-- ============================================================

SELECT
    event_id,
    record_id,
    event_type,
    context_id,
    result,

    evidence_level,
    evidence_quality,

    critical_falsification,
    critical_protection_recorded,

    is_current_observation,

    payload,
    provenance,

    recorded_at

FROM v_verification_history

WHERE record_id = $1::UUID

  AND (

      event_type = 'evidence_review'

      OR critical_falsification IS TRUE

  )

ORDER BY
    critical_falsification DESC NULLS LAST,
    recorded_at DESC,
    event_id

LIMIT LEAST(
    GREATEST($2::INTEGER, 1),
    100
);


-- ============================================================
-- Q15: DIRECT RUNTIME DEPENDENCIES
--
-- Parameters:
--   $1 UUID: exact record identity
-- ============================================================

SELECT
    source_record_id,
    target_record_id,
    target_asset_id,
    target_version,
    target_title,

    target_validation_status,
    target_metabolic_status,

    target_local_readiness,
    runtime_dependency_block_candidate

FROM v_dependency_graph

WHERE source_record_id = $1::UUID

  AND relation = 'depends_on'

ORDER BY target_record_id;


-- ============================================================
-- Q16: TRANSITIVE RUNTIME DEPENDENCIES
--
-- Parameters:
--   $1 UUID: root record identity
--   $2 INTEGER: requested depth limit
--
-- Depth is capped at 32.
-- UNION deduplicates identical record/depth pairs.
--
-- The result reports possible truncation.
-- A depth limit is not a strict resource budget.
-- ============================================================

WITH RECURSIVE

settings AS (

    SELECT LEAST(
        GREATEST($2::INTEGER, 1),
        32
    ) AS max_depth

),

dependency_tree(record_id, depth) AS (

    SELECT
        $1::UUID,
        0

    UNION

    SELECT
        l.target_entry_id,
        d.depth + 1

    FROM dependency_tree d

    JOIN sie_entry_link l

      ON l.source_entry_id = d.record_id

     AND l.relation = 'depends_on'

    CROSS JOIN settings s

    WHERE d.depth < s.max_depth

),

resolved AS (

    SELECT
        record_id,
        MIN(depth) AS minimum_depth

    FROM dependency_tree

    WHERE depth > 0

    GROUP BY record_id

),

boundary AS (

    SELECT EXISTS (

        SELECT 1

        FROM dependency_tree d

        JOIN sie_entry_link l

          ON l.source_entry_id = d.record_id

         AND l.relation = 'depends_on'

        CROSS JOIN settings s

        WHERE d.depth = s.max_depth

    ) AS depth_boundary_reached

)

SELECT
    r.record_id,
    r.minimum_depth,

    e.asset_id,
    e.version,
    e.title,

    e.validation_status,
    e.metabolic_status,
    e.review_required,
    e.state_revision,

    b.depth_boundary_reached,

    COUNT(*) OVER ()
        AS discovered_dependency_count,

    COUNT(*) OVER () > 1000
        AS reference_count_limit_exceeded,

    TRUE AS requires_recursive_vgs_evaluation

FROM resolved r

JOIN sie_entry e
    ON e.id = r.record_id

CROSS JOIN boundary b

ORDER BY
    r.minimum_depth,
    r.record_id;


-- ============================================================
-- Q17: REVERSE DEPENDENCY IMPACT
--
-- Parameters:
--   $1 UUID: affected dependency
--   $2 INTEGER: requested depth limit
--
-- Finds potentially affected reasoning records.
-- Does not execute automatic invalidation.
-- ============================================================

WITH RECURSIVE

affected(record_id, depth) AS (

    SELECT
        $1::UUID,
        0

    UNION

    SELECT
        l.source_entry_id,
        a.depth + 1

    FROM affected a

    JOIN sie_entry_link l

      ON l.target_entry_id = a.record_id

     AND l.relation = 'depends_on'

    WHERE a.depth < LEAST(
        GREATEST($2::INTEGER, 1),
        32
    )

),

resolved AS (

    SELECT
        record_id,
        MIN(depth) AS minimum_depth

    FROM affected

    WHERE depth > 0

    GROUP BY record_id

),

boundary AS (

    SELECT EXISTS (

        SELECT 1

        FROM affected a

        JOIN sie_entry_link l

          ON l.target_entry_id = a.record_id

         AND l.relation = 'depends_on'

        WHERE a.depth = LEAST(
            GREATEST($2::INTEGER, 1),
            32
        )

    ) AS depth_boundary_reached

)

SELECT
    r.record_id,
    r.minimum_depth,

    e.asset_id,
    e.version,
    e.title,

    e.validation_status,
    e.metabolic_status,
    e.state_revision,

    b.depth_boundary_reached,

    COUNT(*) OVER () > 1000
        AS reference_count_limit_exceeded,

    TRUE AS requires_impact_evaluation

FROM resolved r

JOIN sie_entry e
    ON e.id = r.record_id

CROSS JOIN boundary b

ORDER BY
    r.minimum_depth,
    r.record_id;


-- ============================================================
-- Q18: REASONING DERIVATION LINEAGE
--
-- Parameters:
--   $1 UUID: exact record identity
--
-- Direct historical lineage.
-- Not equivalent to runtime dependency.
-- ============================================================

SELECT
    source_record_id,
    source_asset_id,
    source_version,
    source_title,

    target_record_id,
    target_asset_id,
    target_version,
    target_title,

    relation,
    description,
    created_at

FROM v_dependency_graph

WHERE source_record_id = $1::UUID

  AND relation = 'derived_from'

ORDER BY
    created_at,
    target_record_id;


-- ============================================================
-- Q19: USAGE RELIABILITY CANDIDATES
--
-- Parameters:
--   $1 UUID: exact record identity
--   $2 TEXT: context identity
--
-- Preserve separate observation populations.
-- ============================================================

SELECT
    record_id,
    context_id,

    policy_id,
    policy_version,

    reuse_mode,
    reuse_type,

    outcome_basis,
    outcome_criteria,

    successful_usage,
    failed_usage,
    unknown_usage,

    known_usage_outcomes,

    usage_reliability_candidate,

    reference_minimum_usage_count_met,

    requires_population_validation

FROM v_usage_summary

WHERE record_id = $1::UUID

  AND context_id = $2::TEXT

  AND default_empirical_population_candidate

ORDER BY
    reuse_mode,
    outcome_criteria;


-- ============================================================
-- Q20: REJECTED AND DEFERRED REUSE HISTORY
--
-- Parameters:
--   $1 UUID: exact record identity
--   $2 INTEGER: limit
-- ============================================================

SELECT
    u.id AS event_id,
    u.entry_id AS record_id,

    u.context_id,
    u.reuse_mode,

    u.metadata ->> 'decision_status'
        AS decision_status,

    u.decision_reason,

    u.metadata -> 'reason_codes'
        AS reason_codes,

    u.actual_cost,
    u.cost_unit,
    u.measurement_type,

    u.decided_at,
    u.recorded_at

FROM sie_usage u

WHERE u.entry_id = $1::UUID

  AND u.reuse_type = 'rejected'

  AND ras_usage_observation_is_current(u.id)

ORDER BY
    u.recorded_at DESC,
    u.id

LIMIT LEAST(
    GREATEST($2::INTEGER, 1),
    100
);


-- ============================================================
-- Q21: RESOURCE SAVINGS BY ACCOUNTING POPULATION
--
-- Parameters:
--   $1 UUID: exact record identity
--   $2 TEXT: context identity
--   $3 TEXT: resource unit
-- ============================================================

SELECT
    record_id,
    context_id,

    policy_id,
    policy_version,

    reuse_mode,
    reuse_type,
    outcome,
    outcome_basis,

    outcome_criteria,
    component_refs,

    cost_unit,
    measurement_type,
    accounting_context,

    observation_count,
    paired_cost_count,
    unpaired_cost_count,

    paired_baseline_cost,
    paired_actual_cost,

    observed_resource_difference_candidate,

    resource_reduction_rate_candidate,

    successful_reuse_savings_candidate,

    paired_cost_coverage,

    net_resource_benefit,

    requires_accounting_validation

FROM v_resource_savings

WHERE record_id = $1::UUID

  AND context_id = $2::TEXT

  AND cost_unit = $3::TEXT

ORDER BY
    measurement_type,
    outcome_basis,
    reuse_mode,
    reuse_type,
    outcome;


-- ============================================================
-- Q22: VERIFICATION RESOURCE CONSUMPTION
--
-- Parameters:
--   $1 UUID: exact record identity
--   $2 TIMESTAMPTZ: period start
--   $3 TIMESTAMPTZ: period end / observation cutoff
--
-- Group by recorded accounting dimensions.
-- Missing costs are not treated as zero.
-- ============================================================

SELECT
    v.entry_id AS record_id,

    v.event_type,
    v.context_id,

    v.policy_id,
    v.policy_version,

    v.payload ->> 'outcome_basis'
        AS observation_basis,

    v.cost_unit,
    v.measurement_type,

    v.payload -> 'accounting_context'
        AS accounting_context,

    COUNT(*) AS observation_count,

    COUNT(v.resource_cost)
        AS known_cost_count,

    COUNT(*) - COUNT(v.resource_cost)
        AS unknown_cost_count,

    SUM(v.resource_cost)
        AS known_resource_cost,

    COUNT(v.resource_cost)::NUMERIC

        / NULLIF(
            COUNT(*),
            0
        ) AS cost_coverage,

    FALSE AS complete_accounting_established

FROM sie_validation_event v

WHERE v.entry_id = $1::UUID

  AND v.occurred_at >= $2::TIMESTAMPTZ

  AND v.occurred_at <= $3::TIMESTAMPTZ

  AND v.recorded_at <= $3::TIMESTAMPTZ

  AND NOT EXISTS (

      SELECT 1

      FROM sie_validation_event correction

      WHERE correction.supersedes_event_id = v.id

        AND correction.recorded_at
            <= $3::TIMESTAMPTZ

  )

GROUP BY
    v.entry_id,
    v.event_type,
    v.context_id,
    v.policy_id,
    v.policy_version,
    v.payload ->> 'outcome_basis',
    v.cost_unit,
    v.measurement_type,
    v.payload -> 'accounting_context'

ORDER BY
    v.cost_unit,
    v.measurement_type,
    v.event_type;


-- ============================================================
-- Q23: PRIORITIZED MAINTENANCE CANDIDATES
--
-- Parameters:
--   $1 INTEGER: limit
--
-- Uses the reference policy values in v_review_queue.
-- No automatic state mutation.
-- ============================================================

SELECT
    record_id,
    asset_id,
    version,
    title,

    validation_status,
    metabolic_status,
    state_revision,

    priority_class,
    priority_rank,
    reason_codes,

    review_due_at,
    verification_age_days,

    last_executed_reuse_at,
    inactivity_reference_at,

    open_restriction_count,

    requires_authorized_maintenance,
    requires_usage_history_confirmation

FROM v_review_queue

ORDER BY
    priority_rank,
    review_due_at NULLS LAST,
    updated_at,
    record_id

LIMIT LEAST(
    GREATEST($1::INTEGER, 1),
    100
);


-- ============================================================
-- Q24: CURRENT OPEN RESTRICTIONS
--
-- Parameters:
--   $1 UUID: exact record identity
-- ============================================================

SELECT
    r.restriction_id,
    r.scope,
    r.event_id,
    r.state_revision,

    m.reason,
    m.context_id,

    m.validation_event_ref,

    m.occurred_at,
    m.recorded_at

FROM ras_open_restrictions(
    $1::UUID
) r

JOIN sie_metabolism_event m
    ON m.id = r.event_id

ORDER BY r.state_revision;


-- ============================================================
-- Q25: COMPLETE METABOLISM HISTORY
--
-- Parameters:
--   $1 UUID: exact record identity
--
-- Order by revision rather than wall-clock timestamps.
-- ============================================================

SELECT
    event_id,
    record_id,

    event_type,
    context_id,

    previous_validation_status,
    new_validation_status,

    previous_metabolic_status,
    new_metabolic_status,

    previous_state_revision,
    new_state_revision,

    trigger,
    reason,

    restriction_action,
    restriction_id,
    restriction_scope,
    restriction_currently_open,

    supporting_validation_result,
    supporting_certificate_id,

    previous_metadata,
    new_metadata,

    occurred_at,
    recorded_at

FROM v_metabolism_history

WHERE record_id = $1::UUID

ORDER BY new_state_revision;


-- ============================================================
-- Q26: REACTIVATION REVIEW CANDIDATES
--
-- Parameters:
--   $1 TEXT: applicability domain
--   $2 INTEGER: limit
--
-- Candidate discovery only.
-- Obsolete recovery requires exceptional authorization.
-- ============================================================

SELECT
    e.id AS record_id,
    e.asset_id,
    e.version,
    e.title,

    e.validation_status,
    e.metabolic_status,
    e.state_revision,

    e.last_verified_at,
    e.review_due_at,

    (
        SELECT COUNT(*)
        FROM ras_open_restrictions(e.id)
    ) AS open_restriction_count,

    e.metabolic_status = 'obsolete'
        AS requires_exceptional_reevaluation,

    TRUE AS requires_current_verification,

    TRUE AS requires_new_certificate,

    FALSE AS direct_activation_allowed

FROM sie_entry e

WHERE e.finalized_at IS NOT NULL

  AND e.metabolic_status IN (
      'stale',
      'deprecated',
      'archived',
      'obsolete'
  )

  AND e.applicability ->> 'domain'
        = $1::TEXT

ORDER BY
    e.updated_at DESC,
    e.id

LIMIT LEAST(
    GREATEST($2::INTEGER, 1),
    100
);


-- ============================================================
-- Q27: REPOSITORY EVALUATION POPULATION
--
-- Parameters:
--   $1 TEXT: declared population identity
--   $2 TEXT: evaluation context identity
--   $3 TIMESTAMPTZ: selection cutoff
--
-- Select the latest stored version per logical asset.
-- Selection is performed before eligibility evaluation.
--
-- Includes archived and obsolete records.
--
-- The resulting record IDs must be frozen externally.
-- A historical cutoff does not reconstruct past state.
-- ============================================================

WITH ranked AS (

    SELECT

        e.id AS record_id,

        e.asset_id,
        e.version,
        e.type,
        e.created_at,

        ROW_NUMBER() OVER (

            PARTITION BY e.asset_id

            ORDER BY e.version DESC

        ) AS version_rank

    FROM sie_entry e

    WHERE e.created_at <= $3::TIMESTAMPTZ

)

SELECT
    $1::TEXT AS population_id,

    $2::TEXT AS evaluation_context_id,

    $3::TIMESTAMPTZ AS selection_cutoff,

    record_id,
    asset_id,
    version,
    type,

    created_at,

    COUNT(*) OVER ()
        AS registered_population_size

FROM ranked

WHERE version_rank = 1

ORDER BY asset_id;


-- ============================================================
-- Q28: REASONING ECOSYSTEM METRICS
--
-- Parameters:
--   $1 BIGINT: registered population count
--   $2 BIGINT: evaluated population count
--   $3 BIGINT: eligible population count
--   $4 BIGINT: rejected population count
--   $5 BIGINT: deferred population count
--
-- Counts must originate from one frozen population and
-- one compatible evaluation context, policy and cutoff.
--
-- Invalid or unknown counts do not produce metrics.
-- ============================================================

WITH population AS (

    SELECT
        $1::BIGINT AS n_registered,
        $2::BIGINT AS n_evaluated,
        $3::BIGINT AS n_eligible,
        $4::BIGINT AS n_rejected,
        $5::BIGINT AS n_deferred

),

checked AS (

    SELECT
        p.*,

        (

            n_registered >= 0

            AND n_evaluated >= 0

            AND n_eligible >= 0

            AND n_rejected >= 0

            AND n_deferred >= 0

            AND n_evaluated <= n_registered

            AND n_eligible::NUMERIC
                + n_rejected::NUMERIC
                + n_deferred::NUMERIC
                = n_evaluated::NUMERIC

        ) IS TRUE AS counts_valid

    FROM population p

)

SELECT
    n_registered,
    n_evaluated,
    n_eligible,
    n_rejected,
    n_deferred,

    counts_valid,

    CASE

        WHEN counts_valid

        THEN n_eligible::NUMERIC

             / NULLIF(n_evaluated, 0)

        ELSE NULL

    END AS effective_reasoning_density,

    CASE

        WHEN counts_valid

        THEN n_evaluated::NUMERIC

             / NULLIF(n_registered, 0)

        ELSE NULL

    END AS evaluation_coverage,

    CASE

        WHEN counts_valid

        THEN n_eligible::NUMERIC

             / NULLIF(n_registered, 0)

        ELSE NULL

    END AS registered_eligibility_rate,

    CASE

        WHEN counts_valid

        THEN (

            n_eligible::NUMERIC
            + n_rejected::NUMERIC

        ) / NULLIF(n_registered, 0)

        ELSE NULL

    END AS resolved_evaluation_coverage,

    FALSE AS population_provenance_validated

FROM checked;


-- ============================================================
-- Q29: LIFECYCLE AND CRITICAL PROTECTION AUDIT
--
-- Parameters:
--   $1 INTEGER: maximum returned findings
--
-- Zero returned findings does not establish complete
-- database integrity.
-- ============================================================

WITH findings AS (

    -- A noninitial record without matching latest history.

    SELECT
        e.id AS record_id,

        NULL::UUID AS event_id,

        'PROJECTION_HISTORY_MISMATCH'::TEXT
            AS finding_code

    FROM sie_entry e

    LEFT JOIN LATERAL (

        SELECT
            m.new_state_revision,
            m.new_validation_status,
            m.new_metabolic_status

        FROM sie_metabolism_event m

        WHERE m.entry_id = e.id

        ORDER BY m.new_state_revision DESC

        LIMIT 1

    ) latest ON TRUE

    WHERE

        (

            e.state_revision = 0

            AND latest.new_state_revision IS NOT NULL

        )

        OR (

            e.state_revision > 0

            AND (

                latest.new_state_revision
                    IS DISTINCT FROM e.state_revision

                OR latest.new_validation_status
                    IS DISTINCT FROM e.validation_status

                OR latest.new_metabolic_status
                    IS DISTINCT FROM e.metabolic_status

            )

        )

    UNION ALL

    -- Active state conflicting with an open global restriction.

    SELECT
        e.id,

        r.event_id,

        'ACTIVE_GLOBAL_RESTRICTION'::TEXT

    FROM sie_entry e

    CROSS JOIN LATERAL
        ras_open_restrictions(e.id) r

    WHERE e.metabolic_status = 'active'

      AND r.scope ->> 'scope_type'
            IN ('asset-wide', 'unresolved')

    UNION ALL

    -- Confirmed critical observation without matching protection.

    SELECT
        v.record_id,

        v.event_id,

        'CRITICAL_RESTRICTION_MISSING'::TEXT

    FROM v_verification_history v

    WHERE v.critical_falsification IS TRUE

      AND v.critical_protection_recorded
            IS DISTINCT FROM TRUE

    UNION ALL

    -- Broken revision or state continuity.

    SELECT
        m.entry_id,

        m.id,

        'REVISION_CHAIN_DISCONTINUITY'::TEXT

    FROM sie_metabolism_event m

    LEFT JOIN sie_metabolism_event previous

      ON previous.entry_id = m.entry_id

     AND previous.new_state_revision
            = m.previous_state_revision

    WHERE m.previous_state_revision > 0

      AND (

          previous.id IS NULL

          OR previous.new_validation_status
              IS DISTINCT FROM
                 m.previous_validation_status

          OR previous.new_metabolic_status
              IS DISTINCT FROM
                 m.previous_metabolic_status

      )

)

SELECT
    record_id,
    event_id,
    finding_code

FROM findings

ORDER BY
    record_id,
    finding_code,
    event_id

LIMIT LEAST(
    GREATEST($1::INTEGER, 1),
    1000
);


-- ============================================================
-- Q30: HISTORICAL OPERATIONAL STATE SNAPSHOT
--
-- Parameters:
--   $1 UUID: exact record identity
--   $2 TIMESTAMPTZ: recorded-time cutoff
--
-- Reconstruct validation state, metabolism state and
-- operational revision as recorded by the cutoff.
--
-- This does not reconstruct historical draft content,
-- permissions, complete metadata or external conditions.
-- ============================================================

SELECT
    e.id AS record_id,

    e.asset_id,
    e.version,

    $2::TIMESTAMPTZ AS recorded_time_cutoff,

    COALESCE(
        m.new_validation_status,
        'draft'::validation_status
    ) AS historical_validation_status,

    COALESCE(
        m.new_metabolic_status,
        'dormant'::metabolic_status
    ) AS historical_metabolic_status,

    COALESCE(
        m.new_state_revision,
        0::BIGINT
    ) AS historical_state_revision,

    m.id AS latest_historical_event_id,

    m.recorded_at
        AS latest_historical_event_recorded_at,

    FALSE AS full_historical_state_reconstructed,

    FALSE AS historical_reuse_authority_established

FROM sie_entry e

LEFT JOIN LATERAL (

    SELECT
        h.id,
        h.new_validation_status,
        h.new_metabolic_status,
        h.new_state_revision,
        h.recorded_at

    FROM sie_metabolism_event h

    WHERE h.entry_id = e.id

      AND h.recorded_at <= $2::TIMESTAMPTZ

    ORDER BY h.new_state_revision DESC

    LIMIT 1

) m ON TRUE

WHERE e.id = $1::UUID

  AND e.created_at <= $2::TIMESTAMPTZ;


-- ============================================================
-- END OF STANDARD QUERY CATALOG
--
-- Remaining responsibilities:
--
--   - Parameter validation
--   - Read-only transaction configuration
--   - Statement and lock timeouts
--   - Strict traversal resource budgets
--   - JSON Schema validation
--   - Policy registry resolution
--   - Evidence and population validation
--   - Certificate freshness evaluation
--   - Component dependency closure
--   - Exact numerical threshold comparison
--   - Runtime authorization
--
-- Query execution is not reasoning authorization.
-- ============================================================
