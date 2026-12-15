
-- ============================================================
-- Reasoning Asset Store (RAS)
-- PostgreSQL Schema v0.1.0
--
-- Organization: Kazene Research Institute
-- Protocol: Reasoning Asset Store / VGS
-- Status: Experimental
--
-- Target: PostgreSQL 15+
--
-- Installation order:
--   1. schema.sql
--   2. constraints.sql
--   3. indexes.sql
--   4. views.sql
--   5. seed.sql (optional)
--
-- This file is intended for a fresh database installation.
-- It is not an upgrade or migration script.
-- ============================================================

BEGIN;

-- ============================================================
-- 1. ENUM TYPES
-- ============================================================

CREATE TYPE entry_type AS ENUM (
    'fact',
    'method',
    'reasoning',
    'failure',
    'wisdom'
);

CREATE TYPE validation_status AS ENUM (
    'draft',
    'candidate',
    'review',
    'verified',
    'rejected'
);

CREATE TYPE metabolic_status AS ENUM (
    'dormant',
    'active',
    'stale',
    'deprecated',
    'archived',
    'obsolete'
);

CREATE TYPE relation_type AS ENUM (
    'supports',
    'contradicts',
    'extends',
    'depends_on',
    'derived_from'
);

CREATE TYPE source_type AS ENUM (
    'human',
    'ai',
    'hybrid'
);

CREATE TYPE evidence_level AS ENUM (
    'E0',
    'E1',
    'E2',
    'E3',
    'E4',
    'E5'
);

CREATE TYPE evidence_relation AS ENUM (
    'supports',
    'contradicts',
    'contextualizes'
);

CREATE TYPE reuse_mode AS ENUM (
    'normal',
    'evaluation'
);

CREATE TYPE reuse_type AS ENUM (
    'full',
    'partial',
    'rejected'
);

CREATE TYPE reuse_outcome AS ENUM (
    'success',
    'failure',
    'unknown'
);

CREATE TYPE measurement_type AS ENUM (
    'measured',
    'estimated',
    'simulation'
);

CREATE TYPE validation_event_type AS ENUM (
    'structural_validation',
    'reproduction',
    'falsification',
    'evidence_review',
    'applicability_review',
    'verification_decision'
);

CREATE TYPE validation_result AS ENUM (
    'pass',
    'fail',
    'unknown',
    'error'
);

CREATE TYPE metabolism_event_type AS ENUM (
    'activation',
    'dormancy',
    'review_request',
    'drift_detected',
    'deprecation',
    'archival',
    'invalidation',
    'reactivation',
    'validation_transition',
    'permission_change',
    'review_update'
);

-- ============================================================
-- 2. COMMON VALUE DOMAINS
-- ============================================================

CREATE DOMAIN ras_score AS NUMERIC
CHECK (
    VALUE >= 0
    AND VALUE <= 1
);

CREATE DOMAIN ras_cost AS NUMERIC
CHECK (
    VALUE >= 0
    AND VALUE < 'Infinity'::NUMERIC
);

CREATE DOMAIN ras_nonempty_text AS TEXT
CHECK (
    VALUE ~ '[^[:space:]]'
);

-- ============================================================
-- 3. TABLE: sie_entry
--
-- Central reasoning asset record.
--
-- id:
--   Exact immutable record identity.
--
-- asset_id:
--   Logical asset identity shared across versions.
--
-- version:
--   Positive version number within a logical asset.
-- ============================================================

CREATE TABLE sie_entry (

    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    asset_id UUID NOT NULL
        DEFAULT gen_random_uuid(),

    version INTEGER NOT NULL
        DEFAULT 1,

    type entry_type NOT NULL,

    title ras_nonempty_text NOT NULL,

    summary TEXT,

    problem_statement TEXT,

    conclusion TEXT,

    -- Structural DNA
    -- JSON arrays are the canonical storage representation.

    structural_input JSONB,

    structural_process JSONB,

    structural_output JSONB,

    failure_conditions JSONB,

    invalidation_conditions JSONB,

    applicability JSONB,

    -- Confidence is not VQS or CVS.

    confidence ras_score,

    -- Origin and provenance

    creator ras_nonempty_text NOT NULL,

    source_type source_type NOT NULL,

    origin_created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    -- Additional source metadata from the JSON representation.

    provenance_metadata JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    -- Operational permissions.
    -- Deny reuse by default.

    permissions JSONB NOT NULL DEFAULT
        '{
            "normal_reuse": false,
            "evaluation_reuse": false,
            "partial_reuse": false,
            "attribution_required": true
        }'::JSONB,

    -- Independent lifecycle axes

    validation_status validation_status NOT NULL
        DEFAULT 'draft',

    metabolic_status metabolic_status NOT NULL
        DEFAULT 'dormant',

    -- Review and finalization

    review_required BOOLEAN NOT NULL
        DEFAULT FALSE,

    last_verified_at TIMESTAMPTZ,

    review_due_at TIMESTAMPTZ,

    finalized_at TIMESTAMPTZ,

    -- Operational revision

    state_revision BIGINT NOT NULL
        DEFAULT 0,

    -- Optional extension metadata

    metadata JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    -- Search projection.
    -- Japanese-language search requires additional strategies.

    search_vector TSVECTOR GENERATED ALWAYS AS (
        to_tsvector(
            'simple'::regconfig,
            COALESCE(title::TEXT, '') || ' ' ||
            COALESCE(summary, '') || ' ' ||
            COALESCE(problem_statement, '') || ' ' ||
            COALESCE(conclusion, '')
        )
    ) STORED,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    -- Logical asset version uniqueness

    CONSTRAINT uq_sie_entry_asset_version
        UNIQUE (asset_id, version),

    CONSTRAINT ck_sie_entry_version
        CHECK (version >= 1),

    CONSTRAINT ck_sie_entry_state_revision
        CHECK (state_revision >= 0),

    -- Structural JSON types

    CONSTRAINT ck_sie_entry_structural_input
        CHECK (
            structural_input IS NULL
            OR jsonb_typeof(structural_input) = 'array'
        ),

    CONSTRAINT ck_sie_entry_structural_process
        CHECK (
            structural_process IS NULL
            OR jsonb_typeof(structural_process) = 'array'
        ),

    CONSTRAINT ck_sie_entry_structural_output
        CHECK (
            structural_output IS NULL
            OR jsonb_typeof(structural_output) = 'array'
        ),

    CONSTRAINT ck_sie_entry_failure_conditions
        CHECK (
            failure_conditions IS NULL
            OR jsonb_typeof(failure_conditions) = 'array'
        ),

    CONSTRAINT ck_sie_entry_invalidation_conditions
        CHECK (
            invalidation_conditions IS NULL
            OR jsonb_typeof(invalidation_conditions) = 'array'
        ),

    CONSTRAINT ck_sie_entry_applicability
        CHECK (
            applicability IS NULL
            OR jsonb_typeof(applicability) = 'object'
        ),

    CONSTRAINT ck_sie_entry_metadata
        CHECK (
            jsonb_typeof(metadata) = 'object'
            AND jsonb_typeof(provenance_metadata) = 'object'
        ),

    -- Permission representation

    CONSTRAINT ck_sie_entry_permissions
        CHECK ((
            jsonb_typeof(permissions) = 'object'
            AND permissions ?& ARRAY[
                'normal_reuse',
                'evaluation_reuse',
                'partial_reuse',
                'attribution_required'
            ]
            AND jsonb_typeof(
                permissions -> 'normal_reuse'
            ) = 'boolean'
            AND jsonb_typeof(
                permissions -> 'evaluation_reuse'
            ) = 'boolean'
            AND jsonb_typeof(
                permissions -> 'partial_reuse'
            ) = 'boolean'
            AND jsonb_typeof(
                permissions -> 'attribution_required'
            ) = 'boolean'
        ) IS TRUE),

    -- Draft and finalized records

    CONSTRAINT ck_sie_entry_finalization
        CHECK (
            (
                validation_status = 'draft'
                AND finalized_at IS NULL
            )
            OR
            (
                validation_status <> 'draft'
                AND finalized_at IS NOT NULL
            )
        ),

    CONSTRAINT ck_sie_entry_finalized_content
        CHECK (
            validation_status = 'draft'
            OR (
                problem_statement IS NOT NULL
                AND problem_statement ~ '[^[:space:]]'
                AND conclusion IS NOT NULL
                AND conclusion ~ '[^[:space:]]'
                AND structural_input IS NOT NULL
                AND structural_process IS NOT NULL
                AND structural_output IS NOT NULL
                AND failure_conditions IS NOT NULL
                AND invalidation_conditions IS NOT NULL
                AND applicability IS NOT NULL
            )
        ),

    -- Validation / metabolism compatibility

    CONSTRAINT ck_sie_entry_state_compatibility
        CHECK (
            CASE validation_status

                WHEN 'draft' THEN
                    metabolic_status IN (
                        'dormant',
                        'archived'
                    )

                WHEN 'candidate' THEN
                    metabolic_status IN (
                        'dormant',
                        'stale',
                        'deprecated',
                        'archived'
                    )

                WHEN 'review' THEN
                    metabolic_status IN (
                        'dormant',
                        'stale',
                        'deprecated',
                        'archived',
                        'obsolete'
                    )

                WHEN 'verified' THEN
                    TRUE

                WHEN 'rejected' THEN
                    metabolic_status IN (
                        'dormant',
                        'stale',
                        'deprecated',
                        'archived',
                        'obsolete'
                    )

                ELSE FALSE

            END
        ),

    -- Active-state local conditions.
    -- Current certificate and restriction checks are external.

    CONSTRAINT ck_sie_entry_active_state
        CHECK (
            metabolic_status <> 'active'
            OR (
                validation_status = 'verified'
                AND review_required = FALSE
                AND last_verified_at IS NOT NULL
                AND review_due_at IS NOT NULL
                AND permissions -> 'normal_reuse'
                    = 'true'::JSONB
            )
        ),

    CONSTRAINT ck_sie_entry_verified_state
        CHECK (
            validation_status <> 'verified'
            OR last_verified_at IS NOT NULL
        ),

    CONSTRAINT ck_sie_entry_draft_verification
        CHECK (
            validation_status <> 'draft'
            OR last_verified_at IS NULL
        ),

    CONSTRAINT ck_sie_entry_initial_state
        CHECK (
            state_revision <> 0
            OR (
                validation_status = 'draft'
                AND metabolic_status = 'dormant'
                AND review_required = FALSE
                AND finalized_at IS NULL
                AND last_verified_at IS NULL
                AND review_due_at IS NULL
            )
        ),

    -- Timestamp consistency

    CONSTRAINT ck_sie_entry_timestamp_order
        CHECK (
            updated_at >= created_at
        ),

    CONSTRAINT ck_sie_entry_finalization_time
        CHECK (
            finalized_at IS NULL
            OR (
                finalized_at >= created_at
                AND finalized_at <= updated_at
            )
        ),

    CONSTRAINT ck_sie_entry_verification_time
        CHECK (
            last_verified_at IS NULL
            OR (
                finalized_at IS NOT NULL
                AND last_verified_at >= finalized_at
                AND last_verified_at <= updated_at
            )
        ),

    CONSTRAINT ck_sie_entry_review_deadline
        CHECK (
            review_due_at IS NULL
            OR (
                last_verified_at IS NOT NULL
                AND review_due_at >= last_verified_at
            )
        )

);

-- ============================================================
-- 4. TABLE: sie_source
--
-- Source identities are local to an exact reasoning record.
-- ============================================================

CREATE TABLE sie_source (

    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    entry_id UUID NOT NULL,

    source_id ras_nonempty_text NOT NULL,

    title ras_nonempty_text NOT NULL,

    source_type source_type NOT NULL,

    uri TEXT,

    metadata JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_sie_source_entry
        FOREIGN KEY (entry_id)
        REFERENCES sie_entry (id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_sie_source_local_identity
        UNIQUE (entry_id, source_id),

    CONSTRAINT ck_sie_source_metadata
        CHECK (
            jsonb_typeof(metadata) = 'object'
        ),

    CONSTRAINT ck_sie_source_uri
        CHECK (
            uri IS NULL
            OR uri ~ '[^[:space:]]'
        )

);

-- ============================================================
-- 5. TABLE: sie_assumption
--
-- Explicit assumptions associated with a reasoning asset.
-- ============================================================

CREATE TABLE sie_assumption (

    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    entry_id UUID NOT NULL,

    assumption_id ras_nonempty_text NOT NULL,

    statement ras_nonempty_text NOT NULL,

    mandatory BOOLEAN NOT NULL
        DEFAULT TRUE,

    metadata JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_sie_assumption_entry
        FOREIGN KEY (entry_id)
        REFERENCES sie_entry (id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_sie_assumption_local_identity
        UNIQUE (entry_id, assumption_id),

    CONSTRAINT ck_sie_assumption_metadata
        CHECK (
            jsonb_typeof(metadata) = 'object'
        )

);

-- ============================================================
-- 6. TABLE: sie_evidence
--
-- Evidence classification is independent of evidence quality.
--
-- source_ref:
--   Optional primary local source reference.
--
-- Additional source references may be preserved in
-- metadata.source_refs and validated by the application.
-- ============================================================

CREATE TABLE sie_evidence (

    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    entry_id UUID NOT NULL,

    evidence_id ras_nonempty_text NOT NULL,

    level evidence_level NOT NULL,

    relation evidence_relation NOT NULL,

    description ras_nonempty_text NOT NULL,

    source_ref ras_nonempty_text,

    locator TEXT,

    metadata JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_sie_evidence_entry
        FOREIGN KEY (entry_id)
        REFERENCES sie_entry (id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_sie_evidence_local_identity
        UNIQUE (entry_id, evidence_id),

    -- Prevent references to a source belonging to another asset.

    CONSTRAINT fk_sie_evidence_source
        FOREIGN KEY (entry_id, source_ref)
        REFERENCES sie_source (entry_id, source_id)
        ON DELETE RESTRICT,

    CONSTRAINT ck_sie_evidence_metadata
        CHECK (
            jsonb_typeof(metadata) = 'object'
        )

);

-- ============================================================
-- 7. TABLE: sie_reasoning_step
--
-- Explicitly documented reasoning structure.
-- Does not represent hidden model-internal reasoning.
--
-- Component identity:
--   (entry_id, step_no)
-- ============================================================

CREATE TABLE sie_reasoning_step (

    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    entry_id UUID NOT NULL,

    step_no INTEGER NOT NULL,

    statement ras_nonempty_text NOT NULL,

    basis TEXT,

    assumption_refs JSONB NOT NULL
        DEFAULT '[]'::JSONB,

    evidence_refs JSONB NOT NULL
        DEFAULT '[]'::JSONB,

    metadata JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_sie_reasoning_step_entry
        FOREIGN KEY (entry_id)
        REFERENCES sie_entry (id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_sie_reasoning_step_number
        UNIQUE (entry_id, step_no),

    CONSTRAINT ck_sie_reasoning_step_number
        CHECK (step_no >= 1),

    CONSTRAINT ck_sie_reasoning_step_assumptions
        CHECK (
            jsonb_typeof(assumption_refs) = 'array'
        ),

    CONSTRAINT ck_sie_reasoning_step_evidence
        CHECK (
            jsonb_typeof(evidence_refs) = 'array'
        ),

    CONSTRAINT ck_sie_reasoning_step_metadata
        CHECK (
            jsonb_typeof(metadata) = 'object'
        )

);

-- ============================================================
-- 8. TABLE: sie_entry_link
--
-- Exact-version relationships between reasoning records.
--
-- Acyclic graph enforcement for depends_on and derived_from
-- is implemented in constraints.sql.
-- ============================================================

CREATE TABLE sie_entry_link (

    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    source_entry_id UUID NOT NULL,

    target_entry_id UUID NOT NULL,

    relation relation_type NOT NULL,

    description TEXT,

    metadata JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_sie_entry_link_source
        FOREIGN KEY (source_entry_id)
        REFERENCES sie_entry (id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_sie_entry_link_target
        FOREIGN KEY (target_entry_id)
        REFERENCES sie_entry (id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_sie_entry_link_relation
        UNIQUE (
            source_entry_id,
            target_entry_id,
            relation
        ),

    CONSTRAINT ck_sie_entry_link_no_self_reference
        CHECK (
            source_entry_id <> target_entry_id
        ),

    CONSTRAINT ck_sie_entry_link_metadata
        CHECK (
            jsonb_typeof(metadata) = 'object'
        )

);

-- ============================================================
-- 9. TABLE: sie_tag
-- ============================================================

CREATE TABLE sie_tag (

    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    name ras_nonempty_text NOT NULL,

    description TEXT,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_sie_tag_name
        UNIQUE (name)

);

-- ============================================================
-- 10. TABLE: sie_entry_tag
--
-- Many-to-many classification relationship.
-- Tags do not independently establish validity.
-- ============================================================

CREATE TABLE sie_entry_tag (

    entry_id UUID NOT NULL,

    tag_id UUID NOT NULL,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT pk_sie_entry_tag
        PRIMARY KEY (entry_id, tag_id),

    CONSTRAINT fk_sie_entry_tag_entry
        FOREIGN KEY (entry_id)
        REFERENCES sie_entry (id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_sie_entry_tag_tag
        FOREIGN KEY (tag_id)
        REFERENCES sie_tag (id)
        ON DELETE RESTRICT

);

-- ============================================================
-- 11. TABLE: sie_validation_event
--
-- Append-only verification observations and decisions.
--
-- Certificates are embedded in verification_decision events.
-- No separate certificate table is required.
-- ============================================================

CREATE TABLE sie_validation_event (

    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    entry_id UUID NOT NULL,

    event_type validation_event_type NOT NULL,

    context_id ras_nonempty_text,

    actor ras_nonempty_text NOT NULL,

    evaluation_profile ras_nonempty_text NOT NULL,

    policy_id ras_nonempty_text NOT NULL,

    policy_version ras_nonempty_text NOT NULL,

    formula_profile ras_nonempty_text,

    formula_version ras_nonempty_text,

    result validation_result NOT NULL,

    -- Reproduction and falsification observations

    valid_trials BIGINT,

    successful_trials BIGINT,

    critical_falsification BOOLEAN,

    -- Evidence and applicability evaluation

    evidence_level evidence_level,

    evidence_quality ras_score,

    context_compatibility ras_score,

    -- Verification resource accounting

    resource_cost ras_cost,

    cost_unit ras_nonempty_text,

    measurement_type measurement_type,

    -- Immutable certificate snapshot

    certificate_id ras_nonempty_text,

    certificate JSONB,

    -- Evaluation revision

    evaluated_state_revision BIGINT,

    -- Append-only correction lineage

    supersedes_event_id UUID,

    correction_reason TEXT,

    payload JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    provenance JSONB NOT NULL,

    metadata JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    occurred_at TIMESTAMPTZ NOT NULL,

    recorded_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_sie_validation_event_entry
        FOREIGN KEY (entry_id)
        REFERENCES sie_entry (id)
        ON DELETE RESTRICT,

    -- Composite keys support same-record foreign references.

    CONSTRAINT uq_sie_validation_event_entry_id
        UNIQUE (entry_id, id),

    CONSTRAINT uq_sie_validation_certificate_id
        UNIQUE (certificate_id),

    CONSTRAINT uq_sie_validation_entry_certificate
        UNIQUE (entry_id, certificate_id),

    CONSTRAINT fk_sie_validation_event_supersedes
        FOREIGN KEY (entry_id, supersedes_event_id)
        REFERENCES sie_validation_event (entry_id, id)
        ON DELETE RESTRICT,

    -- Trial count integrity

    CONSTRAINT ck_sie_validation_trial_pair
        CHECK (
            (
                valid_trials IS NULL
                AND successful_trials IS NULL
            )
            OR
            (
                valid_trials IS NOT NULL
                AND successful_trials IS NOT NULL
                AND valid_trials >= 0
                AND successful_trials >= 0
                AND successful_trials <= valid_trials
            )
        ),

    CONSTRAINT ck_sie_validation_trial_event_type
        CHECK (
            event_type IN (
                'reproduction',
                'falsification'
            )
            OR (
                valid_trials IS NULL
                AND successful_trials IS NULL
            )
        ),

    CONSTRAINT ck_sie_validation_resolved_trials
        CHECK (
            event_type NOT IN (
                'reproduction',
                'falsification'
            )
            OR result NOT IN ('pass', 'fail')
            OR (
                valid_trials IS NOT NULL
                AND valid_trials > 0
            )
        ),

    -- Critical falsification

    CONSTRAINT ck_sie_validation_critical_event
        CHECK (
            critical_falsification IS DISTINCT FROM TRUE
            OR (
                event_type IN (
                    'falsification',
                    'verification_decision'
                )
                AND result = 'fail'
                AND payload ? 'affected_scope'
                AND payload ? 'criticality_reason'
                AND payload ? 'evidence_refs'
            )
        ),

    -- Formula identity

    CONSTRAINT ck_sie_validation_formula_pair
        CHECK (
            (
                formula_profile IS NULL
                AND formula_version IS NULL
            )
            OR
            (
                formula_profile IS NOT NULL
                AND formula_version IS NOT NULL
            )
        ),

    -- Resource accounting

    CONSTRAINT ck_sie_validation_resource_context
        CHECK (
            resource_cost IS NULL
            OR (
                cost_unit IS NOT NULL
                AND measurement_type IS NOT NULL
            )
        ),

    -- Evidence review

    CONSTRAINT ck_sie_validation_evidence_pass
        CHECK (
            event_type <> 'evidence_review'
            OR result <> 'pass'
            OR evidence_quality IS NOT NULL
        ),

    -- Applicability review

    CONSTRAINT ck_sie_validation_applicability_context
        CHECK (
            event_type <> 'applicability_review'
            OR context_id IS NOT NULL
        ),

    CONSTRAINT ck_sie_validation_applicability_pass
        CHECK (
            event_type <> 'applicability_review'
            OR result <> 'pass'
            OR context_compatibility IS NOT NULL
        ),

    -- Certificate representation

    CONSTRAINT ck_sie_validation_certificate_pair
        CHECK (
            (
                certificate_id IS NULL
                AND certificate IS NULL
            )
            OR
            (
                certificate_id IS NOT NULL
                AND certificate IS NOT NULL
                AND jsonb_typeof(certificate) = 'object'
                AND event_type = 'verification_decision'
            )
        ),

    -- Basic event/certificate consistency.
    -- Full certificate schema validation remains mandatory.

    CONSTRAINT ck_sie_validation_certificate_identity
        CHECK (
            certificate IS NULL
            OR ((
                certificate ->> 'certificate_id'
                    = certificate_id::TEXT

                AND certificate ->> 'record_id'
                    = entry_id::TEXT

                AND certificate ->> 'context_id'
                    = context_id::TEXT

                AND certificate ->> 'policy_id'
                    = policy_id::TEXT

                AND certificate ->> 'policy_version'
                    = policy_version::TEXT

                AND certificate ->> 'evaluation_profile'
                    = evaluation_profile::TEXT

                AND certificate ->> 'formula_profile'
                    = formula_profile::TEXT

                AND certificate ->> 'formula_version'
                    = formula_version::TEXT

                AND certificate
                    -> 'decision'
                    ->> 'verification_result'
                    = result::TEXT
            ) IS TRUE)
        ),

    CONSTRAINT ck_sie_validation_success_certificate
        CHECK (
            event_type <> 'verification_decision'
            OR result <> 'pass'
            OR (
                certificate_id IS NOT NULL
                AND certificate IS NOT NULL
                AND critical_falsification IS FALSE
                AND formula_profile IS NOT NULL
                AND formula_version IS NOT NULL
                AND context_id IS NOT NULL
            )
        ),

    -- Correction lineage

    CONSTRAINT ck_sie_validation_no_self_supersession
        CHECK (
            supersedes_event_id IS NULL
            OR supersedes_event_id <> id
        ),

    CONSTRAINT ck_sie_validation_correction_reason
        CHECK (
            supersedes_event_id IS NULL
            OR (
                correction_reason IS NOT NULL
                AND correction_reason ~ '[^[:space:]]'
            )
        ),

    -- Revision and JSON representation

    CONSTRAINT ck_sie_validation_revision
        CHECK (
            evaluated_state_revision IS NULL
            OR evaluated_state_revision >= 0
        ),

    CONSTRAINT ck_sie_validation_json
        CHECK (
            jsonb_typeof(payload) = 'object'
            AND jsonb_typeof(provenance) = 'object'
            AND jsonb_typeof(metadata) = 'object'
        ),

    CONSTRAINT ck_sie_validation_timestamp_order
        CHECK (
            recorded_at >= occurred_at
        )

);

-- ============================================================
-- 12. TABLE: sie_usage
--
-- Reasoning reuse observations.
--
-- Actual execution, rejection, and deferred execution are
-- distinguished through reuse_type and decision metadata.
-- ============================================================

CREATE TABLE sie_usage (

    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    entry_id UUID NOT NULL,

    context_id ras_nonempty_text NOT NULL,

    actor ras_nonempty_text NOT NULL,

    reuse_mode reuse_mode NOT NULL,

    reuse_type reuse_type NOT NULL,

    outcome reuse_outcome NOT NULL
        DEFAULT 'unknown',

    component_refs JSONB NOT NULL
        DEFAULT '[]'::JSONB,

    decision_reason ras_nonempty_text NOT NULL,

    certificate_ref ras_nonempty_text,

    policy_id ras_nonempty_text,

    policy_version ras_nonempty_text,

    decision_state_revision BIGINT,

    -- Resource accounting

    baseline_cost ras_cost,

    actual_cost ras_cost,

    cost_unit ras_nonempty_text,

    measurement_type measurement_type,

    accounting_context JSONB,

    -- Additional outcome and correction information

    outcome_basis ras_nonempty_text NOT NULL
        DEFAULT 'unknown',

    outcome_criteria TEXT,

    outcome_details TEXT,

    request_id TEXT,

    supersedes_event_id UUID,

    provenance JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    metadata JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    decided_at TIMESTAMPTZ NOT NULL,

    occurred_at TIMESTAMPTZ NOT NULL,

    recorded_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_sie_usage_entry
        FOREIGN KEY (entry_id)
        REFERENCES sie_entry (id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_sie_usage_entry_id
        UNIQUE (entry_id, id),

    -- A usage event cannot reference another record's certificate.

    CONSTRAINT fk_sie_usage_certificate
        FOREIGN KEY (entry_id, certificate_ref)
        REFERENCES sie_validation_event (
            entry_id,
            certificate_id
        )
        ON DELETE RESTRICT,

    CONSTRAINT fk_sie_usage_supersedes
        FOREIGN KEY (entry_id, supersedes_event_id)
        REFERENCES sie_usage (entry_id, id)
        ON DELETE RESTRICT,

    -- Reuse scope

    CONSTRAINT ck_sie_usage_component_refs
        CHECK (
            jsonb_typeof(component_refs) = 'array'
        ),

    CONSTRAINT ck_sie_usage_full_scope
        CHECK (
            reuse_type <> 'full'
            OR component_refs = '[]'::JSONB
        ),

    CONSTRAINT ck_sie_usage_partial_scope
        CHECK (
            reuse_type <> 'partial'
            OR CASE
                WHEN jsonb_typeof(component_refs) = 'array'
                THEN jsonb_array_length(component_refs) > 0
                ELSE FALSE
            END
        ),

    -- Rejected requests are not executed reuse outcomes.

    CONSTRAINT ck_sie_usage_rejected_outcome
        CHECK (
            reuse_type <> 'rejected'
            OR outcome = 'unknown'
        ),

    -- Completed reuse requires a traceable decision.

    CONSTRAINT ck_sie_usage_execution_trace
        CHECK (
            reuse_type = 'rejected'
            OR (
                certificate_ref IS NOT NULL
                AND policy_id IS NOT NULL
                AND policy_version IS NOT NULL
                AND decision_state_revision IS NOT NULL
            )
        ),

    CONSTRAINT ck_sie_usage_policy_pair
        CHECK (
            (
                policy_id IS NULL
                AND policy_version IS NULL
            )
            OR
            (
                policy_id IS NOT NULL
                AND policy_version IS NOT NULL
            )
        ),

    CONSTRAINT ck_sie_usage_revision
        CHECK (
            decision_state_revision IS NULL
            OR decision_state_revision >= 0
        ),

    -- Outcome basis remains independent of resource measurement.

    CONSTRAINT ck_sie_usage_outcome_basis
        CHECK (
            outcome_basis IN (
                'empirical',
                'simulation',
                'unknown'
            )
        ),

    CONSTRAINT ck_sie_usage_known_outcome
        CHECK (
            outcome = 'unknown'
            OR (
                outcome_criteria IS NOT NULL
                AND outcome_criteria ~ '[^[:space:]]'
            )
        ),

    -- Resource accounting

    CONSTRAINT ck_sie_usage_resource_context
        CHECK (
            (
                baseline_cost IS NULL
                AND actual_cost IS NULL
            )
            OR
            (
                cost_unit IS NOT NULL
                AND measurement_type IS NOT NULL
                AND accounting_context IS NOT NULL
                AND jsonb_typeof(accounting_context) = 'object'
            )
        ),

    CONSTRAINT ck_sie_usage_accounting_context
        CHECK (
            accounting_context IS NULL
            OR jsonb_typeof(accounting_context) = 'object'
        ),

    -- Correction lineage

    CONSTRAINT ck_sie_usage_no_self_supersession
        CHECK (
            supersedes_event_id IS NULL
            OR supersedes_event_id <> id
        ),

    CONSTRAINT ck_sie_usage_correction_details
        CHECK (
            supersedes_event_id IS NULL
            OR (
                outcome_details IS NOT NULL
                AND outcome_details ~ '[^[:space:]]'
            )
        ),

    CONSTRAINT ck_sie_usage_json
        CHECK (
            jsonb_typeof(provenance) = 'object'
            AND jsonb_typeof(metadata) = 'object'
        ),

    CONSTRAINT ck_sie_usage_timestamp_order
        CHECK (
            decided_at <= occurred_at
            AND occurred_at <= recorded_at
        )

);

-- ============================================================
-- 13. TABLE: sie_metabolism_event
--
-- Append-only operational transition history.
--
-- Every committed event increments state_revision by one.
--
-- Event insertion and sie_entry projection changes must be
-- performed in one authorized database transaction.
-- ============================================================

CREATE TABLE sie_metabolism_event (

    id UUID PRIMARY KEY
        DEFAULT gen_random_uuid(),

    entry_id UUID NOT NULL,

    event_type metabolism_event_type NOT NULL,

    context_id ras_nonempty_text,

    previous_validation_status validation_status NOT NULL,

    new_validation_status validation_status NOT NULL,

    previous_metabolic_status metabolic_status NOT NULL,

    new_metabolic_status metabolic_status NOT NULL,

    previous_state_revision BIGINT NOT NULL,

    new_state_revision BIGINT NOT NULL,

    trigger ras_nonempty_text NOT NULL,

    reason ras_nonempty_text NOT NULL,

    policy_id ras_nonempty_text NOT NULL,

    policy_version ras_nonempty_text NOT NULL,

    actor ras_nonempty_text NOT NULL,

    authorization_ref ras_nonempty_text,

    validation_event_ref UUID,

    previous_metadata JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    new_metadata JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    payload JSONB NOT NULL
        DEFAULT '{"restriction_action":"none"}'::JSONB,

    provenance JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    metadata JSONB NOT NULL
        DEFAULT '{}'::JSONB,

    occurred_at TIMESTAMPTZ NOT NULL,

    recorded_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_sie_metabolism_event_entry
        FOREIGN KEY (entry_id)
        REFERENCES sie_entry (id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_sie_metabolism_validation
        FOREIGN KEY (
            entry_id,
            validation_event_ref
        )
        REFERENCES sie_validation_event (
            entry_id,
            id
        )
        ON DELETE RESTRICT,

    -- One committed event per operational revision.

    CONSTRAINT uq_sie_metabolism_revision
        UNIQUE (
            entry_id,
            new_state_revision
        ),

    CONSTRAINT ck_sie_metabolism_revision
        CHECK (
            previous_state_revision >= 0
            AND new_state_revision::NUMERIC
                = previous_state_revision::NUMERIC + 1
        ),

    -- Initial lifecycle state

    CONSTRAINT ck_sie_metabolism_initial_state
        CHECK (
            previous_state_revision <> 0
            OR (
                previous_validation_status = 'draft'
                AND previous_metabolic_status = 'dormant'
            )
        ),

    -- Previous state compatibility

    CONSTRAINT ck_sie_metabolism_previous_state
        CHECK (
            CASE previous_validation_status

                WHEN 'draft' THEN
                    previous_metabolic_status IN (
                        'dormant',
                        'archived'
                    )

                WHEN 'candidate' THEN
                    previous_metabolic_status IN (
                        'dormant',
                        'stale',
                        'deprecated',
                        'archived'
                    )

                WHEN 'verified' THEN
                    TRUE

                ELSE
                    previous_metabolic_status <> 'active'

            END
        ),

    -- New state compatibility

    CONSTRAINT ck_sie_metabolism_new_state
        CHECK (
            CASE new_validation_status

                WHEN 'draft' THEN
                    new_metabolic_status IN (
                        'dormant',
                        'archived'
                    )

                WHEN 'candidate' THEN
                    new_metabolic_status IN (
                        'dormant',
                        'stale',
                        'deprecated',
                        'archived'
                    )

                WHEN 'verified' THEN
                    TRUE

                ELSE
                    new_metabolic_status <> 'active'

            END
        ),

    -- Finalized records cannot return to draft.

    CONSTRAINT ck_sie_metabolism_no_return_to_draft
        CHECK (
            previous_validation_status = 'draft'
            OR new_validation_status <> 'draft'
        ),

    -- Activation requires verified / dormant -> verified / active.

    CONSTRAINT ck_sie_metabolism_activation
        CHECK (
            event_type <> 'activation'
            OR ((
                previous_validation_status = 'verified'
                AND new_validation_status = 'verified'
                AND previous_metabolic_status = 'dormant'
                AND new_metabolic_status = 'active'
                AND validation_event_ref IS NOT NULL
                AND payload ->> 'evaluation_mode' = 'standard'
                AND payload ->> 'evaluation_basis'
                    IN ('empirical', 'simulation')
                AND payload ->> 'restriction_action' = 'none'
                AND jsonb_typeof(
                    payload -> 'certificate_ref'
                ) = 'string'
                AND payload ->> 'certificate_ref'
                    ~ '[^[:space:]]'
            ) IS TRUE)
        ),

    CONSTRAINT ck_sie_metabolism_active_entry
        CHECK (
            new_metabolic_status <> 'active'
            OR previous_metabolic_status = 'active'
            OR event_type = 'activation'
        ),

    -- Bootstrap cannot activate an asset.

    CONSTRAINT ck_sie_metabolism_bootstrap
        CHECK (
            payload ->> 'evaluation_mode'
                IS DISTINCT FROM 'bootstrap'
            OR new_metabolic_status <> 'active'
        ),

    -- Dormancy and archival

    CONSTRAINT ck_sie_metabolism_dormancy
        CHECK (
            event_type <> 'dormancy'
            OR (
                previous_metabolic_status = 'active'
                AND new_metabolic_status = 'dormant'
            )
        ),

    CONSTRAINT ck_sie_metabolism_archival
        CHECK (
            event_type <> 'archival'
            OR new_metabolic_status = 'archived'
        ),

    -- Reactivation is not activation.

    CONSTRAINT ck_sie_metabolism_reactivation
        CHECK (
            event_type <> 'reactivation'
            OR (
                previous_metabolic_status <> 'active'
                AND new_metabolic_status IN (
                    'stale',
                    'dormant'
                )
            )
        ),

    -- Verified state requires a verification decision reference.

    CONSTRAINT ck_sie_metabolism_verified_transition
        CHECK (
            new_validation_status <> 'verified'
            OR previous_validation_status = 'verified'
            OR (
                event_type = 'validation_transition'
                AND validation_event_ref IS NOT NULL
            )
        ),

    -- Restriction representation

    CONSTRAINT ck_sie_metabolism_restriction_action
        CHECK ((
            payload ->> 'restriction_action'
                IN ('none', 'block', 'release')
        ) IS TRUE),

    CONSTRAINT ck_sie_metabolism_restriction_identity
        CHECK (
            payload ->> 'restriction_action' = 'none'
            OR ((
                jsonb_typeof(
                    payload -> 'restriction_id'
                ) = 'string'
                AND payload ->> 'restriction_id'
                    ~ '[^[:space:]]'
                AND jsonb_typeof(
                    payload -> 'scope'
                ) = 'object'
                AND payload -> 'scope' ->> 'scope_type'
                    IN (
                        'asset-wide',
                        'context',
                        'component',
                        'unresolved'
                    )
            ) IS TRUE)
        ),

    -- Asset-wide blocking cannot preserve active state.

    CONSTRAINT ck_sie_metabolism_global_block
        CHECK (
            NOT (
                payload ->> 'restriction_action' = 'block'
                AND payload
                    -> 'scope'
                    ->> 'scope_type' = 'asset-wide'
            )
            OR (
                context_id IS NULL
                AND new_metabolic_status <> 'active'
            )
        ),

    -- Restriction release

    CONSTRAINT ck_sie_metabolism_restriction_release
        CHECK (
            payload ->> 'restriction_action' <> 'release'
            OR ((
                authorization_ref IS NOT NULL
                AND validation_event_ref IS NOT NULL
                AND payload
                    -> 'scope'
                    ->> 'scope_type' <> 'unresolved'
                AND event_type IN (
                    'reactivation',
                    'validation_transition',
                    'permission_change',
                    'review_update'
                )
            ) IS TRUE)
        ),

    -- Critical falsification requires immediate protection.

    CONSTRAINT ck_sie_metabolism_critical_protection
        CHECK (
            payload -> 'critical_falsification'
                IS DISTINCT FROM 'true'::JSONB
            OR ((
                event_type = 'invalidation'
                AND validation_event_ref IS NOT NULL
                AND payload ->> 'priority_class' = 'P0'
                AND payload ->> 'restriction_action' = 'block'
            ) IS TRUE)
        ),

    -- Invalidation and obsolescence

    CONSTRAINT ck_sie_metabolism_invalidation
        CHECK (
            event_type <> 'invalidation'
            OR ((
                validation_event_ref IS NOT NULL
                AND payload ->> 'restriction_action' = 'block'
            ) IS TRUE)
        ),

    CONSTRAINT ck_sie_metabolism_obsolescence
        CHECK (
            new_metabolic_status <> 'obsolete'
            OR previous_metabolic_status = 'obsolete'
            OR ((
                event_type = 'invalidation'
                AND validation_event_ref IS NOT NULL
                AND context_id IS NULL
                AND payload -> 'full_scope_invalidation'
                    = 'true'::JSONB
                AND payload
                    -> 'scope'
                    ->> 'scope_type' = 'asset-wide'
                AND payload ->> 'restriction_action' = 'block'
            ) IS TRUE)
        ),

    -- Metadata and timestamps

    CONSTRAINT ck_sie_metabolism_json
        CHECK (
            jsonb_typeof(previous_metadata) = 'object'
            AND jsonb_typeof(new_metadata) = 'object'
            AND jsonb_typeof(payload) = 'object'
            AND jsonb_typeof(provenance) = 'object'
            AND jsonb_typeof(metadata) = 'object'
        ),

    CONSTRAINT ck_sie_metabolism_timestamp_order
        CHECK (
            recorded_at >= occurred_at
        )

);

-- ============================================================
-- 14. DATABASE DOCUMENTATION
-- ============================================================

COMMENT ON TABLE sie_entry IS
    'Version-specific reasoning asset and current operational projection.';

COMMENT ON TABLE sie_source IS
    'Local source identities and provenance references.';

COMMENT ON TABLE sie_assumption IS
    'Explicit mandatory and optional reasoning assumptions.';

COMMENT ON TABLE sie_evidence IS
    'Supporting, contradicting, and contextual evidence.';

COMMENT ON TABLE sie_reasoning_step IS
    'Explicit documented reasoning steps, not hidden model reasoning.';

COMMENT ON TABLE sie_entry_link IS
    'Exact-version relationships between reasoning records.';

COMMENT ON TABLE sie_tag IS
    'Administrative and semantic classification tags.';

COMMENT ON TABLE sie_entry_tag IS
    'Many-to-many association between reasoning records and tags.';

COMMENT ON TABLE sie_validation_event IS
    'Verification observations, decisions, and immutable certificate snapshots.';

COMMENT ON TABLE sie_usage IS
    'Reasoning reuse observations and comparable resource accounting.';

COMMENT ON TABLE sie_metabolism_event IS
    'Operational transition, review, restriction, and metabolism history.';

COMMENT ON COLUMN sie_entry.asset_id IS
    'Logical reasoning asset identity shared across versions.';

COMMENT ON COLUMN sie_entry.id IS
    'Exact record identity. References must pin the evaluated version.';

COMMENT ON COLUMN sie_entry.confidence IS
    'Declared confidence. Not equivalent to verified quality or validity.';

COMMENT ON COLUMN sie_entry.state_revision IS
    'Monotonic operational revision, independent of content version.';

COMMENT ON COLUMN sie_entry.finalized_at IS
    'First candidate admission boundary. Finalized content requires protection.';

COMMENT ON COLUMN sie_validation_event.certificate IS
    'Versioned verification snapshot. Does not independently authorize current reuse.';

COMMENT ON COLUMN sie_validation_event.critical_falsification IS
    'True means confirmed critical finding; false means none identified within scope; null means unresolved or not assessed.';

COMMENT ON COLUMN sie_usage.baseline_cost IS
    'Comparable baseline resource cost. Null represents unknown cost.';

COMMENT ON COLUMN sie_usage.actual_cost IS
    'Recorded actual or modeled resource consumption under the declared measurement classification.';

COMMENT ON COLUMN sie_usage.outcome_basis IS
    'Basis of the observed outcome, independent of resource measurement classification.';

COMMENT ON COLUMN sie_metabolism_event.payload IS
    'Scoped restriction, evaluation, maintenance, and transition details.';

-- ============================================================
-- 15. INSTALLATION BOUNDARY
--
-- This file establishes tables and local integrity rules.
--
-- The following must be installed or implemented separately:
--
--   - Initial-state enforcement on INSERT
--   - Finalized content immutability
--   - Append-only event protection
--   - Exact lifecycle transition rules
--   - Operational revision synchronization
--   - Atomic critical restriction handling
--   - Restriction identity and release integrity
--   - Dependency cycle detection
--   - Local JSON reference resolution
--   - Certificate and registry validation
--   - Observation correction integrity
--   - Simulation isolation
--   - Authorization and execution boundaries
--
-- Do not expose operational write access before these
-- protections have been installed and verified.
-- ============================================================

COMMIT;

-- ============================================================
-- END OF SCHEMA
-- ============================================================
