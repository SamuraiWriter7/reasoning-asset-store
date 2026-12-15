
-- ============================================================
-- Reasoning Asset Store (RAS)
-- Reference Seed Data v0.1.0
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
-- IMPORTANT:
--   All observations are synthetic reference fixtures.
--   No empirical validity is claimed.
--   No operational reuse is authorized.
--
-- Execute only in a dedicated development or test database.
-- This script is intended for one-time fixture installation.
--
-- No triggers or constraints are disabled.
-- No direct operational state mutation is performed.
-- ============================================================

BEGIN;

SET LOCAL TIME ZONE 'UTC';
SET LOCAL statement_timeout = '60s';
SET LOCAL lock_timeout = '10s';


-- ============================================================
-- 1. INSTALLATION GUARD
--
-- Refuse installation into a populated RAS database.
-- ============================================================

DO $$
BEGIN

    IF EXISTS (
        SELECT 1 FROM sie_entry
    ) THEN
        RAISE EXCEPTION
            'SEED_DATABASE_NOT_EMPTY';
    END IF;

    IF EXISTS (
        SELECT 1 FROM sie_tag
    ) THEN
        RAISE EXCEPTION
            'SEED_TAG_REGISTRY_NOT_EMPTY';
    END IF;

END;
$$;


-- ============================================================
-- 2. REASONING ASSET REGISTRATION
--
-- All records begin as draft / dormant / revision 0.
--
-- A001 and A006 share the same logical asset identity.
-- ============================================================

INSERT INTO sie_entry (
    id,
    asset_id,
    version,
    type,
    title,
    summary,
    problem_statement,
    conclusion,
    structural_input,
    structural_process,
    structural_output,
    failure_conditions,
    invalidation_conditions,
    applicability,
    confidence,
    creator,
    source_type,
    permissions,
    provenance_metadata,
    metadata,
    origin_created_at,
    created_at,
    updated_at
)
VALUES

-- ------------------------------------------------------------
-- A001: Reasoning
-- Shared Dependency Risk
-- ------------------------------------------------------------

(
    '10000000-0000-4000-8000-000000000001',
    '20000000-0000-4000-8000-000000000001',
    1,
    'reasoning',

    'Shared Dependency Risk',

    'A conceptual reasoning model for correlated failures
     caused by shared critical dependencies.',

    'Can apparently independent systems fail together
     because of an underlying shared dependency?',

    'Shared critical dependencies may create correlated
     failure risks when independent fallback is absent.',

    '[
        "Declared system architecture",
        "Dependency relationships",
        "Fallback conditions"
    ]'::JSONB,

    '[
        "Identify shared dependencies",
        "Determine dependency criticality",
        "Evaluate independent fallback",
        "Identify correlated failure exposure"
    ]'::JSONB,

    '[
        "Shared dependency risk assessment"
    ]'::JSONB,

    '[
        "Dependency inventory is incomplete",
        "Fallback independence is unresolved"
    ]'::JSONB,

    '[
        "The relevant dependency is no longer shared",
        "Independent fallback removes the evaluated exposure"
    ]'::JSONB,

    '{
        "domain": "distributed-ai-architecture",
        "scope": "Conceptual shared dependency analysis",
        "conditions": [
            "A shared critical dependency exists",
            "Independent fallback is insufficient"
        ],
        "limitations": [
            "No empirical validation has been performed"
        ],
        "context_refs": ["CTX-001"]
    }'::JSONB,

    NULL,

    'Kazene Research Institute',

    'hybrid',

    '{
        "normal_reuse": false,
        "evaluation_reuse": true,
        "partial_reuse": false,
        "attribution_required": true
    }'::JSONB,

    '{
        "creation_method": "synthetic-reference-fixture"
    }'::JSONB,

    '{
        "fixture_id": "RAS-SEED-A001",
        "experimental": true,
        "synthetic": true
    }'::JSONB,

    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
),

-- ------------------------------------------------------------
-- A002: Method
-- Dependency Inspection Method
-- ------------------------------------------------------------

(
    '10000000-0000-4000-8000-000000000002',
    '20000000-0000-4000-8000-000000000002',
    1,
    'method',

    'Dependency Inspection Method',

    'A proposed procedure for inspecting exact-version
     reasoning dependencies.',

    'How can unresolved dependencies be identified
     before reasoning reuse?',

    'Inspect declared mandatory dependencies and defer
     reuse when required information remains unresolved.',

    '[
        "Exact record identity",
        "Declared dependency graph",
        "Evaluation context"
    ]'::JSONB,

    '[
        "Resolve exact dependency versions",
        "Inspect mandatory relationships",
        "Check dependency readiness",
        "Report unresolved dependencies"
    ]'::JSONB,

    '[
        "Dependency inspection report"
    ]'::JSONB,

    '[
        "Required dependency cannot be resolved",
        "Traversal resource limit is exceeded"
    ]'::JSONB,

    '[
        "The dependency model changes",
        "The inspection procedure becomes incompatible"
    ]'::JSONB,

    '{
        "domain": "distributed-ai-architecture",
        "scope": "Declared exact-version dependencies",
        "conditions": [
            "Dependency relationships are available"
        ],
        "limitations": [
            "Does not replace scientific verification"
        ],
        "context_refs": ["CTX-001"]
    }'::JSONB,

    NULL,

    'Kazene Research Institute',

    'hybrid',

    '{
        "normal_reuse": false,
        "evaluation_reuse": true,
        "partial_reuse": true,
        "attribution_required": true
    }'::JSONB,

    '{
        "creation_method": "synthetic-reference-fixture"
    }'::JSONB,

    '{
        "fixture_id": "RAS-SEED-A002",
        "experimental": true,
        "synthetic": true
    }'::JSONB,

    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
),

-- ------------------------------------------------------------
-- A003: Failure
-- Redundancy Failure Case
-- ------------------------------------------------------------

(
    '10000000-0000-4000-8000-000000000003',
    '20000000-0000-4000-8000-000000000003',
    1,
    'failure',

    'Redundancy Failure Case',

    'A hypothetical failure scenario in which redundant
     components share an unavailable critical service.',

    'Does component duplication alone guarantee
     independent fault tolerance?',

    'Component duplication does not by itself eliminate
     failures caused by shared critical dependencies.',

    '[
        "Hypothetical redundant architecture",
        "Shared critical service"
    ]'::JSONB,

    '[
        "Assume failure of the shared service",
        "Examine each redundant component",
        "Identify common failure exposure"
    ]'::JSONB,

    '[
        "Conditional failure warning"
    ]'::JSONB,

    '[
        "The failure mechanism is misidentified"
    ]'::JSONB,

    '[
        "The components have independent operational fallback"
    ]'::JSONB,

    '{
        "domain": "distributed-ai-architecture",
        "scope": "Hypothetical correlated failure scenario",
        "conditions": [
            "Redundant components depend on one critical service"
        ],
        "limitations": [
            "This is not an observed incident"
        ],
        "context_refs": ["CTX-001"]
    }'::JSONB,

    NULL,

    'Kazene Research Institute',

    'hybrid',

    '{
        "normal_reuse": false,
        "evaluation_reuse": true,
        "partial_reuse": false,
        "attribution_required": true
    }'::JSONB,

    '{
        "creation_method": "synthetic-reference-fixture"
    }'::JSONB,

    '{
        "fixture_id": "RAS-SEED-A003",
        "experimental": true,
        "synthetic": true
    }'::JSONB,

    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
),

-- ------------------------------------------------------------
-- A004: Fact
-- Resource Accounting Identity
-- ------------------------------------------------------------

(
    '10000000-0000-4000-8000-000000000004',
    '20000000-0000-4000-8000-000000000004',
    1,
    'fact',

    'Resource Accounting Identity',

    'A declared arithmetic identity for resource differences.',

    'How is a comparable resource difference calculated?',

    'The resource difference is the baseline cost
     minus the actual cost.',

    '[
        "Baseline cost B",
        "Actual cost A",
        "Comparable resource units"
    ]'::JSONB,

    '[
        "Validate accounting compatibility",
        "Subtract actual cost from baseline cost"
    ]'::JSONB,

    '[
        "Resource difference DELTA_R = B - A"
    ]'::JSONB,

    '[
        "Resource units are incompatible",
        "Accounting boundaries are incompatible"
    ]'::JSONB,

    '[
        "The accounting definition changes"
    ]'::JSONB,

    '{
        "domain": "reasoning-resource-accounting",
        "scope": "Declared arithmetic resource identity",
        "conditions": [
            "Baseline and actual measurements are comparable"
        ],
        "limitations": [
            "Does not establish empirical resource savings",
            "Formal verification profile is not enabled"
        ],
        "context_refs": ["CTX-ACCOUNTING-001"]
    }'::JSONB,

    NULL,

    'Kazene Research Institute',

    'human',

    '{
        "normal_reuse": false,
        "evaluation_reuse": true,
        "partial_reuse": false,
        "attribution_required": true
    }'::JSONB,

    '{
        "creation_method": "declared-accounting-definition"
    }'::JSONB,

    '{
        "fixture_id": "RAS-SEED-A004",
        "experimental": true,
        "synthetic": true
    }'::JSONB,

    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
),

-- ------------------------------------------------------------
-- A005: Wisdom
-- Context Before Reuse
-- ------------------------------------------------------------

(
    '10000000-0000-4000-8000-000000000005',
    '20000000-0000-4000-8000-000000000005',
    1,
    'wisdom',

    'Context Before Reuse',

    'A proposed design principle for contextual reasoning reuse.',

    'Should previously useful reasoning be reused
     without checking current conditions?',

    'Evaluate current applicability before relying
     on previously documented reasoning.',

    '[
        "Previously documented reasoning",
        "Current evaluation context"
    ]'::JSONB,

    '[
        "Identify original assumptions",
        "Compare current conditions",
        "Resolve applicability before reuse"
    ]'::JSONB,

    '[
        "Context-sensitive reuse recommendation"
    ]'::JSONB,

    '[
        "Relevant context information is unavailable"
    ]'::JSONB,

    '[
        "The declared design principle is superseded
         by a better-supported policy"
    ]'::JSONB,

    '{
        "domain": "reasoning-governance",
        "scope": "Proposed reasoning management principle",
        "conditions": [
            "Reasoning validity depends on context"
        ],
        "limitations": [
            "Not an empirically established universal principle"
        ],
        "context_refs": ["CTX-GOVERNANCE-001"]
    }'::JSONB,

    NULL,

    'Kazene Research Institute',

    'human',

    '{
        "normal_reuse": false,
        "evaluation_reuse": true,
        "partial_reuse": false,
        "attribution_required": true
    }'::JSONB,

    '{
        "creation_method": "conceptual-design-principle"
    }'::JSONB,

    '{
        "fixture_id": "RAS-SEED-A005",
        "experimental": true,
        "synthetic": true
    }'::JSONB,

    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
),

-- ------------------------------------------------------------
-- A006: Reasoning
-- Shared Dependency Risk v2
--
-- Same logical asset as A001.
-- Exact record identity and content version differ.
-- ------------------------------------------------------------

(
    '10000000-0000-4000-8000-000000000006',
    '20000000-0000-4000-8000-000000000001',
    2,
    'reasoning',

    'Shared Dependency Risk v2',

    'An extended conceptual model incorporating dependency
     inspection and explicit uncertainty handling.',

    'How should shared dependency risk be evaluated
     when architecture information is incomplete?',

    'Shared dependency exposure requires inspection of
     mandatory dependencies and fallback independence.
     Unresolved architecture information requires deferral.',

    '[
        "Declared architecture",
        "Exact-version dependency graph",
        "Fallback information",
        "Evaluation context"
    ]'::JSONB,

    '[
        "Inspect mandatory dependencies",
        "Identify shared critical components",
        "Evaluate independent fallback",
        "Preserve unresolved conditions",
        "Produce a scoped risk recommendation"
    ]'::JSONB,

    '[
        "Scoped risk assessment",
        "Unresolved dependency report"
    ]'::JSONB,

    '[
        "Dependency inventory is incomplete",
        "Evaluation context cannot be resolved",
        "Fallback independence cannot be established"
    ]'::JSONB,

    '[
        "The relevant dependency is no longer shared",
        "Independent fallback removes the evaluated exposure",
        "A material counterexample invalidates the model"
    ]'::JSONB,

    '{
        "domain": "distributed-ai-architecture",
        "scope": "Context-dependent shared dependency analysis",
        "conditions": [
            "Exact dependency versions are declared",
            "Mandatory architecture conditions are inspectable"
        ],
        "limitations": [
            "All current observations are synthetic"
        ],
        "context_refs": ["CTX-001"]
    }'::JSONB,

    NULL,

    'Kazene Research Institute',

    'hybrid',

    '{
        "normal_reuse": false,
        "evaluation_reuse": true,
        "partial_reuse": true,
        "attribution_required": true
    }'::JSONB,

    '{
        "creation_method": "synthetic-reference-fixture",
        "derived_from_record":
            "10000000-0000-4000-8000-000000000001"
    }'::JSONB,

    '{
        "fixture_id": "RAS-SEED-A006",
        "experimental": true,
        "synthetic": true
    }'::JSONB,

    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
);


-- ============================================================
-- 3. SOURCE REGISTRATION
--
-- No fabricated external publication or real incident
-- is represented by these fixture sources.
-- ============================================================

INSERT INTO sie_source (
    entry_id,
    source_id,
    title,
    source_type,
    uri,
    metadata
)

SELECT
    e.id,
    'SRC-001',
    'RAS Synthetic Reference Source: ' || e.title,
    e.source_type,
    NULL,

    jsonb_build_object(
        'source_kind', 'synthetic-fixture',
        'empirical', FALSE,
        'locator', e.metadata ->> 'fixture_id',
        'description',
        'Internally constructed reference material'
    )

FROM sie_entry e;


-- ============================================================
-- 4. ASSUMPTIONS
-- ============================================================

INSERT INTO sie_assumption (
    entry_id,
    assumption_id,
    statement,
    mandatory
)
VALUES

(
    '10000000-0000-4000-8000-000000000001',
    'A1',
    'A critical dependency is shared.',
    TRUE
),

(
    '10000000-0000-4000-8000-000000000001',
    'A2',
    'Independent fallback is insufficient.',
    TRUE
),

(
    '10000000-0000-4000-8000-000000000002',
    'A1',
    'Exact dependency records are available.',
    TRUE
),

(
    '10000000-0000-4000-8000-000000000003',
    'A1',
    'Redundant components share a critical service.',
    TRUE
),

(
    '10000000-0000-4000-8000-000000000004',
    'A1',
    'Resource measurements use compatible units.',
    TRUE
),

(
    '10000000-0000-4000-8000-000000000004',
    'A2',
    'Accounting boundaries are comparable.',
    TRUE
),

(
    '10000000-0000-4000-8000-000000000005',
    'A1',
    'The reasoning structure has contextual assumptions.',
    TRUE
),

(
    '10000000-0000-4000-8000-000000000006',
    'A1',
    'Mandatory dependency identities are declared.',
    TRUE
),

(
    '10000000-0000-4000-8000-000000000006',
    'A2',
    'Fallback independence requires explicit assessment.',
    TRUE
);


-- ============================================================
-- 5. EMBEDDED EVIDENCE
--
-- E0 indicates conceptual or hypothetical material.
-- No synthetic evidence is promoted to empirical E2.
-- ============================================================

INSERT INTO sie_evidence (
    entry_id,
    evidence_id,
    level,
    relation,
    description,
    source_ref,
    locator,
    metadata
)

SELECT

    e.id,

    'E1',

    'E0'::evidence_level,

    'contextualizes'::evidence_relation,

    'Conceptual reference material for ' || e.title,

    'SRC-001',

    e.metadata ->> 'fixture_id',

    '{
        "outcome_basis": "simulation",
        "experimental": true,
        "empirical_support": false,
        "source_refs": ["SRC-001"]
    }'::JSONB

FROM sie_entry e;


-- ============================================================
-- 6. EXPLICIT REASONING STEPS
-- ============================================================

INSERT INTO sie_reasoning_step (
    entry_id,
    step_no,
    statement,
    basis,
    assumption_refs,
    evidence_refs
)
VALUES

-- A001

(
    '10000000-0000-4000-8000-000000000001',
    1,
    'Identify the shared critical dependency.',
    'Declared architecture assumptions.',
    '["A1"]'::JSONB,
    '["E1"]'::JSONB
),

(
    '10000000-0000-4000-8000-000000000001',
    2,
    'Inspect whether independent fallback exists.',
    'Conditional failure analysis.',
    '["A1", "A2"]'::JSONB,
    '["E1"]'::JSONB
),

(
    '10000000-0000-4000-8000-000000000001',
    3,
    'Describe the conditional correlated failure exposure.',
    'Conceptual reasoning.',
    '["A1", "A2"]'::JSONB,
    '["E1"]'::JSONB
),

-- A002

(
    '10000000-0000-4000-8000-000000000002',
    1,
    'Resolve exact dependency record identities.',
    'Dependency identity specification.',
    '["A1"]'::JSONB,
    '["E1"]'::JSONB
),

(
    '10000000-0000-4000-8000-000000000002',
    2,
    'Inspect mandatory dependencies.',
    'Declared dependency relationships.',
    '["A1"]'::JSONB,
    '["E1"]'::JSONB
),

(
    '10000000-0000-4000-8000-000000000002',
    3,
    'Report unresolved or incompatible dependencies.',
    'Fail-closed reasoning principle.',
    '["A1"]'::JSONB,
    '["E1"]'::JSONB
),

-- A003

(
    '10000000-0000-4000-8000-000000000003',
    1,
    'Assume failure of the common critical service.',
    'Hypothetical failure condition.',
    '["A1"]'::JSONB,
    '["E1"]'::JSONB
),

(
    '10000000-0000-4000-8000-000000000003',
    2,
    'Identify redundant components exposed to the failure.',
    'Conceptual common dependency analysis.',
    '["A1"]'::JSONB,
    '["E1"]'::JSONB
),

-- A004

(
    '10000000-0000-4000-8000-000000000004',
    1,
    'Confirm compatibility of the two measurements.',
    'Declared accounting conditions.',
    '["A1", "A2"]'::JSONB,
    '["E1"]'::JSONB
),

(
    '10000000-0000-4000-8000-000000000004',
    2,
    'Calculate DELTA_R = B - A.',
    'Arithmetic definition.',
    '["A1", "A2"]'::JSONB,
    '["E1"]'::JSONB
),

-- A005

(
    '10000000-0000-4000-8000-000000000005',
    1,
    'Identify the original reasoning assumptions.',
    'Contextual reasoning principle.',
    '["A1"]'::JSONB,
    '["E1"]'::JSONB
),

(
    '10000000-0000-4000-8000-000000000005',
    2,
    'Inspect applicability to the current context.',
    'Proposed governance principle.',
    '["A1"]'::JSONB,
    '["E1"]'::JSONB
),

-- A006

(
    '10000000-0000-4000-8000-000000000006',
    1,
    'Resolve mandatory dependency versions.',
    'Dependency Inspection Method.',
    '["A1"]'::JSONB,
    '["E1"]'::JSONB
),

(
    '10000000-0000-4000-8000-000000000006',
    2,
    'Identify shared critical dependencies.',
    'Shared Dependency Risk v1.',
    '["A1"]'::JSONB,
    '["E1"]'::JSONB
),

(
    '10000000-0000-4000-8000-000000000006',
    3,
    'Assess fallback independence.',
    'Conditional failure analysis.',
    '["A2"]'::JSONB,
    '["E1"]'::JSONB
),

(
    '10000000-0000-4000-8000-000000000006',
    4,
    'Preserve unresolved conditions and defer conclusions.',
    'Context-sensitive reasoning governance.',
    '["A1", "A2"]'::JSONB,
    '["E1"]'::JSONB
);


-- ============================================================
-- 7. DEPENDENCY AND DERIVATION GRAPH
--
-- Insert outgoing relationships before finalization.
-- ============================================================

INSERT INTO sie_entry_link (
    source_entry_id,
    target_entry_id,
    relation,
    description
)
VALUES

-- Shared Dependency Risk v1 depends on the method.

(
    '10000000-0000-4000-8000-000000000001',
    '10000000-0000-4000-8000-000000000002',
    'depends_on',
    'Uses the declared dependency inspection procedure.'
),

-- The hypothetical failure illustrates the risk.

(
    '10000000-0000-4000-8000-000000000003',
    '10000000-0000-4000-8000-000000000001',
    'supports',
    'Provides a conceptual supporting failure scenario.'
),

-- Context Before Reuse extends the inspection method.

(
    '10000000-0000-4000-8000-000000000005',
    '10000000-0000-4000-8000-000000000002',
    'extends',
    'Adds contextual applicability considerations.'
),

-- Version 2 is derived from version 1.

(
    '10000000-0000-4000-8000-000000000006',
    '10000000-0000-4000-8000-000000000001',
    'derived_from',
    'Extends the original conceptual model.'
),

-- Version 2 depends on the exact method version.

(
    '10000000-0000-4000-8000-000000000006',
    '10000000-0000-4000-8000-000000000002',
    'depends_on',
    'Requires dependency inspection.'
),

-- Version 2 explicitly extends contextual governance.

(
    '10000000-0000-4000-8000-000000000006',
    '10000000-0000-4000-8000-000000000005',
    'extends',
    'Incorporates explicit uncertainty handling.'
);


-- ============================================================
-- 8. TAG REGISTRY
-- ============================================================

INSERT INTO sie_tag (
    id,
    name,
    description
)
VALUES

(
    '30000000-0000-4000-8000-000000000001',
    'dependency-analysis',
    'Declared dependency relationships and correlated risks.'
),

(
    '30000000-0000-4000-8000-000000000002',
    'reasoning-reuse',
    'Context-sensitive reasoning reuse.'
),

(
    '30000000-0000-4000-8000-000000000003',
    'resource-accounting',
    'Reasoning resource measurement and accounting.'
),

(
    '30000000-0000-4000-8000-000000000004',
    'failure-analysis',
    'Failure cases and conditional warnings.'
),

(
    '30000000-0000-4000-8000-000000000005',
    'context-validity',
    'Applicability and contextual validity.'
),

(
    '30000000-0000-4000-8000-000000000006',
    'synthetic-fixture',
    'Experimental reference material.'
),

(
    '30000000-0000-4000-8000-000000000007',
    '推論',
    'Japanese-language reasoning discovery fixture.'
);


-- Associate every record with the synthetic fixture tag.

INSERT INTO sie_entry_tag (
    entry_id,
    tag_id
)
SELECT
    id,
    '30000000-0000-4000-8000-000000000006'
FROM sie_entry;


-- Domain-specific tags.

INSERT INTO sie_entry_tag (
    entry_id,
    tag_id
)
VALUES

(
    '10000000-0000-4000-8000-000000000001',
    '30000000-0000-4000-8000-000000000001'
),

(
    '10000000-0000-4000-8000-000000000002',
    '30000000-0000-4000-8000-000000000001'
),

(
    '10000000-0000-4000-8000-000000000002',
    '30000000-0000-4000-8000-000000000002'
),

(
    '10000000-0000-4000-8000-000000000003',
    '30000000-0000-4000-8000-000000000004'
),

(
    '10000000-0000-4000-8000-000000000004',
    '30000000-0000-4000-8000-000000000003'
),

(
    '10000000-0000-4000-8000-000000000005',
    '30000000-0000-4000-8000-000000000005'
),

(
    '10000000-0000-4000-8000-000000000006',
    '30000000-0000-4000-8000-000000000001'
),

(
    '10000000-0000-4000-8000-000000000006',
    '30000000-0000-4000-8000-000000000002'
),

(
    '10000000-0000-4000-8000-000000000006',
    '30000000-0000-4000-8000-000000000005'
),

(
    '10000000-0000-4000-8000-000000000006',
    '30000000-0000-4000-8000-000000000007'
);


-- ============================================================
-- 9. STRUCTURAL VALIDATION OBSERVATIONS
--
-- Structural validity is not empirical validity.
-- ============================================================

INSERT INTO sie_validation_event (
    entry_id,
    event_type,
    context_id,
    actor,
    evaluation_profile,
    policy_id,
    policy_version,
    result,
    evaluated_state_revision,
    payload,
    provenance,
    occurred_at,
    recorded_at
)

SELECT

    e.id,

    'structural_validation'::validation_event_type,

    e.applicability -> 'context_refs' ->> 0,

    'seed-structural-validator',

    'empirical-default-v0.1',

    'VGS-DEFAULT-001',

    '0.1.0',

    'pass'::validation_result,

    e.state_revision,

    '{
        "outcome_basis": "simulation",
        "validation_scope": "structural-fixture",
        "experimental": true,
        "limitations": [
            "Structural validation does not establish truth"
        ]
    }'::JSONB,

    '{
        "evaluation_method": "reference structural fixture",
        "independence_established": false
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP

FROM sie_entry e;


-- ============================================================
-- 10. CANDIDATE ADMISSION
--
-- Finalize content through metabolism events.
--
-- Keep A005 as draft to test incomplete lifecycle coverage.
-- ============================================================

INSERT INTO sie_metabolism_event (
    entry_id,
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
    policy_id,
    policy_version,
    actor,
    authorization_ref,
    validation_event_ref,
    previous_metadata,
    new_metadata,
    payload,
    occurred_at,
    recorded_at
)

SELECT

    e.id,

    'validation_transition'::metabolism_event_type,

    NULL,

    e.validation_status,

    'candidate'::validation_status,

    e.metabolic_status,

    'dormant'::metabolic_status,

    e.state_revision,

    e.state_revision + 1,

    'candidate_admission',

    'Finalize structurally complete reference fixture.',

    'VGS-DEFAULT-001',

    '0.1.0',

    'seed-maintainer',

    'SEED-AUTH-ADMISSION',

    v.id,

    jsonb_build_object(
        'finalized_at', e.finalized_at
    ),

    jsonb_build_object(
        'finalized_at', CURRENT_TIMESTAMP
    ),

    '{
        "restriction_action": "none",
        "metabolic_function": "assimilation",
        "evaluation_basis": "simulation",
        "experimental": true
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP

FROM sie_entry e

JOIN sie_validation_event v

    ON v.entry_id = e.id

   AND v.event_type = 'structural_validation'

WHERE e.id <>
    '10000000-0000-4000-8000-000000000005';


-- ============================================================
-- 11. ENTER VERIFICATION REVIEW
--
-- Move A001 and A006 into review.
-- ============================================================

INSERT INTO sie_metabolism_event (
    entry_id,
    event_type,
    previous_validation_status,
    new_validation_status,
    previous_metabolic_status,
    new_metabolic_status,
    previous_state_revision,
    new_state_revision,
    trigger,
    reason,
    policy_id,
    policy_version,
    actor,
    authorization_ref,
    previous_metadata,
    new_metadata,
    payload,
    occurred_at,
    recorded_at
)

SELECT

    e.id,

    'validation_transition'::metabolism_event_type,

    e.validation_status,

    'review'::validation_status,

    e.metabolic_status,

    'dormant'::metabolic_status,

    e.state_revision,

    e.state_revision + 1,

    'verification_review',

    'Begin experimental verification review.',

    'VGS-DEFAULT-001',

    '0.1.0',

    'seed-maintainer',

    'SEED-AUTH-REVIEW',

    jsonb_build_object(
        'review_required', e.review_required
    ),

    jsonb_build_object(
        'review_required', TRUE
    ),

    '{
        "restriction_action": "none",
        "priority_class": "P1",
        "experimental": true
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP

FROM sie_entry e

WHERE e.id IN (

    '10000000-0000-4000-8000-000000000001',

    '10000000-0000-4000-8000-000000000006'

);


-- ============================================================
-- 12. SYNTHETIC REPRODUCTION OBSERVATION
--
-- RS = 8 / 10 = 0.8
--
-- The result is synthetic and must not enter the
-- empirical verification population.
-- ============================================================

INSERT INTO sie_validation_event (
    id,
    entry_id,
    event_type,
    context_id,
    actor,
    evaluation_profile,
    policy_id,
    policy_version,
    result,
    valid_trials,
    successful_trials,
    resource_cost,
    cost_unit,
    measurement_type,
    evaluated_state_revision,
    payload,
    provenance,
    occurred_at,
    recorded_at
)
VALUES
(
    '70000000-0000-4000-8000-000000000001',

    '10000000-0000-4000-8000-000000000006',

    'reproduction',

    'CTX-001',

    'seed-reproducer',

    'empirical-default-v0.1',

    'VGS-DEFAULT-001',

    '0.1.0',

    'pass',

    10,

    8,

    100,

    'virtual-rp',

    'simulation',

    2,

    '{
        "outcome_basis": "simulation",
        "trial_protocol": "seed-reproduction-v0.1",
        "success_criteria":
            "Synthetic expected result reproduced",
        "accounting_context": {
            "accounting_profile": "seed-resource-v0.1",
            "task_boundary": "synthetic-reproduction"
        },
        "experimental": true
    }'::JSONB,

    '{
        "evaluation_method": "synthetic trial population",
        "independence_established": false,
        "source_refs": ["SRC-001"]
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP
);


-- ============================================================
-- 13. SYNTHETIC FALSIFICATION OBSERVATION
--
-- FR = 8 / 10 = 0.8
--
-- Two hypothetical challenges did not survive.
-- No confirmed operational critical finding is claimed.
-- ============================================================

INSERT INTO sie_validation_event (
    id,
    entry_id,
    event_type,
    context_id,
    actor,
    evaluation_profile,
    policy_id,
    policy_version,
    result,
    valid_trials,
    successful_trials,
    critical_falsification,
    evaluated_state_revision,
    payload,
    provenance,
    occurred_at,
    recorded_at
)
VALUES
(
    '70000000-0000-4000-8000-000000000002',

    '10000000-0000-4000-8000-000000000006',

    'falsification',

    'CTX-001',

    'seed-challenger',

    'empirical-default-v0.1',

    'VGS-DEFAULT-001',

    '0.1.0',

    'pass',

    10,

    8,

    FALSE,

    2,

    '{
        "outcome_basis": "simulation",
        "challenge_protocol": "seed-falsification-v0.1",
        "interpretation":
            "Synthetic challenge-survival calculation",
        "experimental": true
    }'::JSONB,

    '{
        "evaluation_method": "synthetic challenge population",
        "independence_established": false,
        "source_refs": ["SRC-001"]
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP
);


-- ============================================================
-- 14. EVIDENCE REVIEW
--
-- E0 does not satisfy the empirical evidence requirement.
-- EV remains unknown.
-- ============================================================

INSERT INTO sie_validation_event (
    id,
    entry_id,
    event_type,
    context_id,
    actor,
    evaluation_profile,
    policy_id,
    policy_version,
    result,
    evidence_level,
    evidence_quality,
    evaluated_state_revision,
    payload,
    provenance,
    occurred_at,
    recorded_at
)
VALUES
(
    '70000000-0000-4000-8000-000000000003',

    '10000000-0000-4000-8000-000000000006',

    'evidence_review',

    'CTX-001',

    'seed-evidence-reviewer',

    'empirical-default-v0.1',

    'VGS-DEFAULT-001',

    '0.1.0',

    'fail',

    'E0',

    NULL,

    2,

    '{
        "evidence_profile": "empirical-default-v0.1",
        "evidence_profile_version": "0.1.0",
        "outcome_basis": "simulation",
        "evidence_refs": ["E1"],
        "contradicting_evidence_refs": [],
        "evidence_assessment": {
            "assessment_method":
                "documented-profile-based-review",
            "assessed_claim":
                "Empirical sufficiency of the shared dependency model",
            "dimension_scores": {
                "ER": null,
                "ET": null,
                "EM": null,
                "EI": null,
                "EA": null
            },
            "dimension_justifications": {
                "ER": "Empirical assessment not performed.",
                "ET": "Empirical assessment not performed.",
                "EM": "Empirical assessment not performed.",
                "EI": "Empirical assessment not performed.",
                "EA": "Empirical assessment not performed."
            },
            "classification_justification":
                "Only conceptual fixture material is available.",
            "quality_justification":
                "No resolved empirical EV is available.",
            "sufficiency_result": "fail",
            "sufficiency_justification":
                "The reference empirical evidence minimum is not met."
        },
        "reason_codes": ["EVIDENCE_INSUFFICIENT"],
        "experimental": true
    }'::JSONB,

    '{
        "evaluation_method": "fixture evidence classification",
        "independence_established": false,
        "source_refs": ["SRC-001"]
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP
);


-- ============================================================
-- 15. APPLICABILITY REVIEW
--
-- Context compatibility is deliberately unresolved.
-- ============================================================

INSERT INTO sie_validation_event (
    id,
    entry_id,
    event_type,
    context_id,
    actor,
    evaluation_profile,
    policy_id,
    policy_version,
    result,
    context_compatibility,
    evaluated_state_revision,
    payload,
    provenance,
    occurred_at,
    recorded_at
)
VALUES
(
    '70000000-0000-4000-8000-000000000004',

    '10000000-0000-4000-8000-000000000006',

    'applicability_review',

    'CTX-001',

    'seed-context-reviewer',

    'empirical-default-v0.1',

    'VGS-DEFAULT-001',

    '0.1.0',

    'unknown',

    NULL,

    2,

    '{
        "outcome_basis": "simulation",
        "reason_codes": [
            "CONTEXT_UNKNOWN",
            "DEPENDENCY_UNKNOWN"
        ],
        "experimental": true
    }'::JSONB,

    '{
        "evaluation_method": "unresolved context fixture",
        "independence_established": false
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP
);


-- ============================================================
-- 16. DEFERRED VERIFICATION CERTIFICATE
--
-- A negative or unresolved verification snapshot may be
-- stored without authorizing reasoning reuse.
--
-- All empirical observation counts remain unknown.
-- Synthetic reproduction and falsification counts are
-- not copied into the empirical population.
-- ============================================================

INSERT INTO sie_validation_event (
    id,
    entry_id,
    event_type,
    context_id,
    actor,
    evaluation_profile,
    policy_id,
    policy_version,
    formula_profile,
    formula_version,
    result,
    critical_falsification,
    certificate_id,
    certificate,
    evaluated_state_revision,
    payload,
    provenance,
    occurred_at,
    recorded_at
)

SELECT

    '70000000-0000-4000-8000-000000000005'::UUID,

    e.id,

    'verification_decision'::validation_event_type,

    'CTX-001',

    'seed-gate-engine',

    'empirical-default-v0.1',

    'VGS-DEFAULT-001',

    '0.1.0',

    'vqs-weighted-v0.1',

    '0.1.0',

    'unknown'::validation_result,

    NULL,

    'VGS-SEED-CERT-001',

    jsonb_build_object(

        'certificate_id', 'VGS-SEED-CERT-001',

        'protocol', 'VGS',

        'protocol_version', '0.1.0',

        'asset_id', e.asset_id,

        'record_id', e.id,

        'asset_version', e.version,

        'evaluation_mode', 'standard',

        'evaluation_basis', 'simulation',

        'evaluation_profile', 'empirical-default-v0.1',

        'formula_profile', 'vqs-weighted-v0.1',

        'formula_version', '0.1.0',

        'evidence_profile', 'empirical-default-v0.1',

        'evidence_profile_version', '0.1.0',

        'policy_id', 'VGS-DEFAULT-001',

        'policy_version', '0.1.0',

        'context_id', 'CTX-001',

        'validation_status', e.validation_status,

        'metabolic_status', e.metabolic_status,

        'evaluated_state_revision', e.state_revision,

        'hard_gates',

        '{
            "structural_integrity": "pass",
            "mandatory_assumptions": "unknown",
            "required_dependencies": "unknown",
            "reuse_permission": "fail",
            "required_evidence": "fail",
            "required_observations": "unknown",
            "blocking_restriction": "pass",
            "critical_falsification": null,
            "mandatory_review_pending": true
        }'::JSONB,

        'scores',

        '{
            "reproducibility": null,
            "falsification_resistance": null,
            "evidence_quality": null,
            "usage_reliability": null,
            "verification_quality_score": null,
            "context_compatibility": null,
            "current_validity_score": null,
            "bootstrap_verification_quality_score": null,
            "bootstrap_current_validity_score": null
        }'::JSONB,

        'observations',

        '{
            "reproduction_trials": null,
            "successful_reproductions": null,
            "falsification_trials": null,
            "survived_falsification_trials": null,
            "successful_usage": null,
            "failed_usage": null,
            "unknown_usage": null,
            "rejected_usage": null
        }'::JSONB,

        'applicability',

        jsonb_build_object(
            'domain',
            'distributed-ai-architecture',

            'scope',
            'Unresolved empirical applicability',

            'context_id',
            'CTX-001',

            'assumptions',
            '[
                "Mandatory dependencies are declared",
                "Fallback independence requires review"
            ]'::JSONB,

            'assumption_refs',
            '["A1", "A2"]'::JSONB,

            'component_refs',
            '[]'::JSONB,

            'invalidation_conditions',
            e.invalidation_conditions
        ),

        'review',

        jsonb_build_object(
            'last_verified_at', e.last_verified_at,
            'review_due_at', e.review_due_at,
            'review_required', e.review_required
        ),

        'decision',

        '{
            "verification_result": "unknown",
            "status": "rejected",
            "authorized_reuse_mode": "none",
            "scope": "CTX-001",
            "reason_codes": [
                "PERMISSION_DENIED",
                "EVIDENCE_INSUFFICIENT",
                "CONTEXT_UNKNOWN",
                "OBSERVATIONS_INSUFFICIENT",
                "REVIEW_REQUIRED"
            ],
            "recommended_validation_status": "review",
            "recommended_metabolic_status": "dormant"
        }'::JSONB,

        'provenance',

        jsonb_build_object(

            'evaluation_method',
            'Synthetic reference decision with unresolved evidence',

            'evaluators',

            '[
                {
                    "actor_id": "seed-gate-engine",
                    "role": "Gate Engine",
                    "source_type": "hybrid"
                }
            ]'::JSONB,

            'evidence_refs',

            '["E1"]'::JSONB,

            'validation_event_refs',

            '[
                "70000000-0000-4000-8000-000000000003",
                "70000000-0000-4000-8000-000000000004"
            ]'::JSONB,

            'usage_event_refs',

            '[]'::JSONB,

            'observation_population',

            jsonb_build_object(

                'population_id',
                'SEED-UNRESOLVED-POPULATION',

                'window_start',
                CURRENT_TIMESTAMP,

                'window_end',
                CURRENT_TIMESTAMP,

                'basis',
                'simulation',

                'included_reuse_modes',
                '["normal", "evaluation"]'::JSONB,

                'included_reuse_types',
                '["full"]'::JSONB,

                'independence_established',
                FALSE,

                'exclusions',

                '[
                    "Synthetic trials excluded from empirical scores",
                    "Empirical usage history not established"
                ]'::JSONB

            ),

            'limitations',

            '[
                "All referenced material is synthetic",
                "Empirical evidence sufficiency is unresolved",
                "Normal reuse permission is absent",
                "This certificate does not authorize execution"
            ]'::JSONB

        ),

        'evaluated_at', CURRENT_TIMESTAMP,

        'issued_at', CURRENT_TIMESTAMP,

        'experimental', TRUE

    ),

    e.state_revision,

    '{
        "outcome_basis": "simulation",
        "evaluation_mode": "standard",
        "reason_codes": [
            "PERMISSION_DENIED",
            "EVIDENCE_INSUFFICIENT",
            "CONTEXT_UNKNOWN"
        ],
        "experimental": true
    }'::JSONB,

    '{
        "evaluation_method": "synthetic gate decision",
        "independence_established": false
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP

FROM sie_entry e

WHERE e.id =
    '10000000-0000-4000-8000-000000000006';


-- ============================================================
-- 17. REJECTED REUSE REQUEST
--
-- Rejected requests must not contribute to UR.
-- Decision overhead may still be recorded.
-- ============================================================

INSERT INTO sie_usage (
    id,
    entry_id,
    context_id,
    actor,
    reuse_mode,
    reuse_type,
    outcome,
    component_refs,
    decision_reason,
    certificate_ref,
    policy_id,
    policy_version,
    decision_state_revision,
    baseline_cost,
    actual_cost,
    cost_unit,
    measurement_type,
    accounting_context,
    outcome_basis,
    request_id,
    metadata,
    decided_at,
    occurred_at,
    recorded_at
)
VALUES
(
    '40000000-0000-4000-8000-000000000001',

    '10000000-0000-4000-8000-000000000006',

    'CTX-001',

    'seed-consumer',

    'normal',

    'rejected',

    'unknown',

    '[]'::JSONB,

    'Normal reuse permission is absent and empirical
     verification remains unresolved.',

    'VGS-SEED-CERT-001',

    'VGS-DEFAULT-001',

    '0.1.0',

    2,

    NULL,

    5,

    'virtual-rp',

    'simulation',

    '{
        "accounting_profile": "seed-resource-v0.1",
        "task_boundary": "reuse-decision-only",
        "baseline_method": null,
        "quality_comparison": "not-applicable",
        "included_costs": ["decision-evaluation"]
    }'::JSONB,

    'simulation',

    '50000000-0000-4000-8000-000000000001',

    '{
        "decision_status": "rejected",
        "reason_codes": [
            "PERMISSION_DENIED",
            "NOT_ACTIVE",
            "EVIDENCE_INSUFFICIENT"
        ],
        "experimental": true
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP
);


-- ============================================================
-- 18. DEFERRED EVALUATION REQUEST
--
-- Deferred is represented as rejected / unknown with
-- a distinct decision_status.
-- ============================================================

INSERT INTO sie_usage (
    id,
    entry_id,
    context_id,
    actor,
    reuse_mode,
    reuse_type,
    outcome,
    component_refs,
    decision_reason,
    certificate_ref,
    policy_id,
    policy_version,
    decision_state_revision,
    outcome_basis,
    request_id,
    metadata,
    decided_at,
    occurred_at,
    recorded_at
)
VALUES
(
    '40000000-0000-4000-8000-000000000002',

    '10000000-0000-4000-8000-000000000006',

    'CTX-001',

    'seed-consumer',

    'evaluation',

    'rejected',

    'unknown',

    '[]'::JSONB,

    'Controlled evaluation is deferred until evidence and
     mandatory dependency conditions are resolved.',

    'VGS-SEED-CERT-001',

    'VGS-DEFAULT-001',

    '0.1.0',

    2,

    'simulation',

    '50000000-0000-4000-8000-000000000002',

    '{
        "decision_status": "deferred",
        "reason_codes": [
            "EVIDENCE_INSUFFICIENT",
            "DEPENDENCY_UNKNOWN",
            "CONTEXT_UNKNOWN"
        ],
        "experimental": true
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP
);


-- ============================================================
-- 19. REASONING METABOLISM
--
-- A001 enters stale state pending further review.
--
-- Stale is not equivalent to scientific falsity.
-- ============================================================

INSERT INTO sie_metabolism_event (
    id,
    entry_id,
    event_type,
    previous_validation_status,
    new_validation_status,
    previous_metabolic_status,
    new_metabolic_status,
    previous_state_revision,
    new_state_revision,
    trigger,
    reason,
    policy_id,
    policy_version,
    actor,
    authorization_ref,
    previous_metadata,
    new_metadata,
    payload,
    occurred_at,
    recorded_at
)
VALUES
(
    '60000000-0000-4000-8000-000000000001',

    '10000000-0000-4000-8000-000000000001',

    'review_request',

    'review',

    'review',

    'dormant',

    'stale',

    2,

    3,

    'reference_model_review',

    'The original conceptual model requires additional
     applicability assessment.',

    'VGS-DEFAULT-001',

    '0.1.0',

    'seed-maintainer',

    'SEED-AUTH-STALE',

    '{"review_required": true}'::JSONB,

    '{"review_required": true}'::JSONB,

    '{
        "restriction_action": "none",
        "metabolic_function": "selection",
        "priority_class": "P1",
        "evaluation_basis": "simulation",
        "experimental": true
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP
);


-- ============================================================
-- 20. SCOPED PRECAUTIONARY RESTRICTION
--
-- Protect one context without asserting a confirmed
-- critical falsification.
--
-- No synthetic critical finding is promoted to an
-- empirical operational finding.
-- ============================================================

INSERT INTO sie_metabolism_event (
    id,
    entry_id,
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
    policy_id,
    policy_version,
    actor,
    authorization_ref,
    previous_metadata,
    new_metadata,
    payload,
    occurred_at,
    recorded_at
)
VALUES
(
    '60000000-0000-4000-8000-000000000002',

    '10000000-0000-4000-8000-000000000006',

    'review_request',

    'CTX-002',

    'review',

    'review',

    'dormant',

    'dormant',

    2,

    3,

    'context_applicability_unknown',

    'Prevent reuse in an unresolved alternative context.',

    'VGS-DEFAULT-001',

    '0.1.0',

    'seed-maintainer',

    'SEED-AUTH-PRECAUTION',

    '{}'::JSONB,

    '{}'::JSONB,

    '{
        "restriction_action": "block",
        "restriction_id": "RST-SEED-001",
        "scope": {
            "scope_type": "context",
            "context_id": "CTX-002",
            "component_refs": [],
            "description": "Unresolved alternative context"
        },
        "critical_falsification": false,
        "metabolic_function": "selection",
        "priority_class": "P1",
        "evaluation_basis": "simulation",
        "experimental": true
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP
);


-- ============================================================
-- 21. HISTORICAL FAILURE ASSET ARCHIVAL
--
-- Archival preserves the failure record.
-- It does not assert that the warning is false.
-- ============================================================

INSERT INTO sie_metabolism_event (
    id,
    entry_id,
    event_type,
    previous_validation_status,
    new_validation_status,
    previous_metabolic_status,
    new_metabolic_status,
    previous_state_revision,
    new_state_revision,
    trigger,
    reason,
    policy_id,
    policy_version,
    actor,
    authorization_ref,
    payload,
    occurred_at,
    recorded_at
)
VALUES
(
    '60000000-0000-4000-8000-000000000003',

    '10000000-0000-4000-8000-000000000003',

    'archival',

    'candidate',

    'candidate',

    'dormant',

    'archived',

    1,

    2,

    'archival_request',

    'Preserve the hypothetical failure case as
     historical reference material.',

    'VGS-DEFAULT-001',

    '0.1.0',

    'seed-maintainer',

    'SEED-AUTH-ARCHIVAL',

    '{
        "restriction_action": "none",
        "metabolic_function": "selection",
        "priority_class": "P2",
        "experimental": true
    }'::JSONB,

    CURRENT_TIMESTAMP,

    CURRENT_TIMESTAMP
);


-- ============================================================
-- 22. FORCE DEFERRED CONSTRAINT VALIDATION
--
-- Resolve transaction-level integrity constraints
-- before the fixture assertions.
-- ============================================================

SET CONSTRAINTS ALL IMMEDIATE;


-- ============================================================
-- 23. SEED ASSERTIONS
--
-- Fail installation if reference expectations are not met.
-- ============================================================

DO $$
DECLARE
    v_count BIGINT;
    v_ratio NUMERIC;
BEGIN

    -- Six records, five logical assets.

    SELECT COUNT(*)
    INTO v_count
    FROM sie_entry;

    PERFORM ras_assert(
        v_count = 6,
        'SEED_ENTRY_COUNT_MISMATCH',
        'Expected exactly six reasoning records.'
    );


    SELECT COUNT(DISTINCT asset_id)
    INTO v_count
    FROM sie_entry;

    PERFORM ras_assert(
        v_count = 5,
        'SEED_LOGICAL_ASSET_COUNT_MISMATCH',
        'Expected exactly five logical assets.'
    );


    -- Latest-version resolution.

    SELECT COUNT(*)
    INTO v_count
    FROM v_latest_entry;

    PERFORM ras_assert(
        v_count = 5,
        'SEED_LATEST_VIEW_MISMATCH',
        'Latest view must return one record per logical asset.'
    );


    PERFORM ras_assert(

        EXISTS (

            SELECT 1
            FROM v_latest_entry

            WHERE asset_id =
                '20000000-0000-4000-8000-000000000001'

              AND record_id =
                '10000000-0000-4000-8000-000000000006'

              AND version = 2

        ),

        'SEED_VERSION_RESOLUTION_FAILED',

        'Expected shared dependency version 2.'

    );


    -- Five asset classifications.

    SELECT COUNT(DISTINCT type)
    INTO v_count
    FROM sie_entry;

    PERFORM ras_assert(
        v_count = 5,
        'SEED_ASSET_TYPE_COVERAGE_FAILED',
        'Expected all five asset types.'
    );


    -- No synthetic fixture may become operationally active.

    SELECT COUNT(*)
    INTO v_count
    FROM sie_entry
    WHERE metabolic_status = 'active';

    PERFORM ras_assert(
        v_count = 0,
        'SEED_UNAUTHORIZED_ACTIVATION',
        'Synthetic fixtures must not become active.'
    );


    SELECT COUNT(*)
    INTO v_count
    FROM v_active_entry;

    PERFORM ras_assert(
        v_count = 0,
        'SEED_ACTIVE_DISCOVERY_FAILED',
        'No synthetic fixture should be an active candidate.'
    );


    -- No successful empirical verification.

    SELECT COUNT(*)
    INTO v_count
    FROM sie_entry
    WHERE validation_status = 'verified';

    PERFORM ras_assert(
        v_count = 0,
        'SEED_UNAUTHORIZED_VERIFICATION',
        'Synthetic fixtures must not become empirically verified.'
    );


    -- Version 1 enters stale state.

    PERFORM ras_assert(

        EXISTS (

            SELECT 1
            FROM sie_entry

            WHERE id =
                '10000000-0000-4000-8000-000000000001'

              AND validation_status = 'review'

              AND metabolic_status = 'stale'

              AND state_revision = 3

        ),

        'SEED_STALE_STATE_FAILED',

        'Expected version 1 review/stale/revision 3.'

    );


    -- Failure asset remains archived.

    PERFORM ras_assert(

        EXISTS (

            SELECT 1
            FROM sie_entry

            WHERE id =
                '10000000-0000-4000-8000-000000000003'

              AND type = 'failure'

              AND metabolic_status = 'archived'

        ),

        'SEED_ARCHIVAL_FAILED',

        'The hypothetical failure record must be preserved.'

    );


    -- Version 2 restriction remains context-specific.

    PERFORM ras_assert(

        ras_has_blocking_restriction(

            '10000000-0000-4000-8000-000000000006',

            'CTX-002',

            '[]'::JSONB

        ),

        'SEED_CONTEXT_RESTRICTION_FAILED',

        'CTX-002 must remain blocked.'

    );


    PERFORM ras_assert(

        NOT ras_has_blocking_restriction(

            '10000000-0000-4000-8000-000000000006',

            'CTX-001',

            '[]'::JSONB

        ),

        'SEED_RESTRICTION_SCOPE_LEAK',

        'CTX-002 restriction must not become asset-wide.'

    );


    -- Dependency method is not verified or active.

    PERFORM ras_assert(

        NOT ras_dependencies_ready(

            '10000000-0000-4000-8000-000000000006',

            'CTX-001',

            statement_timestamp()

        ),

        'SEED_DEPENDENCY_PREFILTER_FAILED',

        'The mandatory dependency is not ready.'

    );


    -- Synthetic reproduction arithmetic.

    SELECT event_reproducibility_ratio

    INTO v_ratio

    FROM v_verification_history

    WHERE event_id =
        '70000000-0000-4000-8000-000000000001';

    PERFORM ras_assert(
        v_ratio = 0.8,
        'SEED_RS_ARITHMETIC_FAILED',
        'Expected synthetic reproduction ratio 0.8.'
    );


    -- Synthetic falsification arithmetic.

    SELECT event_falsification_resistance_ratio

    INTO v_ratio

    FROM v_verification_history

    WHERE event_id =
        '70000000-0000-4000-8000-000000000002';

    PERFORM ras_assert(
        v_ratio = 0.8,
        'SEED_FR_ARITHMETIC_FAILED',
        'Expected synthetic falsification ratio 0.8.'
    );


    -- Rejected or deferred requests do not establish UR.

    PERFORM ras_assert(

        NOT EXISTS (

            SELECT 1

            FROM v_usage_summary

            WHERE usage_reliability_candidate
                IS NOT NULL

        ),

        'SEED_UR_CONTAMINATION',

        'Rejected or deferred requests cannot produce UR.'

    );


    -- Synthetic records must not enter empirical population.

    PERFORM ras_assert(

        NOT EXISTS (

            SELECT 1

            FROM v_usage_summary

            WHERE default_empirical_population_candidate

        ),

        'SEED_EMPIRICAL_POPULATION_CONTAMINATION',

        'Synthetic usage must remain outside empirical UR.'

    );


    -- Decision overhead is not successful reuse savings.

    PERFORM ras_assert(

        NOT EXISTS (

            SELECT 1

            FROM v_resource_savings

            WHERE successful_reuse_savings_candidate
                IS NOT NULL

        ),

        'SEED_FALSE_RESOURCE_SAVINGS',

        'Rejected decisions must not establish reuse savings.'

    );


    -- Incomplete accounting must preserve unknown NRB.

    PERFORM ras_assert(

        NOT EXISTS (

            SELECT 1

            FROM v_resource_savings

            WHERE net_resource_benefit IS NOT NULL

        ),

        'SEED_FALSE_NET_RESOURCE_BENEFIT',

        'Incomplete accounting cannot establish NRB.'

    );


    -- One non-authorizing certificate.

    SELECT COUNT(*)

    INTO v_count

    FROM sie_validation_event

    WHERE certificate_id IS NOT NULL;

    PERFORM ras_assert(
        v_count = 1,
        'SEED_CERTIFICATE_COUNT_MISMATCH',
        'Expected one reference certificate.'
    );


    PERFORM ras_assert(

        EXISTS (

            SELECT 1

            FROM sie_validation_event

            WHERE certificate_id = 'VGS-SEED-CERT-001'

              AND certificate ->> 'evaluation_basis'
                  = 'simulation'

              AND certificate
                    -> 'decision'
                    ->> 'authorized_reuse_mode'
                  = 'none'

        ),

        'SEED_CERTIFICATE_AUTHORITY_FAILED',

        'Reference certificate must not authorize reuse.'

    );


    -- Historical revisions must match current projections.

    PERFORM ras_assert(

        NOT EXISTS (

            SELECT 1

            FROM sie_entry e

            WHERE e.state_revision <>

                COALESCE(

                    (
                        SELECT MAX(m.new_state_revision)

                        FROM sie_metabolism_event m

                        WHERE m.entry_id = e.id
                    ),

                    0

                )

        ),

        'SEED_REVISION_MISMATCH',

        'Operational projections must match event history.'

    );


    RAISE NOTICE
        'RAS reference seed assertions passed.';

END;
$$;


-- ============================================================
-- 24. COMMIT REFERENCE DATA
-- ============================================================

COMMIT;


-- ============================================================
-- 25. UPDATE PLANNER STATISTICS
-- ============================================================

ANALYZE sie_entry;
ANALYZE sie_source;
ANALYZE sie_assumption;
ANALYZE sie_evidence;
ANALYZE sie_reasoning_step;
ANALYZE sie_entry_link;
ANALYZE sie_tag;
ANALYZE sie_entry_tag;
ANALYZE sie_validation_event;
ANALYZE sie_usage;
ANALYZE sie_metabolism_event;


-- ============================================================
-- 26. INSTALLATION REPORT
-- ============================================================

SELECT
    'reasoning_records' AS metric,
    COUNT(*) AS value
FROM sie_entry

UNION ALL

SELECT
    'logical_assets',
    COUNT(DISTINCT asset_id)
FROM sie_entry

UNION ALL

SELECT
    'reasoning_steps',
    COUNT(*)
FROM sie_reasoning_step

UNION ALL

SELECT
    'dependency_and_lineage_links',
    COUNT(*)
FROM sie_entry_link

UNION ALL

SELECT
    'validation_events',
    COUNT(*)
FROM sie_validation_event

UNION ALL

SELECT
    'verification_certificates',
    COUNT(*)
FROM sie_validation_event
WHERE certificate_id IS NOT NULL

UNION ALL

SELECT
    'usage_events',
    COUNT(*)
FROM sie_usage

UNION ALL

SELECT
    'metabolism_events',
    COUNT(*)
FROM sie_metabolism_event

UNION ALL

SELECT
    'active_records',
    COUNT(*)
FROM sie_entry
WHERE metabolic_status = 'active'

UNION ALL

SELECT
    'open_restrictions',
    COUNT(*)
FROM sie_entry e
CROSS JOIN LATERAL
    ras_open_restrictions(e.id);


-- ============================================================
-- 27. FINAL ASSET STATE REPORT
-- ============================================================

SELECT

    id AS record_id,

    title,

    version,

    type,

    validation_status,

    metabolic_status,

    state_revision

FROM sie_entry

ORDER BY id;


-- ============================================================
-- END OF REFERENCE SEED DATA
--
-- All fixtures are experimental.
-- No empirical verification is established.
-- No operational execution is authorized.
-- ============================================================
