
-- ============================================================
-- Reasoning Asset Store (RAS)
-- Integrity and Lifecycle Constraints v0.1.0
--
-- Organization: Kazene Research Institute
-- Target: PostgreSQL 15+
-- Status: Experimental
--
-- Prerequisite:
--   sql/schema.sql
--
-- Responsibilities:
--   1. Identity protection
--   2. Finalized content immutability
--   3. Append-only event history
--   4. Local reference integrity
--   5. Dependency graph integrity
--   6. Lifecycle transition validation
--   7. Operational revision synchronization
--   8. Scoped restriction integrity
--   9. Critical falsification protection
--  10. Reuse integrity
--
-- Operational write access must be restricted to a trusted
-- application role. Triggers are not a complete authorization
-- or scientific verification system.
-- ============================================================

BEGIN;

-- ============================================================
-- 1. COMMON ASSERTION FUNCTIONS
-- ============================================================

CREATE FUNCTION ras_assert(
    p_condition BOOLEAN,
    p_code TEXT,
    p_message TEXT
)
RETURNS VOID
LANGUAGE plpgsql
AS $$
BEGIN
    IF p_condition IS DISTINCT FROM TRUE THEN
        RAISE EXCEPTION USING
            ERRCODE = '23514',
            MESSAGE = p_code,
            DETAIL = p_message;
    END IF;
END;
$$;


CREATE FUNCTION ras_is_string_array(
    p_value JSONB
)
RETURNS BOOLEAN
LANGUAGE plpgsql
IMMUTABLE
AS $$
BEGIN
    IF jsonb_typeof(p_value)
        IS DISTINCT FROM 'array'
    THEN
        RETURN FALSE;
    END IF;

    IF EXISTS (
        SELECT 1
        FROM jsonb_array_elements(p_value) AS x(value)
        WHERE jsonb_typeof(x.value) <> 'string'
           OR x.value #>> '{}' !~ '[^[:space:]]'
    ) THEN
        RETURN FALSE;
    END IF;

    RETURN TRUE;
END;
$$;


CREATE FUNCTION ras_is_unique_array(
    p_value JSONB
)
RETURNS BOOLEAN
LANGUAGE plpgsql
IMMUTABLE
AS $$
BEGIN
    IF jsonb_typeof(p_value)
        IS DISTINCT FROM 'array'
    THEN
        RETURN FALSE;
    END IF;

    RETURN (
        SELECT COUNT(*) = COUNT(DISTINCT x.value)
        FROM jsonb_array_elements(p_value) AS x(value)
    );
END;
$$;


CREATE FUNCTION ras_is_component_array(
    p_value JSONB
)
RETURNS BOOLEAN
LANGUAGE plpgsql
IMMUTABLE
AS $$
DECLARE
    v_item JSONB;
    v_number NUMERIC;
BEGIN
    IF jsonb_typeof(p_value)
        IS DISTINCT FROM 'array'
    THEN
        RETURN FALSE;
    END IF;

    FOR v_item IN
        SELECT value
        FROM jsonb_array_elements(p_value)
    LOOP
        IF jsonb_typeof(v_item) <> 'number' THEN
            RETURN FALSE;
        END IF;

        v_number := (v_item #>> '{}')::NUMERIC;

        IF v_number < 1
            OR v_number > 2147483647
            OR trunc(v_number) <> v_number
        THEN
            RETURN FALSE;
        END IF;
    END LOOP;

    RETURN ras_is_unique_array(p_value);
END;
$$;


-- ============================================================
-- 2. ASSET INSERT GUARD
--
-- All newly registered records begin as draft / dormant.
-- Imported records may not bypass the lifecycle.
-- ============================================================

CREATE FUNCTION ras_guard_entry_insert()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    PERFORM ras_assert(
        NEW.validation_status = 'draft'
        AND NEW.metabolic_status = 'dormant'
        AND NEW.state_revision = 0
        AND NEW.finalized_at IS NULL
        AND NEW.last_verified_at IS NULL
        AND NEW.review_due_at IS NULL
        AND NEW.review_required = FALSE,
        'INVALID_INITIAL_STATE',
        'New reasoning records must begin as draft/dormant.'
    );

    RETURN NEW;
END;
$$;


CREATE TRIGGER trg_ras_entry_insert
BEFORE INSERT ON sie_entry
FOR EACH ROW
EXECUTE FUNCTION ras_guard_entry_insert();


-- ============================================================
-- 3. APPEND-ONLY HISTORY
--
-- Ordinary RAS operation cannot rewrite or delete events.
-- Corrections must be represented by new events.
-- ============================================================

CREATE FUNCTION ras_deny_history_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    RAISE EXCEPTION USING
        ERRCODE = '55000',
        MESSAGE = 'APPEND_ONLY_HISTORY',
        DETAIL = format(
            '%s is forbidden on %s',
            TG_OP,
            TG_TABLE_NAME
        );
END;
$$;


CREATE TRIGGER trg_ras_validation_append_only
BEFORE UPDATE OR DELETE
ON sie_validation_event
FOR EACH ROW
EXECUTE FUNCTION ras_deny_history_mutation();


CREATE TRIGGER trg_ras_usage_append_only
BEFORE UPDATE OR DELETE
ON sie_usage
FOR EACH ROW
EXECUTE FUNCTION ras_deny_history_mutation();


CREATE TRIGGER trg_ras_metabolism_append_only
BEFORE UPDATE OR DELETE
ON sie_metabolism_event
FOR EACH ROW
EXECUTE FUNCTION ras_deny_history_mutation();


-- ============================================================
-- 4. DELETE AND TRUNCATE PROTECTION
--
-- Ordinary metabolism is logical exclusion, not deletion.
-- Administrative retention exceptions are outside this script.
-- ============================================================

CREATE FUNCTION ras_deny_entry_delete()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    RAISE EXCEPTION USING
        ERRCODE = '55000',
        MESSAGE = 'ASSET_DELETE_FORBIDDEN',
        DETAIL = 'Use lifecycle archival or authorized invalidation.';
END;
$$;


CREATE TRIGGER trg_ras_entry_delete
BEFORE DELETE ON sie_entry
FOR EACH ROW
EXECUTE FUNCTION ras_deny_entry_delete();


DO $$
DECLARE
    v_table TEXT;
BEGIN
    FOREACH v_table IN ARRAY ARRAY[
        'sie_entry',
        'sie_source',
        'sie_assumption',
        'sie_evidence',
        'sie_reasoning_step',
        'sie_entry_link',
        'sie_tag',
        'sie_entry_tag',
        'sie_usage',
        'sie_validation_event',
        'sie_metabolism_event'
    ]
    LOOP
        EXECUTE format(
            'CREATE TRIGGER trg_ras_no_truncate
             BEFORE TRUNCATE ON %I
             FOR EACH STATEMENT
             EXECUTE FUNCTION ras_deny_history_mutation()',
            v_table
        );
    END LOOP;
END;
$$;


-- ============================================================
-- 5. FINALIZED CHILD CONTENT PROTECTION
--
-- Protect:
--   sources
--   assumptions
--   evidence
--   reasoning steps
--   outgoing asset relationships
--
-- Incoming references from other assets do not alter the
-- finalized content of the referenced asset.
-- ============================================================

CREATE FUNCTION ras_guard_child_content()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_entry_id UUID;
    v_old_entry_id UUID;
    v_finalized_at TIMESTAMPTZ;
BEGIN
    IF TG_TABLE_NAME = 'sie_entry_link' THEN

        IF TG_OP = 'DELETE' THEN
            v_entry_id := OLD.source_entry_id;
        ELSE
            v_entry_id := NEW.source_entry_id;
        END IF;

        IF TG_OP = 'UPDATE' THEN
            v_old_entry_id := OLD.source_entry_id;
        END IF;

    ELSE

        IF TG_OP = 'DELETE' THEN
            v_entry_id := OLD.entry_id;
        ELSE
            v_entry_id := NEW.entry_id;
        END IF;

        IF TG_OP = 'UPDATE' THEN
            v_old_entry_id := OLD.entry_id;
        END IF;

    END IF;

    IF TG_OP = 'UPDATE' THEN
        PERFORM ras_assert(
            NEW.id = OLD.id
            AND v_entry_id = v_old_entry_id
            AND NEW.created_at = OLD.created_at,
            'CHILD_IDENTITY_IMMUTABLE',
            'Child identity, owner and creation time cannot change.'
        );
    END IF;

    -- Serialize child mutation with candidate finalization.

    SELECT finalized_at
    INTO v_finalized_at
    FROM sie_entry
    WHERE id = v_entry_id
    FOR UPDATE;

    PERFORM ras_assert(
        FOUND,
        'ASSET_NOT_FOUND',
        'The owning reasoning record does not exist.'
    );

    PERFORM ras_assert(
        v_finalized_at IS NULL,
        'FINALIZED_CHILD_IMMUTABLE',
        'Finalized reasoning content cannot be modified.'
    );

    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    END IF;

    RETURN NEW;
END;
$$;


CREATE TRIGGER trg_ras_child_source
BEFORE INSERT OR UPDATE OR DELETE
ON sie_source
FOR EACH ROW
EXECUTE FUNCTION ras_guard_child_content();


CREATE TRIGGER trg_ras_child_assumption
BEFORE INSERT OR UPDATE OR DELETE
ON sie_assumption
FOR EACH ROW
EXECUTE FUNCTION ras_guard_child_content();


CREATE TRIGGER trg_ras_child_evidence
BEFORE INSERT OR UPDATE OR DELETE
ON sie_evidence
FOR EACH ROW
EXECUTE FUNCTION ras_guard_child_content();


CREATE TRIGGER trg_ras_child_step
BEFORE INSERT OR UPDATE OR DELETE
ON sie_reasoning_step
FOR EACH ROW
EXECUTE FUNCTION ras_guard_child_content();


-- ============================================================
-- 6. LOCAL REFERENCE VALIDATION
-- ============================================================

CREATE FUNCTION ras_validate_step_references(
    p_entry_id UUID,
    p_assumption_refs JSONB,
    p_evidence_refs JSONB
)
RETURNS VOID
LANGUAGE plpgsql
AS $$
BEGIN
    PERFORM ras_assert(
        ras_is_string_array(p_assumption_refs)
        AND ras_is_unique_array(p_assumption_refs),
        'INVALID_ASSUMPTION_REFS',
        'Assumption references must be unique local strings.'
    );

    PERFORM ras_assert(
        ras_is_string_array(p_evidence_refs)
        AND ras_is_unique_array(p_evidence_refs),
        'INVALID_EVIDENCE_REFS',
        'Evidence references must be unique local strings.'
    );

    PERFORM ras_assert(
        NOT EXISTS (
            SELECT 1
            FROM jsonb_array_elements_text(
                p_assumption_refs
            ) AS x(ref)
            WHERE NOT EXISTS (
                SELECT 1
                FROM sie_assumption a
                WHERE a.entry_id = p_entry_id
                  AND a.assumption_id = x.ref
            )
        ),
        'ASSUMPTION_REFERENCE_NOT_FOUND',
        'A referenced local assumption does not exist.'
    );

    PERFORM ras_assert(
        NOT EXISTS (
            SELECT 1
            FROM jsonb_array_elements_text(
                p_evidence_refs
            ) AS x(ref)
            WHERE NOT EXISTS (
                SELECT 1
                FROM sie_evidence e
                WHERE e.entry_id = p_entry_id
                  AND e.evidence_id = x.ref
            )
        ),
        'EVIDENCE_REFERENCE_NOT_FOUND',
        'A referenced local evidence item does not exist.'
    );
END;
$$;


CREATE FUNCTION ras_validate_component_refs(
    p_entry_id UUID,
    p_component_refs JSONB
)
RETURNS VOID
LANGUAGE plpgsql
AS $$
BEGIN
    PERFORM ras_assert(
        ras_is_component_array(p_component_refs),
        'INVALID_COMPONENT_REFS',
        'Component references must be unique positive integers.'
    );

    PERFORM ras_assert(
        NOT EXISTS (
            SELECT 1
            FROM jsonb_array_elements_text(
                p_component_refs
            ) AS x(ref)
            WHERE NOT EXISTS (
                SELECT 1
                FROM sie_reasoning_step s
                WHERE s.entry_id = p_entry_id
                  AND s.step_no = x.ref::NUMERIC
            )
        ),
        'COMPONENT_REFERENCE_NOT_FOUND',
        'A selected reasoning step does not exist.'
    );
END;
$$;


-- ============================================================
-- 7. CANDIDATE STRUCTURAL VALIDATION
--
-- Drafts may remain incomplete.
-- Candidate admission requires local structural completeness.
-- ============================================================

CREATE FUNCTION ras_validate_candidate(
    p_entry sie_entry
)
RETURNS VOID
LANGUAGE plpgsql
AS $$
DECLARE
    v_step RECORD;
BEGIN
    PERFORM ras_assert(
        p_entry.problem_statement IS NOT NULL
        AND p_entry.problem_statement ~ '[^[:space:]]'
        AND p_entry.conclusion IS NOT NULL
        AND p_entry.conclusion ~ '[^[:space:]]',
        'STRUCTURE_INVALID',
        'Candidate requires a problem statement and conclusion.'
    );

    PERFORM ras_assert(
        ras_is_string_array(p_entry.structural_input)
        AND ras_is_string_array(p_entry.structural_process)
        AND ras_is_string_array(p_entry.structural_output)
        AND ras_is_string_array(p_entry.failure_conditions)
        AND ras_is_string_array(
            p_entry.invalidation_conditions
        ),
        'STRUCTURAL_DNA_INVALID',
        'Structural DNA fields must be string arrays.'
    );

    PERFORM ras_assert(
        jsonb_array_length(p_entry.structural_input) > 0
        AND jsonb_array_length(p_entry.structural_process) > 0
        AND jsonb_array_length(p_entry.structural_output) > 0,
        'STRUCTURAL_DNA_INCOMPLETE',
        'Input, process and output must be declared.'
    );

    PERFORM ras_assert(
        jsonb_typeof(p_entry.applicability) = 'object'
        AND jsonb_typeof(
            p_entry.applicability -> 'domain'
        ) = 'string'
        AND jsonb_typeof(
            p_entry.applicability -> 'scope'
        ) = 'string'
        AND p_entry.applicability ->> 'domain'
            ~ '[^[:space:]]'
        AND p_entry.applicability ->> 'scope'
            ~ '[^[:space:]]',
        'APPLICABILITY_INVALID',
        'A candidate requires a declared domain and scope.'
    );

    PERFORM ras_assert(
        EXISTS (
            SELECT 1
            FROM sie_reasoning_step
            WHERE entry_id = p_entry.id
        ),
        'REASONING_STEPS_REQUIRED',
        'A candidate must contain at least one reasoning step.'
    );

    FOR v_step IN
        SELECT assumption_refs, evidence_refs
        FROM sie_reasoning_step
        WHERE entry_id = p_entry.id
    LOOP
        PERFORM ras_validate_step_references(
            p_entry.id,
            v_step.assumption_refs,
            v_step.evidence_refs
        );
    END LOOP;
END;
$$;


-- ============================================================
-- 8. DEPENDENCY GRAPH INTEGRITY
--
-- depends_on and derived_from form a combined acyclic graph.
--
-- A transaction-level advisory lock serializes graph writes.
-- Graph mutations use READ COMMITTED to avoid stale snapshots.
-- ============================================================

CREATE FUNCTION ras_lock_dependency_graph()
RETURNS VOID
LANGUAGE plpgsql
AS $$
BEGIN
    PERFORM ras_assert(
        current_setting('transaction_isolation')
            = 'read committed',
        'UNSUPPORTED_GRAPH_ISOLATION',
        'Graph mutations require READ COMMITTED isolation.'
    );

    PERFORM pg_advisory_xact_lock(
        812431,
        1
    );
END;
$$;


CREATE FUNCTION ras_guard_entry_link()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_entry_id UUID;
    v_finalized_at TIMESTAMPTZ;
    v_excluded_id UUID;
    v_cycle BOOLEAN;
BEGIN
    PERFORM ras_lock_dependency_graph();

    IF TG_OP = 'DELETE' THEN
        v_entry_id := OLD.source_entry_id;
    ELSE
        v_entry_id := NEW.source_entry_id;
    END IF;

    IF TG_OP = 'UPDATE' THEN
        PERFORM ras_assert(
            NEW.id = OLD.id
            AND NEW.source_entry_id = OLD.source_entry_id
            AND NEW.created_at = OLD.created_at,
            'LINK_IDENTITY_IMMUTABLE',
            'Link identity and source owner cannot change.'
        );

        v_excluded_id := OLD.id;
    ELSE
        v_excluded_id := NULL;
    END IF;

    SELECT finalized_at
    INTO v_finalized_at
    FROM sie_entry
    WHERE id = v_entry_id
    FOR UPDATE;

    PERFORM ras_assert(
        FOUND,
        'ASSET_NOT_FOUND',
        'The source reasoning record does not exist.'
    );

    PERFORM ras_assert(
        v_finalized_at IS NULL,
        'FINALIZED_LINK_IMMUTABLE',
        'Outgoing links of finalized records cannot change.'
    );

    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    END IF;

    PERFORM ras_assert(
        NEW.source_entry_id <> NEW.target_entry_id,
        'SELF_RELATIONSHIP',
        'A reasoning record cannot reference itself.'
    );

    IF NEW.relation IN (
        'depends_on',
        'derived_from'
    ) THEN

        WITH RECURSIVE reachable(record_id) AS (

            SELECT NEW.target_entry_id

            UNION

            SELECT l.target_entry_id
            FROM sie_entry_link l
            JOIN reachable r
              ON l.source_entry_id = r.record_id
            WHERE l.relation IN (
                'depends_on',
                'derived_from'
            )
            AND (
                v_excluded_id IS NULL
                OR l.id <> v_excluded_id
            )

        )
        SELECT EXISTS (
            SELECT 1
            FROM reachable
            WHERE record_id = NEW.source_entry_id
        )
        INTO v_cycle;

        PERFORM ras_assert(
            NOT v_cycle,
            'DEPENDENCY_CYCLE_DETECTED',
            'Combined dependency and derivation graph must be acyclic.'
        );

    END IF;

    RETURN NEW;
END;
$$;


CREATE TRIGGER trg_ras_entry_link_guard
BEFORE INSERT OR UPDATE OR DELETE
ON sie_entry_link
FOR EACH ROW
EXECUTE FUNCTION ras_guard_entry_link();


-- ============================================================
-- 9. VALIDATION STATE TRANSITION MATRIX
-- ============================================================

CREATE FUNCTION ras_validation_transition_allowed(
    p_previous validation_status,
    p_new validation_status
)
RETURNS BOOLEAN
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT CASE

        WHEN p_previous = p_new THEN TRUE

        WHEN p_previous = 'draft' THEN
            p_new = 'candidate'

        WHEN p_previous = 'candidate' THEN
            p_new = 'review'

        WHEN p_previous = 'review' THEN
            p_new IN (
                'verified',
                'rejected',
                'candidate'
            )

        WHEN p_previous = 'verified' THEN
            p_new = 'review'

        WHEN p_previous = 'rejected' THEN
            p_new = 'review'

        ELSE FALSE

    END;
$$;


-- ============================================================
-- 10. METABOLIC STATE TRANSITION MATRIX
-- ============================================================

CREATE FUNCTION ras_metabolic_transition_allowed(
    p_previous metabolic_status,
    p_new metabolic_status
)
RETURNS BOOLEAN
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT CASE

        WHEN p_previous = p_new THEN TRUE

        WHEN p_previous = 'dormant' THEN
            p_new IN (
                'active',
                'stale',
                'deprecated',
                'archived',
                'obsolete'
            )

        WHEN p_previous = 'active' THEN
            p_new IN (
                'dormant',
                'stale',
                'deprecated',
                'archived',
                'obsolete'
            )

        WHEN p_previous = 'stale' THEN
            p_new IN (
                'dormant',
                'deprecated',
                'archived',
                'obsolete'
            )

        WHEN p_previous = 'deprecated' THEN
            p_new IN (
                'dormant',
                'stale',
                'archived',
                'obsolete'
            )

        WHEN p_previous = 'archived' THEN
            p_new IN (
                'dormant',
                'stale',
                'obsolete'
            )

        WHEN p_previous = 'obsolete' THEN
            p_new = 'stale'

        ELSE FALSE

    END;
$$;


-- ============================================================
-- 11. ACTIVE RESTRICTION RESOLUTION
--
-- Restrictions are reconstructed from append-only events.
-- No separate restriction table is required.
-- ============================================================

CREATE FUNCTION ras_open_restrictions(
    p_entry_id UUID
)
RETURNS TABLE (
    restriction_id TEXT,
    scope JSONB,
    event_id UUID,
    state_revision BIGINT
)
LANGUAGE SQL
STABLE
AS $$
    SELECT
        b.payload ->> 'restriction_id',
        b.payload -> 'scope',
        b.id,
        b.new_state_revision
    FROM sie_metabolism_event b
    WHERE b.entry_id = p_entry_id
      AND b.payload ->> 'restriction_action' = 'block'
      AND NOT EXISTS (
          SELECT 1
          FROM sie_metabolism_event r
          WHERE r.entry_id = b.entry_id
            AND r.payload ->> 'restriction_action'
                = 'release'
            AND r.payload ->> 'restriction_id'
                = b.payload ->> 'restriction_id'
            AND r.new_state_revision
                > b.new_state_revision
      );
$$;


CREATE FUNCTION ras_has_blocking_restriction(
    p_entry_id UUID,
    p_context_id TEXT,
    p_component_refs JSONB DEFAULT '[]'::JSONB
)
RETURNS BOOLEAN
LANGUAGE plpgsql
STABLE
AS $$
DECLARE
    v_restriction RECORD;
    v_scope_type TEXT;
    v_context TEXT;
    v_components JSONB;
BEGIN
    FOR v_restriction IN
        SELECT *
        FROM ras_open_restrictions(p_entry_id)
    LOOP
        v_scope_type :=
            v_restriction.scope ->> 'scope_type';

        v_context :=
            v_restriction.scope ->> 'context_id';

        v_components :=
            v_restriction.scope -> 'component_refs';

        IF v_scope_type IN (
            'asset-wide',
            'unresolved'
        ) THEN
            RETURN TRUE;
        END IF;

        -- Unknown request context cannot establish clearance.

        IF p_context_id IS NULL THEN
            RETURN TRUE;
        END IF;

        IF v_scope_type = 'context' THEN

            IF v_context IS NULL
                OR v_context = p_context_id
            THEN
                RETURN TRUE;
            END IF;

        ELSIF v_scope_type = 'component' THEN

            IF v_context IS NULL
                OR v_context = p_context_id
            THEN

                -- Empty requested component array means full reuse.

                IF p_component_refs = '[]'::JSONB THEN
                    RETURN TRUE;
                END IF;

                IF EXISTS (
                    SELECT 1
                    FROM jsonb_array_elements(
                        p_component_refs
                    ) AS c(value)
                    JOIN jsonb_array_elements(
                        v_components
                    ) AS r(value)
                      ON c.value = r.value
                ) THEN
                    RETURN TRUE;
                END IF;

            END IF;

        ELSE
            RETURN TRUE;
        END IF;
    END LOOP;

    RETURN FALSE;
END;
$$;


-- ============================================================
-- 12. RESTRICTION SCOPE VALIDATION
-- ============================================================

CREATE FUNCTION ras_validate_restriction_scope(
    p_entry_id UUID,
    p_context_id TEXT,
    p_scope JSONB
)
RETURNS VOID
LANGUAGE plpgsql
AS $$
DECLARE
    v_type TEXT;
    v_context TEXT;
    v_components JSONB;
BEGIN
    PERFORM ras_assert(
        jsonb_typeof(p_scope) = 'object'
        AND p_scope ?& ARRAY[
            'scope_type',
            'context_id',
            'component_refs',
            'description'
        ],
        'INVALID_RESTRICTION_SCOPE',
        'Restriction scope is incomplete.'
    );

    v_type := p_scope ->> 'scope_type';
    v_context := p_scope ->> 'context_id';
    v_components := p_scope -> 'component_refs';

    PERFORM ras_assert(
        v_type IN (
            'asset-wide',
            'context',
            'component',
            'unresolved'
        ),
        'INVALID_SCOPE_TYPE',
        'Unknown restriction scope type.'
    );

    PERFORM ras_assert(
        jsonb_typeof(p_scope -> 'description') = 'string'
        AND p_scope ->> 'description' ~ '[^[:space:]]',
        'INVALID_SCOPE_DESCRIPTION',
        'A restriction scope requires a description.'
    );

    PERFORM ras_assert(
        jsonb_typeof(p_scope -> 'context_id')
            IN ('string', 'null')
        AND (
            v_context IS NULL
            OR v_context ~ '[^[:space:]]'
        )
        AND v_context IS NOT DISTINCT FROM p_context_id,
        'RESTRICTION_CONTEXT_MISMATCH',
        'Event context and restriction context must match.'
    );

    PERFORM ras_validate_component_refs(
        p_entry_id,
        v_components
    );

    IF v_type = 'asset-wide' THEN

        PERFORM ras_assert(
            v_context IS NULL
            AND v_components = '[]'::JSONB,
            'INVALID_ASSET_WIDE_SCOPE',
            'Asset-wide restrictions cannot select a context or component.'
        );

    ELSIF v_type = 'context' THEN

        PERFORM ras_assert(
            v_context IS NOT NULL
            AND v_components = '[]'::JSONB,
            'INVALID_CONTEXT_SCOPE',
            'Context restrictions require one declared context.'
        );

    ELSIF v_type = 'component' THEN

        PERFORM ras_assert(
            jsonb_array_length(v_components) > 0,
            'INVALID_COMPONENT_SCOPE',
            'Component restrictions require selected steps.'
        );

    END IF;
END;
$$;


-- ============================================================
-- 13. CERTIFICATE LOCAL GUARD
--
-- This function verifies selected certificate properties.
-- Scientific validity, formula recalculation, observation
-- completeness and registry compatibility remain external.
-- ============================================================

CREATE FUNCTION ras_check_certificate(
    p_entry_id UUID,
    p_certificate_ref TEXT,
    p_context_id TEXT,
    p_policy_id TEXT,
    p_policy_version TEXT,
    p_mode TEXT,
    p_at TIMESTAMPTZ,
    p_max_revision BIGINT
)
RETURNS JSONB
LANGUAGE plpgsql
STABLE
AS $$
DECLARE
    v_event sie_validation_event%ROWTYPE;
    v_entry sie_entry%ROWTYPE;
    v_certificate JSONB;
    v_gates JSONB;
    v_gate TEXT;
BEGIN
    SELECT *
    INTO v_entry
    FROM sie_entry
    WHERE id = p_entry_id;

    PERFORM ras_assert(
        FOUND,
        'ASSET_NOT_FOUND',
        'Certificate target record does not exist.'
    );

    SELECT *
    INTO v_event
    FROM sie_validation_event
    WHERE entry_id = p_entry_id
      AND certificate_id = p_certificate_ref;

    PERFORM ras_assert(
        FOUND,
        'CERTIFICATE_NOT_FOUND',
        'No certificate belongs to the specified record.'
    );

    v_certificate := v_event.certificate;
    v_gates := v_certificate -> 'hard_gates';

    PERFORM ras_assert(
        v_event.event_type = 'verification_decision'
        AND v_event.result = 'pass'
        AND v_event.critical_falsification IS FALSE
        AND v_event.context_id = p_context_id
        AND v_event.policy_id = p_policy_id
        AND v_event.policy_version = p_policy_version,
        'CERTIFICATE_CONTEXT_MISMATCH',
        'Certificate identity, context, policy or result is invalid.'
    );

    PERFORM ras_assert(
        (v_certificate ->> 'asset_id')::UUID
            = v_entry.asset_id
        AND (v_certificate ->> 'asset_version')::INTEGER
            = v_entry.version,
        'CERTIFICATE_ASSET_MISMATCH',
        'Certificate must identify the exact asset version.'
    );

    PERFORM ras_assert(
        v_certificate ->> 'evaluation_basis'
            = 'empirical',
        'SIMULATION_OR_UNKNOWN_CERTIFICATE',
        'Operational reuse requires an empirical certificate.'
    );

    PERFORM ras_assert(
        v_certificate -> 'decision' ->> 'status'
            = 'eligible'
        AND v_certificate
            -> 'decision'
            ->> 'authorized_reuse_mode' = p_mode,
        'CERTIFICATE_MODE_NOT_AUTHORIZED',
        'Certificate does not establish the requested candidate mode.'
    );

    IF p_mode = 'normal' THEN
        PERFORM ras_assert(
            v_certificate ->> 'evaluation_mode'
                = 'standard',
            'STANDARD_VERIFICATION_REQUIRED',
            'Normal reuse requires standard verification.'
        );
    ELSE
        PERFORM ras_assert(
            v_certificate ->> 'evaluation_mode'
                IN ('standard', 'bootstrap'),
            'INVALID_EVALUATION_MODE',
            'Unsupported evaluation certificate mode.'
        );
    END IF;

    FOREACH v_gate IN ARRAY ARRAY[
        'structural_integrity',
        'mandatory_assumptions',
        'required_dependencies',
        'reuse_permission',
        'required_evidence',
        'required_observations',
        'blocking_restriction'
    ]
    LOOP
        PERFORM ras_assert(
            v_gates ->> v_gate = 'pass',
            'MANDATORY_GATE_NOT_PASSED',
            format('Certificate gate %s is not passed.', v_gate)
        );
    END LOOP;

    PERFORM ras_assert(
        v_gates -> 'critical_falsification'
            = 'false'::JSONB
        AND v_gates -> 'mandatory_review_pending'
            = 'false'::JSONB,
        'CERTIFICATE_BLOCKED',
        'Critical falsification or mandatory review is unresolved.'
    );

    PERFORM ras_assert(
        (v_certificate ->> 'evaluated_at')::TIMESTAMPTZ
            <= (v_certificate ->> 'issued_at')::TIMESTAMPTZ
        AND (v_certificate ->> 'issued_at')::TIMESTAMPTZ
            <= p_at
        AND v_event.recorded_at <= p_at,
        'CERTIFICATE_TIME_INVALID',
        'Certificate must exist at the decision time.'
    );

    PERFORM ras_assert(
        p_at < (
            v_certificate
                -> 'review'
                ->> 'review_due_at'
        )::TIMESTAMPTZ
        AND v_certificate
            -> 'review'
            -> 'review_required' = 'false'::JSONB,
        'CERTIFICATE_EXPIRED',
        'Certificate review deadline has been reached.'
    );

    PERFORM ras_assert(
        (v_certificate
            ->> 'evaluated_state_revision')::BIGINT
            <= p_max_revision,
        'CERTIFICATE_REVISION_INVALID',
        'Certificate refers to a future operational revision.'
    );

    -- Reject explicit supersession recorded before the decision.

    PERFORM ras_assert(
        NOT EXISTS (
            SELECT 1
            FROM sie_validation_event e
            WHERE e.entry_id = p_entry_id
              AND e.recorded_at <= p_at
              AND (
                  e.certificate
                      -> 'provenance'
                      -> 'supersedes_certificate_refs'
              ) ? p_certificate_ref
        ),
        'CERTIFICATE_SUPERSEDED',
        'A newer certificate explicitly supersedes this snapshot.'
    );

    RETURN v_certificate;
END;
$$;


-- ============================================================
-- 14. METABOLISM EVENT VALIDATION
-- ============================================================

CREATE FUNCTION ras_guard_metabolism_event()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_entry sie_entry%ROWTYPE;
    v_validation sie_validation_event%ROWTYPE;
    v_block sie_metabolism_event%ROWTYPE;
    v_action TEXT;
    v_restriction_id TEXT;
    v_scope JSONB;
    v_certificate JSONB;
    v_key TEXT;
    v_current_metadata JSONB;
BEGIN
    -- Serialize all operational changes to the same record.

    SELECT *
    INTO v_entry
    FROM sie_entry
    WHERE id = NEW.entry_id
    FOR UPDATE;

    PERFORM ras_assert(
        FOUND,
        'ASSET_NOT_FOUND',
        'Metabolism target record does not exist.'
    );

    PERFORM ras_assert(
        v_entry.state_revision = NEW.previous_state_revision
        AND v_entry.validation_status
            = NEW.previous_validation_status
        AND v_entry.metabolic_status
            = NEW.previous_metabolic_status,
        'STATE_CONFLICT',
        'Metabolism event does not match the current projection.'
    );

    PERFORM ras_assert(
        NEW.new_state_revision::NUMERIC
            = NEW.previous_state_revision::NUMERIC + 1,
        'INVALID_REVISION_INCREMENT',
        'Each committed metabolism event increments revision by one.'
    );

    PERFORM ras_assert(
        ras_validation_transition_allowed(
            NEW.previous_validation_status,
            NEW.new_validation_status
        ),
        'INVALID_VALIDATION_TRANSITION',
        'Validation state transition is not permitted.'
    );

    PERFORM ras_assert(
        ras_metabolic_transition_allowed(
            NEW.previous_metabolic_status,
            NEW.new_metabolic_status
        ),
        'INVALID_METABOLIC_TRANSITION',
        'Metabolic state transition is not permitted.'
    );

    PERFORM ras_assert(
        NEW.recorded_at >= NEW.occurred_at
        AND NEW.recorded_at >= v_entry.updated_at,
        'METABOLISM_TIME_INVALID',
        'Recorded time cannot precede the current projection.'
    );

    v_current_metadata := jsonb_build_object(
        'review_required', v_entry.review_required,
        'last_verified_at', v_entry.last_verified_at,
        'review_due_at', v_entry.review_due_at,
        'finalized_at', v_entry.finalized_at
    ) || v_entry.permissions;

    -- Validate supplied previous operational metadata.

    PERFORM ras_assert(
        v_current_metadata @> NEW.previous_metadata,
        'PREVIOUS_METADATA_MISMATCH',
        'Previous operational metadata differs from the current state.'
    );

    -- Only recognized operational fields may modify the projection.

    FOR v_key IN
        SELECT jsonb_object_keys(NEW.new_metadata)
    LOOP
        PERFORM ras_assert(
            v_key IN (
                'review_required',
                'last_verified_at',
                'review_due_at',
                'finalized_at',
                'normal_reuse',
                'evaluation_reuse',
                'partial_reuse',
                'attribution_required'
            ),
            'UNSUPPORTED_OPERATIONAL_FIELD',
            format('Unsupported projection field: %s', v_key)
        );

        PERFORM ras_assert(
            NEW.previous_metadata ? v_key,
            'PREVIOUS_METADATA_REQUIRED',
            format('Previous value required for field: %s', v_key)
        );
    END LOOP;

    -- Permission fields may only be changed by permission_change.

    FOREACH v_key IN ARRAY ARRAY[
        'normal_reuse',
        'evaluation_reuse',
        'partial_reuse',
        'attribution_required'
    ]
    LOOP
        IF NEW.new_metadata ? v_key THEN

            PERFORM ras_assert(
                jsonb_typeof(
                    NEW.new_metadata -> v_key
                ) = 'boolean',
                'INVALID_PERMISSION_VALUE',
                'Permission values must be boolean.'
            );

            IF NEW.new_metadata -> v_key
                IS DISTINCT FROM
                v_current_metadata -> v_key
            THEN
                PERFORM ras_assert(
                    NEW.event_type = 'permission_change',
                    'PERMISSION_CHANGE_EVENT_REQUIRED',
                    'Permission changes require a dedicated event.'
                );
            END IF;

        END IF;
    END LOOP;

    IF NEW.new_metadata ? 'review_required' THEN
        PERFORM ras_assert(
            jsonb_typeof(
                NEW.new_metadata -> 'review_required'
            ) = 'boolean',
            'INVALID_REVIEW_VALUE',
            'Review-required flag must be boolean.'
        );
    END IF;

    -- Resolve referenced validation observation.

    IF NEW.validation_event_ref IS NOT NULL THEN

        SELECT *
        INTO v_validation
        FROM sie_validation_event
        WHERE entry_id = NEW.entry_id
          AND id = NEW.validation_event_ref;

        PERFORM ras_assert(
            FOUND
            AND v_validation.recorded_at <= NEW.recorded_at,
            'INVALID_VALIDATION_REFERENCE',
            'Supporting validation event is missing or from the future.'
        );

    END IF;

    -- Candidate finalization.

    IF NEW.previous_validation_status = 'draft'
       AND NEW.new_validation_status = 'candidate'
    THEN

        PERFORM ras_assert(
            NEW.event_type = 'validation_transition'
            AND NEW.new_metadata ? 'finalized_at'
            AND NEW.new_metadata ->> 'finalized_at'
                IS NOT NULL,
            'FINALIZATION_REQUIRED',
            'Candidate admission must establish finalization time.'
        );

        PERFORM ras_validate_candidate(v_entry);

    ELSIF NEW.new_metadata ? 'finalized_at' THEN

        PERFORM ras_assert(
            NEW.new_metadata -> 'finalized_at'
                IS NOT DISTINCT FROM
                v_current_metadata -> 'finalized_at',
            'FINALIZATION_IMMUTABLE',
            'The finalization boundary cannot be changed.'
        );

    END IF;

    -- Verified state requires successful supporting verification.

    IF NEW.new_validation_status = 'verified'
       AND NEW.previous_validation_status <> 'verified'
    THEN

        PERFORM ras_assert(
            NEW.event_type = 'validation_transition'
            AND NEW.validation_event_ref IS NOT NULL
            AND v_validation.event_type
                = 'verification_decision'
            AND v_validation.result = 'pass'
            AND v_validation.certificate IS NOT NULL
            AND v_validation.certificate
                ->> 'evaluation_basis' = 'empirical',
            'VERIFICATION_DECISION_REQUIRED',
            'Entering verified requires an empirical verification pass.'
        );

        PERFORM ras_assert(
            NEW.payload ->> 'certificate_ref'
                = v_validation.certificate_id
            AND NEW.new_metadata ->> 'last_verified_at'
                IS NOT NULL
            AND (
                NEW.new_metadata ->> 'last_verified_at'
            )::TIMESTAMPTZ = (
                v_validation.certificate
                    -> 'review'
                    ->> 'last_verified_at'
            )::TIMESTAMPTZ,
            'VERIFICATION_METADATA_MISMATCH',
            'Verification timestamp must match the certificate.'
        );

    END IF;

    -- Review timestamps cannot be advanced without verification.

    IF NEW.new_metadata ? 'last_verified_at'
       AND NEW.new_metadata -> 'last_verified_at'
           IS DISTINCT FROM
           v_current_metadata -> 'last_verified_at'
    THEN

        PERFORM ras_assert(
            NEW.validation_event_ref IS NOT NULL
            AND v_validation.event_type
                = 'verification_decision'
            AND v_validation.result = 'pass'
            AND v_validation.certificate
                ->> 'evaluation_basis' = 'empirical'
            AND (
                NEW.new_metadata ->> 'last_verified_at'
            )::TIMESTAMPTZ = (
                v_validation.certificate
                    -> 'review'
                    ->> 'last_verified_at'
            )::TIMESTAMPTZ
            AND (
                v_entry.last_verified_at IS NULL
                OR (
                    NEW.new_metadata ->> 'last_verified_at'
                )::TIMESTAMPTZ >= v_entry.last_verified_at
            ),
            'UNAUTHORIZED_VERIFICATION_TIMESTAMP',
            'Verification time requires a successful current assessment.'
        );

    END IF;

    IF (
        NEW.new_metadata ? 'review_due_at'
        AND NEW.new_metadata -> 'review_due_at'
            IS DISTINCT FROM
            v_current_metadata -> 'review_due_at'
    ) OR (
        v_entry.review_required
        AND NEW.new_metadata -> 'review_required'
            = 'false'::JSONB
    ) THEN

        PERFORM ras_assert(
            NEW.validation_event_ref IS NOT NULL
            AND v_validation.event_type
                = 'verification_decision'
            AND v_validation.result = 'pass'
            AND v_validation.certificate
                ->> 'evaluation_basis' = 'empirical',
            'REVIEW_UPDATE_REQUIRES_VERIFICATION',
            'Review clearance requires successful verification.'
        );

        IF NEW.new_metadata ? 'review_due_at' THEN
            PERFORM ras_assert(
                (
                    NEW.new_metadata ->> 'review_due_at'
                )::TIMESTAMPTZ = (
                    v_validation.certificate
                        -> 'review'
                        ->> 'review_due_at'
                )::TIMESTAMPTZ,
                'REVIEW_DEADLINE_MISMATCH',
                'Review deadline must match the certificate.'
            );
        END IF;

    END IF;

    -- Restriction processing.

    v_action := NEW.payload ->> 'restriction_action';

    v_restriction_id :=
        NEW.payload ->> 'restriction_id';

    v_scope := NEW.payload -> 'scope';

    PERFORM ras_assert(
        v_action IN ('none', 'block', 'release'),
        'INVALID_RESTRICTION_ACTION',
        'Unsupported restriction operation.'
    );

    IF v_action IN ('block', 'release') THEN

        PERFORM ras_assert(
            v_restriction_id IS NOT NULL
            AND v_restriction_id ~ '[^[:space:]]',
            'RESTRICTION_ID_REQUIRED',
            'Blocking and release require an exact restriction identity.'
        );

        PERFORM ras_validate_restriction_scope(
            NEW.entry_id,
            NEW.context_id,
            v_scope
        );

    END IF;

    IF v_action = 'block' THEN

        PERFORM ras_assert(
            NOT EXISTS (
                SELECT 1
                FROM sie_metabolism_event e
                WHERE e.entry_id = NEW.entry_id
                  AND e.payload ->> 'restriction_action'
                      = 'block'
                  AND e.payload ->> 'restriction_id'
                      = v_restriction_id
            ),
            'DUPLICATE_RESTRICTION_ID',
            'Restriction identities cannot be reused.'
        );

        PERFORM ras_assert(
            NEW.validation_event_ref IS NOT NULL
            OR NEW.authorization_ref IS NOT NULL,
            'RESTRICTION_BASIS_REQUIRED',
            'A restriction requires an observation or authorized decision.'
        );

        IF v_scope ->> 'scope_type' IN (
            'asset-wide',
            'unresolved'
        ) THEN

            PERFORM ras_assert(
                NEW.new_metabolic_status <> 'active',
                'GLOBAL_BLOCK_ACTIVE_CONFLICT',
                'Whole-record or unresolved restrictions prohibit active state.'
            );

        END IF;

    ELSIF v_action = 'release' THEN

        SELECT *
        INTO v_block
        FROM sie_metabolism_event e
        WHERE e.entry_id = NEW.entry_id
          AND e.payload ->> 'restriction_action' = 'block'
          AND e.payload ->> 'restriction_id'
              = v_restriction_id;

        PERFORM ras_assert(
            FOUND,
            'RESTRICTION_NOT_FOUND',
            'No matching blocking event exists.'
        );

        PERFORM ras_assert(
            EXISTS (
                SELECT 1
                FROM ras_open_restrictions(NEW.entry_id) r
                WHERE r.restriction_id = v_restriction_id
            ),
            'RESTRICTION_ALREADY_RELEASED',
            'The selected restriction is no longer open.'
        );

        PERFORM ras_assert(
            NEW.authorization_ref IS NOT NULL
            AND NEW.validation_event_ref IS NOT NULL
            AND v_validation.result = 'pass'
            AND v_validation.critical_falsification
                IS DISTINCT FROM TRUE,
            'RESTRICTION_RELEASE_NOT_AUTHORIZED',
            'Restriction release requires supporting evaluation and authority.'
        );

        PERFORM ras_assert(
            v_validation.recorded_at >= v_block.recorded_at
            AND v_validation.context_id
                IS NOT DISTINCT FROM NEW.context_id,
            'RESTRICTION_RELEASE_EVIDENCE_MISMATCH',
            'Release evaluation must be current and scope-compatible.'
        );

        PERFORM ras_assert(
            v_scope ->> 'scope_type' <> 'unresolved'
            AND v_scope = v_block.payload -> 'scope',
            'RESTRICTION_SCOPE_MISMATCH',
            'Release must identify the original resolved scope.'
        );

        PERFORM ras_assert(
            v_validation.payload ->> 'outcome_basis'
                = 'empirical',
            'SIMULATED_RELEASE_FORBIDDEN',
            'Simulation cannot release an operational restriction.'
        );

    ELSE

        PERFORM ras_assert(
            v_restriction_id IS NULL,
            'UNEXPECTED_RESTRICTION_ID',
            'An ordinary event cannot claim a restriction identity.'
        );

    END IF;

    -- Critical protection must be based on a critical observation.

    IF NEW.payload -> 'critical_falsification'
        = 'true'::JSONB
    THEN

        PERFORM ras_assert(
            NEW.event_type = 'invalidation'
            AND v_action = 'block'
            AND NEW.payload ->> 'priority_class' = 'P0'
            AND NEW.validation_event_ref IS NOT NULL
            AND v_validation.critical_falsification IS TRUE
            AND v_validation.result = 'fail'
            AND v_scope
                = v_validation.payload -> 'affected_scope',
            'CRITICAL_PROTECTION_INVALID',
            'Critical protection must match its supporting observation.'
        );

    END IF;

    -- Exceptional obsolete recovery.

    IF NEW.previous_metabolic_status = 'obsolete'
       AND NEW.new_metabolic_status = 'stale'
    THEN

        PERFORM ras_assert(
            NEW.event_type = 'reactivation'
            AND NEW.authorization_ref IS NOT NULL
            AND NEW.new_validation_status = 'review'
            AND NEW.new_metadata -> 'review_required'
                = 'true'::JSONB
            AND NEW.payload -> 'exceptional_reevaluation'
                = 'true'::JSONB
            AND v_action = 'none'
            AND jsonb_typeof(
                NEW.payload -> 'evidence_refs'
            ) = 'array',
            'EXCEPTIONAL_REEVALUATION_REQUIRED',
            'Obsolete recovery requires authorized reevaluation.'
        );

        PERFORM ras_assert(
            jsonb_array_length(
                NEW.payload -> 'evidence_refs'
            ) > 0,
            'NEW_EVIDENCE_REQUIRED',
            'Exceptional recovery requires supporting evidence.'
        );

    END IF;

    -- Activation is separate from verification and recovery.

    IF NEW.event_type = 'activation' THEN

        PERFORM ras_assert(
            NEW.authorization_ref IS NOT NULL
            AND NEW.context_id IS NOT NULL
            AND v_entry.validation_status = 'verified'
            AND v_entry.metabolic_status = 'dormant'
            AND v_entry.review_required = FALSE
            AND v_entry.permissions -> 'normal_reuse'
                = 'true'::JSONB
            AND v_entry.review_due_at IS NOT NULL
            AND NEW.recorded_at < v_entry.review_due_at
            AND NEW.payload ->> 'evaluation_basis'
                = 'empirical',
            'ACTIVATION_PRECONDITION_FAILED',
            'Activation requires verified dormant state and current permissions.'
        );

        v_certificate := ras_check_certificate(
            NEW.entry_id,
            NEW.payload ->> 'certificate_ref',
            NEW.context_id,
            NEW.policy_id,
            NEW.policy_version,
            'normal',
            NEW.recorded_at,
            v_entry.state_revision
        );

        PERFORM ras_assert(
            v_validation.certificate_id
                = NEW.payload ->> 'certificate_ref',
            'ACTIVATION_CERTIFICATE_MISMATCH',
            'Activation reference must identify its certificate issuer.'
        );

        PERFORM ras_assert(
            NOT ras_has_blocking_restriction(
                NEW.entry_id,
                NEW.context_id,
                '[]'::JSONB
            ),
            'ACTIVE_RESTRICTION',
            'An applicable restriction prevents activation.'
        );

    END IF;

    -- Full-scope obsolescence requires explicit authorization.

    IF NEW.new_metabolic_status = 'obsolete'
       AND NEW.previous_metabolic_status <> 'obsolete'
    THEN

        PERFORM ras_assert(
            NEW.authorization_ref IS NOT NULL
            AND NEW.validation_event_ref IS NOT NULL
            AND v_validation.result = 'fail',
            'OBSOLESCENCE_NOT_AUTHORIZED',
            'Obsolescence requires supported authorized invalidation.'
        );

    END IF;

    IF NEW.event_type IN (
        'permission_change',
        'archival'
    ) THEN

        PERFORM ras_assert(
            NEW.authorization_ref IS NOT NULL,
            'AUTHORIZATION_REQUIRED',
            'This operational change requires explicit authorization.'
        );

    END IF;

    -- Reject meaningless revision increments.

    PERFORM ras_assert(
        NEW.previous_validation_status
            <> NEW.new_validation_status
        OR NEW.previous_metabolic_status
            <> NEW.new_metabolic_status
        OR NOT (
            v_current_metadata @> NEW.new_metadata
        )
        OR v_action IN ('block', 'release'),
        'NO_OPERATIONAL_CHANGE',
        'An event must change state, metadata or restriction history.'
    );

    RETURN NEW;
END;
$$;


CREATE TRIGGER trg_ras_metabolism_guard
BEFORE INSERT ON sie_metabolism_event
FOR EACH ROW
EXECUTE FUNCTION ras_guard_metabolism_event();


-- ============================================================
-- 15. OPERATIONAL PROJECTION
--
-- Apply the accepted event to sie_entry in the same transaction.
-- ============================================================

CREATE FUNCTION ras_apply_metabolism_event()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_rows INTEGER;
BEGIN
    UPDATE sie_entry e
    SET
        validation_status = NEW.new_validation_status,

        metabolic_status = NEW.new_metabolic_status,

        state_revision = NEW.new_state_revision,

        review_required = CASE
            WHEN NEW.new_metadata ? 'review_required'
            THEN (
                NEW.new_metadata ->> 'review_required'
            )::BOOLEAN
            ELSE e.review_required
        END,

        last_verified_at = CASE
            WHEN NEW.new_metadata ? 'last_verified_at'
            THEN (
                NEW.new_metadata ->> 'last_verified_at'
            )::TIMESTAMPTZ
            ELSE e.last_verified_at
        END,

        review_due_at = CASE
            WHEN NEW.new_metadata ? 'review_due_at'
            THEN (
                NEW.new_metadata ->> 'review_due_at'
            )::TIMESTAMPTZ
            ELSE e.review_due_at
        END,

        finalized_at = CASE
            WHEN NEW.new_metadata ? 'finalized_at'
            THEN (
                NEW.new_metadata ->> 'finalized_at'
            )::TIMESTAMPTZ
            ELSE e.finalized_at
        END,

        permissions = e.permissions || (
            NEW.new_metadata
                - 'review_required'
                - 'last_verified_at'
                - 'review_due_at'
                - 'finalized_at'
        ),

        updated_at = NEW.recorded_at

    WHERE e.id = NEW.entry_id
      AND e.state_revision = NEW.previous_state_revision;

    GET DIAGNOSTICS v_rows = ROW_COUNT;

    PERFORM ras_assert(
        v_rows = 1,
        'STATE_PROJECTION_FAILED',
        'Metabolism event could not update its exact revision.'
    );

    RETURN NEW;
END;
$$;


CREATE TRIGGER trg_ras_metabolism_apply
AFTER INSERT ON sie_metabolism_event
FOR EACH ROW
EXECUTE FUNCTION ras_apply_metabolism_event();


-- ============================================================
-- 16. ENTRY UPDATE GUARD
--
-- Prevent direct operational state updates.
--
-- Any operational change must match an already inserted
-- metabolism event for the next revision.
-- ============================================================

CREATE FUNCTION ras_guard_entry_update()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_event sie_metabolism_event%ROWTYPE;
    v_old_content JSONB;
    v_new_content JSONB;
    v_old_metadata JSONB;
    v_new_metadata JSONB;
    v_expected_metadata JSONB;
BEGIN
    PERFORM ras_assert(
        NEW.id = OLD.id
        AND NEW.asset_id = OLD.asset_id
        AND NEW.version = OLD.version
        AND NEW.created_at = OLD.created_at,
        'ASSET_IDENTITY_IMMUTABLE',
        'Record identity, logical identity and version cannot change.'
    );

    PERFORM ras_assert(
        NEW.updated_at >= OLD.updated_at,
        'ASSET_TIMESTAMP_REGRESSION',
        'Updated time cannot move backwards.'
    );

    -- Extract substantive content fields.
    -- search_vector is generated from these fields.

    v_old_content := to_jsonb(OLD) - ARRAY[
        'validation_status',
        'metabolic_status',
        'state_revision',
        'review_required',
        'last_verified_at',
        'review_due_at',
        'finalized_at',
        'permissions',
        'updated_at',
        'search_vector'
    ];

    v_new_content := to_jsonb(NEW) - ARRAY[
        'validation_status',
        'metabolic_status',
        'state_revision',
        'review_required',
        'last_verified_at',
        'review_due_at',
        'finalized_at',
        'permissions',
        'updated_at',
        'search_vector'
    ];

    IF OLD.finalized_at IS NOT NULL THEN

        PERFORM ras_assert(
            v_old_content = v_new_content,
            'FINALIZED_CONTENT_IMMUTABLE',
            'Substantive changes require a new asset version.'
        );

        PERFORM ras_assert(
            NEW.finalized_at = OLD.finalized_at,
            'FINALIZATION_IMMUTABLE',
            'Finalization time cannot change.'
        );

    END IF;

    v_old_metadata := jsonb_build_object(
        'review_required', OLD.review_required,
        'last_verified_at', OLD.last_verified_at,
        'review_due_at', OLD.review_due_at,
        'finalized_at', OLD.finalized_at
    ) || OLD.permissions;

    v_new_metadata := jsonb_build_object(
        'review_required', NEW.review_required,
        'last_verified_at', NEW.last_verified_at,
        'review_due_at', NEW.review_due_at,
        'finalized_at', NEW.finalized_at
    ) || NEW.permissions;

    IF NEW.validation_status
            IS DISTINCT FROM OLD.validation_status
       OR NEW.metabolic_status
            IS DISTINCT FROM OLD.metabolic_status
       OR NEW.state_revision
            IS DISTINCT FROM OLD.state_revision
       OR v_new_metadata
            IS DISTINCT FROM v_old_metadata
    THEN

        PERFORM ras_assert(
            NEW.state_revision::NUMERIC
                = OLD.state_revision::NUMERIC + 1,
            'DIRECT_STATE_MUTATION_FORBIDDEN',
            'Operational changes require a metabolism revision.'
        );

        SELECT *
        INTO v_event
        FROM sie_metabolism_event
        WHERE entry_id = OLD.id
          AND new_state_revision = NEW.state_revision;

        PERFORM ras_assert(
            FOUND,
            'METABOLISM_EVENT_REQUIRED',
            'No committed transition event matches the revision.'
        );

        PERFORM ras_assert(
            v_event.previous_state_revision
                = OLD.state_revision
            AND v_event.previous_validation_status
                = OLD.validation_status
            AND v_event.previous_metabolic_status
                = OLD.metabolic_status
            AND v_event.new_validation_status
                = NEW.validation_status
            AND v_event.new_metabolic_status
                = NEW.metabolic_status,
            'STATE_PROJECTION_MISMATCH',
            'The requested projection differs from its event.'
        );

        v_expected_metadata :=
            v_old_metadata || v_event.new_metadata;

        PERFORM ras_assert(
            v_new_metadata = v_expected_metadata
            AND NEW.updated_at = v_event.recorded_at,
            'METADATA_PROJECTION_MISMATCH',
            'Operational metadata differs from its event.'
        );

        PERFORM ras_assert(
            v_old_content = v_new_content,
            'MIXED_CONTENT_STATE_MUTATION',
            'A lifecycle event cannot also edit reasoning content.'
        );

    END IF;

    RETURN NEW;
END;
$$;


CREATE TRIGGER trg_ras_entry_update_guard
BEFORE UPDATE ON sie_entry
FOR EACH ROW
EXECUTE FUNCTION ras_guard_entry_update();

-- ============================================================
-- 17. VALIDATION EVENT GUARD
--
-- Preserve exact record identity, observation lineage,
-- certificate association and critical finding scope.
-- ============================================================

CREATE FUNCTION ras_guard_validation_event()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_entry sie_entry%ROWTYPE;
    v_previous sie_validation_event%ROWTYPE;
    v_scope JSONB;
    v_basis TEXT;
BEGIN
    SELECT *
    INTO v_entry
    FROM sie_entry
    WHERE id = NEW.entry_id
    FOR UPDATE;

    PERFORM ras_assert(
        FOUND,
        'ASSET_NOT_FOUND',
        'Validation target record does not exist.'
    );

    IF NEW.evaluated_state_revision IS NOT NULL THEN

        PERFORM ras_assert(
            NEW.evaluated_state_revision
                <= v_entry.state_revision,
            'INVALID_EVALUATION_REVISION',
            'Evaluation revision cannot refer to the future.'
        );

    END IF;

    v_basis := NEW.payload ->> 'outcome_basis';

    IF NEW.event_type IN (
        'reproduction',
        'falsification',
        'evidence_review',
        'applicability_review',
        'verification_decision'
    ) THEN

        PERFORM ras_assert(
            v_entry.finalized_at IS NOT NULL,
            'ASSET_NOT_FINALIZED',
            'Substantive verification requires finalized content.'
        );

        PERFORM ras_assert(
            v_basis IN (
                'empirical',
                'simulation',
                'unknown'
            ),
            'INVALID_OBSERVATION_BASIS',
            'Observation basis must be explicitly declared.'
        );

    END IF;

    IF v_basis = 'empirical' THEN

        PERFORM ras_assert(
            ras_is_string_array(
                NEW.provenance -> 'source_refs'
            ),
            'EMPIRICAL_PROVENANCE_REQUIRED',
            'Empirical observations require traceable source references.'
        );

        PERFORM ras_assert(
            jsonb_array_length(
                NEW.provenance -> 'source_refs'
            ) > 0,
            'EMPIRICAL_SOURCE_REQUIRED',
            'Empirical provenance cannot be empty.'
        );

    END IF;

    -- Correction events preserve the original observation.

    IF NEW.supersedes_event_id IS NOT NULL THEN

        SELECT *
        INTO v_previous
        FROM sie_validation_event
        WHERE entry_id = NEW.entry_id
          AND id = NEW.supersedes_event_id;

        PERFORM ras_assert(
            FOUND,
            'CORRECTION_TARGET_NOT_FOUND',
            'Validation correction target does not exist.'
        );

        PERFORM ras_assert(
            v_previous.event_type = NEW.event_type
            AND v_previous.context_id
                IS NOT DISTINCT FROM NEW.context_id
            AND v_previous.recorded_at <= NEW.recorded_at,
            'INVALID_VALIDATION_CORRECTION',
            'Correction must preserve observation type and context.'
        );

        PERFORM ras_assert(
            NOT EXISTS (
                SELECT 1
                FROM sie_validation_event e
                WHERE e.entry_id = NEW.entry_id
                  AND e.supersedes_event_id
                      = NEW.supersedes_event_id
            ),
            'CORRECTION_BRANCH_CONFLICT',
            'A correction target already has a successor.'
        );

    END IF;

    -- Critical findings cannot be hidden by aggregate scores.

    IF NEW.critical_falsification IS TRUE THEN

        PERFORM ras_assert(
            v_basis = 'empirical',
            'NON_EMPIRICAL_CRITICAL_FINDING',
            'Operational critical findings require empirical evidence.'
        );

        v_scope := NEW.payload -> 'affected_scope';

        PERFORM ras_validate_restriction_scope(
            NEW.entry_id,
            NEW.context_id,
            v_scope
        );

        PERFORM ras_assert(
            ras_is_string_array(
                NEW.payload -> 'evidence_refs'
            ),
            'CRITICAL_EVIDENCE_REQUIRED',
            'Critical findings require evidence references.'
        );

        PERFORM ras_assert(
            jsonb_array_length(
                NEW.payload -> 'evidence_refs'
            ) > 0
            AND NEW.payload ->> 'criticality_reason'
                ~ '[^[:space:]]',
            'CRITICAL_FINDING_INCOMPLETE',
            'A critical finding requires evidence and justification.'
        );

    END IF;

    -- Passing falsification evaluations require resolved
    -- noncritical results.

    IF NEW.event_type = 'falsification'
       AND NEW.result = 'pass'
    THEN

        PERFORM ras_assert(
            NEW.critical_falsification IS FALSE,
            'FALSIFICATION_STATUS_UNRESOLVED',
            'Passing falsification assessment requires a resolved finding.'
        );

    END IF;

    -- Embedded certificate identity and chronology.

    IF NEW.certificate IS NOT NULL THEN

        PERFORM ras_assert(
            (NEW.certificate ->> 'asset_id')::UUID
                = v_entry.asset_id
            AND (
                NEW.certificate ->> 'asset_version'
            )::INTEGER = v_entry.version,
            'CERTIFICATE_ASSET_MISMATCH',
            'Certificate must identify the exact reasoning version.'
        );

        PERFORM ras_assert(
            NEW.certificate ->> 'evaluation_basis'
                = v_basis
            AND NEW.certificate ->> 'evaluation_mode'
                = NEW.payload ->> 'evaluation_mode',
            'CERTIFICATE_EVALUATION_MISMATCH',
            'Certificate evaluation mode and basis must match its event.'
        );

        PERFORM ras_assert(
            (
                NEW.certificate ->> 'evaluated_at'
            )::TIMESTAMPTZ
            <= (
                NEW.certificate ->> 'issued_at'
            )::TIMESTAMPTZ
            AND (
                NEW.certificate ->> 'issued_at'
            )::TIMESTAMPTZ = NEW.occurred_at
            AND NEW.occurred_at <= NEW.recorded_at,
            'CERTIFICATE_TIMESTAMP_INVALID',
            'Certificate evaluation and issuance times are inconsistent.'
        );

        PERFORM ras_assert(
            (
                NEW.certificate
                    ->> 'evaluated_state_revision'
            )::BIGINT <= v_entry.state_revision,
            'CERTIFICATE_FUTURE_REVISION',
            'Certificate cannot refer to a future state revision.'
        );

        PERFORM ras_assert(
            NOT (
                COALESCE(
                    NEW.certificate
                        -> 'provenance'
                        -> 'supersedes_certificate_refs',
                    '[]'::JSONB
                ) ? NEW.certificate_id::TEXT
            ),
            'CERTIFICATE_SELF_SUPERSESSION',
            'A certificate cannot supersede itself.'
        );

        -- Superseded certificates must already exist and
        -- belong to the same record and context.

        PERFORM ras_assert(
            NOT EXISTS (
                SELECT 1
                FROM jsonb_array_elements_text(
                    COALESCE(
                        NEW.certificate
                            -> 'provenance'
                            -> 'supersedes_certificate_refs',
                        '[]'::JSONB
                    )
                ) AS x(ref)
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM sie_validation_event e
                    WHERE e.entry_id = NEW.entry_id
                      AND e.certificate_id = x.ref
                      AND e.context_id = NEW.context_id
                      AND e.recorded_at <= NEW.recorded_at
                      AND e.certificate
                            -> 'applicability'
                            -> 'component_refs'
                          =
                          NEW.certificate
                            -> 'applicability'
                            -> 'component_refs'
                      AND e.certificate
                            -> 'applicability'
                            ->> 'scope'
                          =
                          NEW.certificate
                            -> 'applicability'
                            ->> 'scope'
                )
            ),
            'CERTIFICATE_SUPERSESSION_INVALID',
            'Supersession requires an existing compatible certificate.'
        );

        -- Every referenced validation observation must exist
        -- before the certificate evaluation cutoff.

        PERFORM ras_assert(
            NOT EXISTS (
                SELECT 1
                FROM jsonb_array_elements_text(
                    NEW.certificate
                        -> 'provenance'
                        -> 'validation_event_refs'
                ) AS x(ref)
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM sie_validation_event e
                    WHERE e.entry_id = NEW.entry_id
                      AND e.id = x.ref::UUID
                      AND e.recorded_at <= (
                          NEW.certificate
                              ->> 'evaluated_at'
                      )::TIMESTAMPTZ
                )
            ),
            'CERTIFICATE_OBSERVATION_REFERENCE_INVALID',
            'Referenced validation observations must precede evaluation.'
        );

        -- Usage observations follow the same cutoff rule.

        PERFORM ras_assert(
            NOT EXISTS (
                SELECT 1
                FROM jsonb_array_elements_text(
                    NEW.certificate
                        -> 'provenance'
                        -> 'usage_event_refs'
                ) AS x(ref)
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM sie_usage u
                    WHERE u.entry_id = NEW.entry_id
                      AND u.id = x.ref::UUID
                      AND u.recorded_at <= (
                          NEW.certificate
                              ->> 'evaluated_at'
                      )::TIMESTAMPTZ
                )
            ),
            'CERTIFICATE_USAGE_REFERENCE_INVALID',
            'Referenced usage observations must precede evaluation.'
        );

    END IF;

    RETURN NEW;
END;
$$;


CREATE TRIGGER trg_ras_validation_event_guard
BEFORE INSERT ON sie_validation_event
FOR EACH ROW
EXECUTE FUNCTION ras_guard_validation_event();


-- ============================================================
-- 18. ATOMIC CRITICAL FALSIFICATION PROTECTION
--
-- A confirmed critical observation cannot commit without
-- an associated blocking metabolism event.
--
-- A deferred constraint allows both records to be inserted
-- within the same transaction before commit.
-- ============================================================

CREATE FUNCTION ras_require_critical_protection()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF NEW.critical_falsification IS DISTINCT FROM TRUE THEN
        RETURN NEW;
    END IF;

    PERFORM ras_assert(
        EXISTS (
            SELECT 1
            FROM sie_metabolism_event m
            WHERE m.entry_id = NEW.entry_id
              AND m.validation_event_ref = NEW.id
              AND m.event_type = 'invalidation'
              AND m.payload ->> 'restriction_action'
                  = 'block'
              AND m.payload -> 'critical_falsification'
                  = 'true'::JSONB
              AND m.payload ->> 'priority_class'
                  = 'P0'
              AND m.payload -> 'scope'
                  = NEW.payload -> 'affected_scope'
        ),
        'CRITICAL_RESTRICTION_REQUIRED',
        'Critical falsification cannot commit without atomic protection.'
    );

    RETURN NEW;
END;
$$;


CREATE CONSTRAINT TRIGGER trg_ras_critical_protection
AFTER INSERT ON sie_validation_event
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW
EXECUTE FUNCTION ras_require_critical_protection();


-- ============================================================
-- 19. DEPENDENCY ELIGIBILITY PREFILTER
--
-- This is a conservative local database prefilter.
-- It does not replace recursive VGS evaluation.
--
-- derived_from is a lineage relation, not automatically a
-- mandatory runtime dependency.
-- ============================================================

CREATE FUNCTION ras_dependencies_ready(
    p_entry_id UUID,
    p_context_id TEXT,
    p_at TIMESTAMPTZ
)
RETURNS BOOLEAN
LANGUAGE plpgsql
STABLE
AS $$
DECLARE
    v_ready BOOLEAN;
BEGIN
    WITH RECURSIVE dependency_tree AS (

        SELECT
            l.target_entry_id AS record_id,
            1 AS depth,
            ARRAY[
                p_entry_id,
                l.target_entry_id
            ]::UUID[] AS path
        FROM sie_entry_link l
        WHERE l.source_entry_id = p_entry_id
          AND l.relation = 'depends_on'

        UNION ALL

        SELECT
            l.target_entry_id,
            d.depth + 1,
            d.path || l.target_entry_id
        FROM dependency_tree d
        JOIN sie_entry_link l
          ON l.source_entry_id = d.record_id
        WHERE l.relation = 'depends_on'
          AND d.depth < 32
          AND NOT l.target_entry_id = ANY(d.path)

    ),
    dependency_records AS (

        SELECT DISTINCT record_id
        FROM dependency_tree

    )
    SELECT
        (
            SELECT COUNT(*)
            FROM dependency_records
        ) <= 1000

        AND NOT EXISTS (
            SELECT 1
            FROM dependency_tree d
            JOIN sie_entry_link l
              ON l.source_entry_id = d.record_id
             AND l.relation = 'depends_on'
            WHERE d.depth >= 32
               OR l.target_entry_id = ANY(d.path)
        )

        AND NOT EXISTS (
            SELECT 1
            FROM dependency_records d
            LEFT JOIN sie_entry e
              ON e.id = d.record_id
            WHERE e.id IS NULL
               OR e.validation_status <> 'verified'
               OR e.metabolic_status <> 'active'
               OR e.review_required
               OR e.review_due_at IS NULL
               OR e.review_due_at <= p_at
               OR e.permissions -> 'normal_reuse'
                    IS DISTINCT FROM 'true'::JSONB
               OR ras_has_blocking_restriction(
                    d.record_id,
                    p_context_id,
                    '[]'::JSONB
               )
        )

    INTO v_ready;

    RETURN v_ready IS TRUE;
END;
$$;


-- ============================================================
-- 20. REUSE EVENT GUARD
--
-- A reuse event records an observation.
-- Recording an event does not itself authorize external
-- execution.
-- ============================================================

CREATE FUNCTION ras_guard_usage_event()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_entry sie_entry%ROWTYPE;
    v_previous sie_usage%ROWTYPE;
    v_certificate JSONB;
    v_certificate_components JSONB;
BEGIN
    SELECT *
    INTO v_entry
    FROM sie_entry
    WHERE id = NEW.entry_id
    FOR UPDATE;

    PERFORM ras_assert(
        FOUND,
        'ASSET_NOT_FOUND',
        'Reuse target record does not exist.'
    );

    PERFORM ras_validate_component_refs(
        NEW.entry_id,
        NEW.component_refs
    );

    IF NEW.outcome_basis = 'empirical' THEN

        PERFORM ras_assert(
            ras_is_string_array(
                NEW.provenance -> 'source_refs'
            ),
            'EMPIRICAL_PROVENANCE_REQUIRED',
            'Empirical usage requires source references.'
        );

        PERFORM ras_assert(
            jsonb_array_length(
                NEW.provenance -> 'source_refs'
            ) > 0,
            'EMPIRICAL_SOURCE_REQUIRED',
            'Empirical usage references cannot be empty.'
        );

    END IF;

    -- Corrections describe the historical execution rather
    -- than a newly authorized execution.

    IF NEW.supersedes_event_id IS NOT NULL THEN

        SELECT *
        INTO v_previous
        FROM sie_usage
        WHERE entry_id = NEW.entry_id
          AND id = NEW.supersedes_event_id;

        PERFORM ras_assert(
            FOUND,
            'CORRECTION_TARGET_NOT_FOUND',
            'Usage correction target does not exist.'
        );

        PERFORM ras_assert(
            NEW.context_id = v_previous.context_id
            AND NEW.actor = v_previous.actor
            AND NEW.reuse_mode = v_previous.reuse_mode
            AND NEW.reuse_type = v_previous.reuse_type
            AND NEW.component_refs = v_previous.component_refs
            AND NEW.certificate_ref IS NOT DISTINCT FROM
                v_previous.certificate_ref
            AND NEW.policy_id IS NOT DISTINCT FROM
                v_previous.policy_id
            AND NEW.policy_version IS NOT DISTINCT FROM
                v_previous.policy_version
            AND NEW.decision_state_revision
                IS NOT DISTINCT FROM
                v_previous.decision_state_revision
            AND NEW.decided_at = v_previous.decided_at
            AND NEW.occurred_at = v_previous.occurred_at
            AND NEW.outcome_basis = v_previous.outcome_basis
            AND NEW.request_id IS NOT DISTINCT FROM
                v_previous.request_id
            AND NEW.recorded_at >= v_previous.recorded_at,
            'INVALID_USAGE_CORRECTION',
            'Correction cannot rewrite historical authorization identity.'
        );

        PERFORM ras_assert(
            NOT EXISTS (
                SELECT 1
                FROM sie_usage u
                WHERE u.entry_id = NEW.entry_id
                  AND u.supersedes_event_id
                      = NEW.supersedes_event_id
            ),
            'CORRECTION_BRANCH_CONFLICT',
            'The usage observation already has a successor.'
        );

        RETURN NEW;

    END IF;

    -- Rejected and deferred requests do not represent execution.

    IF NEW.reuse_type = 'rejected' THEN

        PERFORM ras_assert(
            NEW.outcome = 'unknown',
            'INVALID_REJECTED_OUTCOME',
            'Rejected reuse cannot have an executed outcome.'
        );

        RETURN NEW;

    END IF;

    -- Simulation observations can be stored for research.
    -- They are not treated as operational authorization.

    IF NEW.outcome_basis = 'simulation' THEN
        RETURN NEW;
    END IF;

    PERFORM ras_assert(
        NEW.outcome_basis = 'empirical',
        'REUSE_BASIS_UNRESOLVED',
        'Operational execution requires a resolved empirical basis.'
    );

    -- Conservative MVP requirement:
    -- operational event ingestion must match the current revision.
    -- Delayed historical ingestion requires a future replay API.

    PERFORM ras_assert(
        NEW.decision_state_revision = v_entry.state_revision,
        'STATE_CONFLICT',
        'Usage decision revision differs from current asset revision.'
    );

    PERFORM ras_assert(
        v_entry.finalized_at IS NOT NULL
        AND v_entry.validation_status = 'verified'
        AND v_entry.review_required = FALSE
        AND v_entry.review_due_at IS NOT NULL
        AND NEW.decided_at < v_entry.review_due_at
        AND NEW.occurred_at < v_entry.review_due_at
        AND NEW.recorded_at < v_entry.review_due_at,
        'REVIEW_REQUIRED',
        'Operational reuse requires current verified content.'
    );

    -- Reuse mode authorization.

    IF NEW.reuse_mode = 'normal' THEN

        PERFORM ras_assert(
            v_entry.metabolic_status = 'active'
            AND v_entry.permissions -> 'normal_reuse'
                = 'true'::JSONB,
            'NORMAL_REUSE_NOT_ALLOWED',
            'Normal reuse requires active state and permission.'
        );

    ELSE

        PERFORM ras_assert(
            v_entry.metabolic_status IN (
                'dormant',
                'active'
            )
            AND v_entry.permissions -> 'evaluation_reuse'
                = 'true'::JSONB,
            'EVALUATION_REUSE_NOT_ALLOWED',
            'Controlled evaluation requires explicit permission.'
        );

    END IF;

    IF NEW.reuse_type = 'partial' THEN

        PERFORM ras_assert(
            v_entry.permissions -> 'partial_reuse'
                = 'true'::JSONB,
            'PARTIAL_REUSE_NOT_ALLOWED',
            'Partial reuse requires explicit component permission.'
        );

    END IF;

    PERFORM ras_assert(
        NOT ras_has_blocking_restriction(
            NEW.entry_id,
            NEW.context_id,
            NEW.component_refs
        ),
        'ACTIVE_RESTRICTION',
        'An applicable restriction prevents reuse.'
    );

    v_certificate := ras_check_certificate(
        NEW.entry_id,
        NEW.certificate_ref,
        NEW.context_id,
        NEW.policy_id,
        NEW.policy_version,
        NEW.reuse_mode::TEXT,
        NEW.decided_at,
        NEW.decision_state_revision
    );

    -- Recheck local certificate conditions at ingestion.

    PERFORM ras_check_certificate(
        NEW.entry_id,
        NEW.certificate_ref,
        NEW.context_id,
        NEW.policy_id,
        NEW.policy_version,
        NEW.reuse_mode::TEXT,
        NEW.recorded_at,
        NEW.decision_state_revision
    );

    v_certificate_components :=
        v_certificate
            -> 'applicability'
            -> 'component_refs';

    PERFORM ras_validate_component_refs(
        NEW.entry_id,
        v_certificate_components
    );

    IF NEW.reuse_type = 'full' THEN

        PERFORM ras_assert(
            v_certificate_components = '[]'::JSONB,
            'CERTIFICATE_SCOPE_MISMATCH',
            'A component certificate cannot authorize full reuse.'
        );

    ELSIF v_certificate_components <> '[]'::JSONB THEN

        PERFORM ras_assert(
            v_certificate_components @> NEW.component_refs,
            'CERTIFICATE_SCOPE_MISMATCH',
            'Selected components exceed certificate scope.'
        );

    END IF;

    PERFORM ras_assert(
        ras_dependencies_ready(
            NEW.entry_id,
            NEW.context_id,
            NEW.recorded_at
        ),
        'DEPENDENCY_INVALID_OR_UNRESOLVED',
        'Required dependencies fail the local readiness prefilter.'
    );

    RETURN NEW;
END;
$$;


CREATE TRIGGER trg_ras_usage_event_guard
BEFORE INSERT ON sie_usage
FOR EACH ROW
EXECUTE FUNCTION ras_guard_usage_event();


-- ============================================================
-- 21. DEFERRED PROJECTION CONSISTENCY
--
-- Verify that the latest event and current asset projection
-- remain synchronized at transaction completion.
-- ============================================================

CREATE FUNCTION ras_check_projection_consistency()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_entry sie_entry%ROWTYPE;
    v_latest sie_metabolism_event%ROWTYPE;
BEGIN
    SELECT *
    INTO v_entry
    FROM sie_entry
    WHERE id = NEW.entry_id;

    SELECT *
    INTO v_latest
    FROM sie_metabolism_event
    WHERE entry_id = NEW.entry_id
    ORDER BY new_state_revision DESC
    LIMIT 1;

    PERFORM ras_assert(
        FOUND
        AND v_entry.state_revision
            = v_latest.new_state_revision
        AND v_entry.validation_status
            = v_latest.new_validation_status
        AND v_entry.metabolic_status
            = v_latest.new_metabolic_status,
        'PROJECTION_HISTORY_MISMATCH',
        'Current state must match the latest metabolism event.'
    );

    IF v_entry.metabolic_status = 'active' THEN

        PERFORM ras_assert(
            NOT EXISTS (
                SELECT 1
                FROM ras_open_restrictions(NEW.entry_id) r
                WHERE r.scope ->> 'scope_type'
                    IN ('asset-wide', 'unresolved')
            ),
            'ACTIVE_GLOBAL_RESTRICTION',
            'Active state conflicts with an open global restriction.'
        );

    END IF;

    RETURN NEW;
END;
$$;


CREATE CONSTRAINT TRIGGER trg_ras_projection_consistency
AFTER INSERT ON sie_metabolism_event
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW
EXECUTE FUNCTION ras_check_projection_consistency();


-- ============================================================
-- 22. EFFECTIVE OBSERVATION HELPERS
--
-- Superseded observations remain stored but are excluded
-- from the current corrected observation population.
--
-- Historical certificate evaluation must use its declared
-- cutoff rather than these current-only helpers.
-- ============================================================

CREATE FUNCTION ras_validation_observation_is_current(
    p_event_id UUID
)
RETURNS BOOLEAN
LANGUAGE SQL
STABLE
AS $$
    SELECT EXISTS (
        SELECT 1
        FROM sie_validation_event e
        WHERE e.id = p_event_id
    )
    AND NOT EXISTS (
        SELECT 1
        FROM sie_validation_event e
        WHERE e.supersedes_event_id = p_event_id
    );
$$;


CREATE FUNCTION ras_usage_observation_is_current(
    p_event_id UUID
)
RETURNS BOOLEAN
LANGUAGE SQL
STABLE
AS $$
    SELECT EXISTS (
        SELECT 1
        FROM sie_usage u
        WHERE u.id = p_event_id
    )
    AND NOT EXISTS (
        SELECT 1
        FROM sie_usage u
        WHERE u.supersedes_event_id = p_event_id
    );
$$;


-- ============================================================
-- 23. OPERATIONAL DISCOVERY PREFILTER
--
-- Active state alone is insufficient for actual reuse.
-- This function provides a conservative search prefilter.
-- ============================================================

CREATE FUNCTION ras_operational_candidate(
    p_entry_id UUID,
    p_context_id TEXT,
    p_at TIMESTAMPTZ
)
RETURNS BOOLEAN
LANGUAGE SQL
STABLE
AS $$
    SELECT EXISTS (
        SELECT 1
        FROM sie_entry e
        WHERE e.id = p_entry_id
          AND p_context_id IS NOT NULL
          AND e.validation_status = 'verified'
          AND e.metabolic_status = 'active'
          AND e.review_required = FALSE
          AND e.permissions -> 'normal_reuse'
              = 'true'::JSONB
          AND e.review_due_at IS NOT NULL
          AND p_at < e.review_due_at
          AND NOT ras_has_blocking_restriction(
              e.id,
              p_context_id,
              '[]'::JSONB
          )
    )
    AND ras_dependencies_ready(
        p_entry_id,
        p_context_id,
        p_at
    );
$$;


-- ============================================================
-- 24. DOCUMENTATION
-- ============================================================

COMMENT ON FUNCTION ras_assert(
    BOOLEAN,
    TEXT,
    TEXT
) IS
    'Raises a constraint violation when a required condition is false or unknown.';


COMMENT ON FUNCTION ras_guard_entry_update()
IS
    'Protects exact record identity, finalized content and event-derived operational state.';


COMMENT ON FUNCTION ras_guard_entry_link()
IS
    'Serializes graph writes and prevents combined dependency/derivation cycles.';


COMMENT ON FUNCTION ras_open_restrictions(UUID)
IS
    'Derives currently open restrictions from append-only metabolism history.';


COMMENT ON FUNCTION ras_require_critical_protection()
IS
    'Deferred transaction constraint requiring atomic protection for critical falsification.';


COMMENT ON FUNCTION ras_dependencies_ready(
    UUID,
    TEXT,
    TIMESTAMPTZ
) IS
    'Conservative dependency readiness prefilter; does not replace VGS.';


COMMENT ON FUNCTION ras_operational_candidate(
    UUID,
    TEXT,
    TIMESTAMPTZ
) IS
    'Operational search prefilter only; does not authorize execution.';


-- ============================================================
-- 25. IMPLEMENTATION BOUNDARY
--
-- Remaining responsibilities:
--
-- Application / VGS:
--   - Full JSON Schema validation
--   - Policy and profile resolution
--   - Exact formula recalculation
--   - Evidence sufficiency and authenticity
--   - Observation population reconstruction
--   - Certificate freshness after new observations
--   - Component dependency closure
--   - Context-specific dependency certificates
--   - Runtime authorization
--   - Resource budgets and termination conditions
--   - Simulation isolation
--
-- Deployment:
--   - Database role separation
--   - Trusted writer configuration
--   - Controlled administrative access
--   - Statement and lock timeouts
--   - Transaction retry handling
--   - Backup and recovery
--
-- This script must not be treated as a complete production
-- security or scientific verification boundary.
-- ============================================================

COMMIT;

-- ============================================================
-- END OF CONSTRAINTS
-- ============================================================
