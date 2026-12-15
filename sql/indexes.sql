
-- ============================================================
-- Reasoning Asset Store (RAS)
-- Index Architecture v0.1.0
--
-- Organization: Kazene Research Institute
-- Target: PostgreSQL 15+
-- Status: Experimental
--
-- Prerequisites:
--   1. sql/schema.sql
--   2. sql/constraints.sql
--
-- Design principles:
--   - Exact-version resolution
--   - Efficient reasoning discovery
--   - Context-aware observation retrieval
--   - Bounded dependency exploration
--   - Efficient restriction resolution
--   - Resource-aware maintenance
--   - Avoid redundant indexes
--
-- Intended for initial installation.
-- Not an online production migration script.
-- ============================================================

BEGIN;

-- ============================================================
-- 1. SEARCH EXTENSION
--
-- Trigram-based substring and similarity search.
-- Supports supplementary Japanese text discovery.
-- Does not provide Japanese morphological analysis.
-- ============================================================

CREATE EXTENSION IF NOT EXISTS pg_trgm;


-- ============================================================
-- 2. ASSET DISCOVERY
-- ============================================================

-- Full-text search using the generated search projection.

CREATE INDEX idx_ras_entry_search_vector
ON sie_entry
USING GIN (search_vector);


-- Title substring and similarity search.

CREATE INDEX idx_ras_entry_title_trgm
ON sie_entry
USING GIN (
    (title::TEXT) gin_trgm_ops
);


-- Problem statement substring search.

CREATE INDEX idx_ras_entry_problem_trgm
ON sie_entry
USING GIN (
    problem_statement gin_trgm_ops
);


-- Summary substring search.

CREATE INDEX idx_ras_entry_summary_trgm
ON sie_entry
USING GIN (
    summary gin_trgm_ops
);


-- Filter by asset category and operational state.

CREATE INDEX idx_ras_entry_type_state
ON sie_entry (
    type,
    validation_status,
    metabolic_status
);


-- Creation timeline.

CREATE INDEX idx_ras_entry_created_at
ON sie_entry (
    created_at DESC,
    id
);


-- Recently updated reasoning assets.

CREATE INDEX idx_ras_entry_updated_at
ON sie_entry (
    updated_at DESC,
    id
);


-- ============================================================
-- 3. ASSET VERSION RESOLUTION
--
-- UNIQUE (asset_id, version) already exists in schema.sql.
--
-- PostgreSQL can scan that B-tree index backwards for
-- version resolution within one logical asset.
--
-- Do not duplicate the existing unique index.
-- ============================================================


-- ============================================================
-- 4. OPERATIONAL DISCOVERY
--
-- Partial indexes accelerate candidate discovery.
--
-- IMPORTANT:
-- Inclusion in these indexes does not establish current
-- operational eligibility.
-- ============================================================

CREATE INDEX idx_ras_entry_active_candidates
ON sie_entry (
    type,
    review_due_at,
    id
)
WHERE validation_status = 'verified'
  AND metabolic_status = 'active'
  AND review_required = FALSE
  AND permissions -> 'normal_reuse' = 'true'::JSONB;


CREATE INDEX idx_ras_entry_evaluation_candidates
ON sie_entry (
    type,
    review_due_at,
    id
)
WHERE validation_status = 'verified'
  AND metabolic_status IN ('dormant', 'active')
  AND review_required = FALSE
  AND permissions -> 'evaluation_reuse' = 'true'::JSONB;


-- Domain-specific reasoning discovery.

CREATE INDEX idx_ras_entry_applicability_domain
ON sie_entry (
    (applicability ->> 'domain'),
    type
)
WHERE applicability IS NOT NULL;


-- Flexible JSON containment queries.

CREATE INDEX idx_ras_entry_applicability_gin
ON sie_entry
USING GIN (
    applicability jsonb_path_ops
);


-- ============================================================
-- 5. REVIEW AND MAINTENANCE QUEUE
--
-- Do not use CURRENT_TIMESTAMP or now() in a partial-index
-- predicate. Review deadlines must be evaluated at query time.
-- ============================================================

-- Deadline-driven review.

CREATE INDEX idx_ras_entry_review_deadline
ON sie_entry (
    review_due_at,
    id
)
WHERE review_due_at IS NOT NULL
  AND metabolic_status NOT IN (
      'archived',
      'obsolete'
  );


-- Explicit mandatory review requests.

CREATE INDEX idx_ras_entry_review_required
ON sie_entry (
    updated_at,
    id
)
WHERE review_required = TRUE;


-- Candidate and review processing.

CREATE INDEX idx_ras_entry_pending_verification
ON sie_entry (
    updated_at,
    id
)
WHERE validation_status IN (
    'candidate',
    'review'
);


-- Stale reasoning assets.

CREATE INDEX idx_ras_entry_stale
ON sie_entry (
    updated_at,
    id
)
WHERE metabolic_status = 'stale';


-- Archived or deprecated assets available for review.

CREATE INDEX idx_ras_entry_reactivation_candidates
ON sie_entry (
    metabolic_status,
    updated_at,
    id
)
WHERE metabolic_status IN (
    'deprecated',
    'archived',
    'obsolete'
);


-- Fallback timestamp for never-used assets.

CREATE INDEX idx_ras_entry_inactivity_reference
ON sie_entry (
    (COALESCE(finalized_at, created_at)),
    id
)
WHERE metabolic_status NOT IN (
    'archived',
    'obsolete'
);


-- ============================================================
-- 6. SOURCE AND PROVENANCE
--
-- UNIQUE (entry_id, source_id) already supports local
-- source resolution.
-- ============================================================

-- Source URI lookup.
-- URI equality does not establish evidence independence.

CREATE INDEX idx_ras_source_uri
ON sie_source (uri)
WHERE uri IS NOT NULL;


-- Source classification within reasoning records.

CREATE INDEX idx_ras_source_entry_type
ON sie_source (
    entry_id,
    source_type
);


-- ============================================================
-- 7. ASSUMPTION SEARCH
--
-- Existing UNIQUE (entry_id, assumption_id) supports local
-- assumption references.
-- ============================================================

CREATE INDEX idx_ras_assumption_mandatory
ON sie_assumption (
    entry_id,
    assumption_id
)
WHERE mandatory = TRUE;


-- ============================================================
-- 8. EVIDENCE SEARCH
-- ============================================================

-- Evidence classification.

CREATE INDEX idx_ras_evidence_entry_level
ON sie_evidence (
    entry_id,
    level
);


-- Supporting and contradicting evidence.

CREATE INDEX idx_ras_evidence_entry_relation
ON sie_evidence (
    entry_id,
    relation
);


-- Direct counterevidence discovery.

CREATE INDEX idx_ras_evidence_counterevidence
ON sie_evidence (
    entry_id,
    evidence_id
)
WHERE relation = 'contradicts';


-- Referencing-side index for the composite source FK.

CREATE INDEX idx_ras_evidence_source_ref
ON sie_evidence (
    entry_id,
    source_ref
)
WHERE source_ref IS NOT NULL;


-- ============================================================
-- 9. REASONING COMPONENT SEARCH
--
-- UNIQUE (entry_id, step_no) already supports ordered
-- reasoning-step reconstruction.
-- ============================================================

CREATE INDEX idx_ras_step_assumption_refs
ON sie_reasoning_step
USING GIN (
    assumption_refs jsonb_path_ops
);


CREATE INDEX idx_ras_step_evidence_refs
ON sie_reasoning_step
USING GIN (
    evidence_refs jsonb_path_ops
);


-- ============================================================
-- 10. DEPENDENCY AND DERIVATION GRAPH
--
-- Existing UNIQUE (
--     source_entry_id,
--     target_entry_id,
--     relation
-- )
-- supports general outgoing edge discovery.
-- ============================================================

-- Reverse graph traversal.

CREATE INDEX idx_ras_link_target_relation
ON sie_entry_link (
    target_entry_id,
    relation,
    source_entry_id
);


-- Combined dependency and derivation cycle checks.

CREATE INDEX idx_ras_link_acyclic_forward
ON sie_entry_link (
    source_entry_id,
    target_entry_id
)
WHERE relation IN (
    'depends_on',
    'derived_from'
);


-- Forward mandatory dependency traversal.

CREATE INDEX idx_ras_link_dependency_forward
ON sie_entry_link (
    source_entry_id,
    target_entry_id
)
WHERE relation = 'depends_on';


-- Reverse mandatory dependency traversal.
-- Used when a dependency is invalidated.

CREATE INDEX idx_ras_link_dependency_reverse
ON sie_entry_link (
    target_entry_id,
    source_entry_id
)
WHERE relation = 'depends_on';


-- Derivation history.

CREATE INDEX idx_ras_link_derivation
ON sie_entry_link (
    source_entry_id,
    target_entry_id
)
WHERE relation = 'derived_from';


-- ============================================================
-- 11. TAG SEARCH
--
-- Existing UNIQUE sie_tag(name) supports exact name lookup.
-- Existing PRIMARY KEY (entry_id, tag_id) supports forward
-- asset-to-tag resolution.
-- ============================================================

-- Reverse tag-to-asset resolution.

CREATE INDEX idx_ras_entry_tag_reverse
ON sie_entry_tag (
    tag_id,
    entry_id
);


-- ============================================================
-- 12. VALIDATION EVENT HISTORY
-- ============================================================

-- Validation timeline for one exact reasoning record.

CREATE INDEX idx_ras_validation_entry_time
ON sie_validation_event (
    entry_id,
    recorded_at DESC,
    id
);


-- Context-specific validation observations.

CREATE INDEX idx_ras_validation_entry_context_type
ON sie_validation_event (
    entry_id,
    context_id,
    event_type,
    recorded_at DESC
);


-- Policy-version-specific evaluation.

CREATE INDEX idx_ras_validation_policy
ON sie_validation_event (
    policy_id,
    policy_version,
    recorded_at DESC
);


-- Formula-version-specific evaluation.

CREATE INDEX idx_ras_validation_formula
ON sie_validation_event (
    formula_profile,
    formula_version,
    recorded_at DESC
)
WHERE formula_profile IS NOT NULL;


-- Reproduction and falsification trial aggregation.

CREATE INDEX idx_ras_validation_trials
ON sie_validation_event (
    entry_id,
    context_id,
    event_type,
    evaluation_profile,
    recorded_at DESC
)
INCLUDE (
    valid_trials,
    successful_trials
)
WHERE event_type IN (
    'reproduction',
    'falsification'
)
AND valid_trials IS NOT NULL;


-- Evidence review history.

CREATE INDEX idx_ras_validation_evidence_review
ON sie_validation_event (
    entry_id,
    context_id,
    recorded_at DESC
)
WHERE event_type = 'evidence_review';


-- Context compatibility review history.

CREATE INDEX idx_ras_validation_applicability
ON sie_validation_event (
    entry_id,
    context_id,
    recorded_at DESC
)
WHERE event_type = 'applicability_review';


-- Confirmed critical falsification.

CREATE INDEX idx_ras_validation_critical
ON sie_validation_event (
    entry_id,
    context_id,
    recorded_at DESC
)
WHERE critical_falsification IS TRUE;


-- Correction lineage and current-observation resolution.

CREATE INDEX idx_ras_validation_supersedes
ON sie_validation_event (
    supersedes_event_id
)
WHERE supersedes_event_id IS NOT NULL;


-- ============================================================
-- 13. VERIFICATION CERTIFICATE DISCOVERY
--
-- UNIQUE (certificate_id) already supports certificate lookup.
-- UNIQUE (entry_id, certificate_id) already supports
-- same-record certificate references.
-- ============================================================

CREATE INDEX idx_ras_certificate_context
ON sie_validation_event (
    entry_id,
    context_id,
    recorded_at DESC
)
WHERE event_type = 'verification_decision'
  AND certificate_id IS NOT NULL;


-- Empirical passing certificates.
-- The index does not establish certificate freshness.

CREATE INDEX idx_ras_certificate_empirical_pass
ON sie_validation_event (
    entry_id,
    context_id,
    policy_id,
    policy_version,
    recorded_at DESC
)
WHERE event_type = 'verification_decision'
  AND result = 'pass'
  AND certificate_id IS NOT NULL
  AND certificate ->> 'evaluation_basis' = 'empirical';


-- Standard verification certificates.

CREATE INDEX idx_ras_certificate_standard
ON sie_validation_event (
    entry_id,
    context_id,
    recorded_at DESC
)
WHERE event_type = 'verification_decision'
  AND certificate_id IS NOT NULL
  AND certificate ->> 'evaluation_mode' = 'standard';


-- Bootstrap verification certificates.

CREATE INDEX idx_ras_certificate_bootstrap
ON sie_validation_event (
    entry_id,
    context_id,
    recorded_at DESC
)
WHERE event_type = 'verification_decision'
  AND certificate_id IS NOT NULL
  AND certificate ->> 'evaluation_mode' = 'bootstrap';


-- Historical certificate supersession lookup.
-- Default jsonb_ops supports the JSONB existence operator (?).

CREATE INDEX idx_ras_certificate_supersession
ON sie_validation_event
USING GIN (
    (
        certificate
            -> 'provenance'
            -> 'supersedes_certificate_refs'
    )
);


-- ============================================================
-- 14. REUSE EVENT HISTORY
-- ============================================================

-- Exact-record usage timeline.

CREATE INDEX idx_ras_usage_entry_time
ON sie_usage (
    entry_id,
    recorded_at DESC,
    id
);


-- Context-specific usage.

CREATE INDEX idx_ras_usage_entry_context
ON sie_usage (
    entry_id,
    context_id,
    recorded_at DESC
);


-- Logical reuse request lookup.
-- Multiple events per request remain permitted.

CREATE INDEX idx_ras_usage_request
ON sie_usage (
    request_id
)
WHERE request_id IS NOT NULL;


-- Certificate referencing-side index.

CREATE INDEX idx_ras_usage_certificate
ON sie_usage (
    entry_id,
    certificate_ref
)
WHERE certificate_ref IS NOT NULL;


-- Usage correction lineage.

CREATE INDEX idx_ras_usage_supersedes
ON sie_usage (
    supersedes_event_id
)
WHERE supersedes_event_id IS NOT NULL;


-- Known empirical full-reuse outcomes.
--
-- Supports default-policy UR population queries.
-- Application must still enforce population compatibility,
-- outcome criteria, corrections and observation cutoffs.

CREATE INDEX idx_ras_usage_empirical_outcomes
ON sie_usage (
    entry_id,
    context_id,
    policy_id,
    policy_version,
    reuse_mode,
    recorded_at DESC
)
INCLUDE (outcome)
WHERE reuse_type = 'full'
  AND outcome IN ('success', 'failure')
  AND outcome_basis = 'empirical';


-- Unknown executed outcomes.

CREATE INDEX idx_ras_usage_unknown_outcomes
ON sie_usage (
    entry_id,
    context_id,
    recorded_at DESC
)
WHERE reuse_type IN ('full', 'partial')
  AND outcome = 'unknown';


-- Rejected and deferred request history.

CREATE INDEX idx_ras_usage_rejected
ON sie_usage (
    entry_id,
    context_id,
    recorded_at DESC
)
WHERE reuse_type = 'rejected';


-- Component reuse lookup.

CREATE INDEX idx_ras_usage_components
ON sie_usage
USING GIN (
    component_refs jsonb_path_ops
)
WHERE reuse_type = 'partial';


-- Last executed reuse.
--
-- Used by inactivity analysis.
-- This does not independently establish complete usage history.

CREATE INDEX idx_ras_usage_last_execution
ON sie_usage (
    entry_id,
    occurred_at DESC,
    id
)
WHERE reuse_type IN (
    'full',
    'partial'
)
AND outcome_basis = 'empirical';


-- ============================================================
-- 15. RESOURCE ACCOUNTING
--
-- Measurement classes and resource units must remain separate.
-- These indexes do not establish measurement comparability.
-- ============================================================

-- Comparable resource-accounting candidates.

CREATE INDEX idx_ras_usage_resource_cost
ON sie_usage (
    entry_id,
    cost_unit,
    measurement_type,
    recorded_at DESC
)
INCLUDE (
    baseline_cost,
    actual_cost,
    outcome,
    outcome_basis
)
WHERE baseline_cost IS NOT NULL
  AND actual_cost IS NOT NULL
  AND reuse_type IN ('full', 'partial');


-- Actual cost records, including rejected decision costs.

CREATE INDEX idx_ras_usage_actual_cost
ON sie_usage (
    cost_unit,
    measurement_type,
    recorded_at DESC
)
WHERE actual_cost IS NOT NULL;


-- Verification resource consumption.

CREATE INDEX idx_ras_validation_resource_cost
ON sie_validation_event (
    entry_id,
    cost_unit,
    measurement_type,
    recorded_at DESC
)
INCLUDE (resource_cost)
WHERE resource_cost IS NOT NULL;


-- ============================================================
-- 16. METABOLISM EVENT HISTORY
--
-- UNIQUE (entry_id, new_state_revision) already supports
-- latest-revision lookup and ordered revision reconstruction.
-- ============================================================

-- Event timeline.

CREATE INDEX idx_ras_metabolism_entry_time
ON sie_metabolism_event (
    entry_id,
    recorded_at DESC,
    id
);


-- Event-type retrieval.

CREATE INDEX idx_ras_metabolism_entry_type
ON sie_metabolism_event (
    entry_id,
    event_type,
    new_state_revision DESC
);


-- Context-specific metabolism history.

CREATE INDEX idx_ras_metabolism_entry_context
ON sie_metabolism_event (
    entry_id,
    context_id,
    new_state_revision DESC
);


-- Referencing-side validation event lookup.
-- Supports the deferred critical-protection constraint.

CREATE INDEX idx_ras_metabolism_validation_ref
ON sie_metabolism_event (
    entry_id,
    validation_event_ref
)
WHERE validation_event_ref IS NOT NULL;


-- Review and drift history.

CREATE INDEX idx_ras_metabolism_review_history
ON sie_metabolism_event (
    entry_id,
    recorded_at DESC
)
WHERE event_type IN (
    'review_request',
    'drift_detected',
    'review_update'
);


-- Reactivation history.

CREATE INDEX idx_ras_metabolism_reactivation
ON sie_metabolism_event (
    entry_id,
    recorded_at DESC
)
WHERE event_type IN (
    'reactivation',
    'activation'
);


-- ============================================================
-- 17. SCOPED RESTRICTION RESOLUTION
--
-- Supports ras_open_restrictions() and restriction guards.
--
-- Block and release remain append-only historical events.
-- ============================================================

-- A restriction identity may be created only once per record.

CREATE UNIQUE INDEX uq_ras_metabolism_block_identity
ON sie_metabolism_event (
    entry_id,
    (payload ->> 'restriction_id')
)
WHERE payload ->> 'restriction_action' = 'block';


-- A restriction identity may be released only once per record.

CREATE UNIQUE INDEX uq_ras_metabolism_release_identity
ON sie_metabolism_event (
    entry_id,
    (payload ->> 'restriction_id')
)
WHERE payload ->> 'restriction_action' = 'release';


-- Blocking event discovery.

CREATE INDEX idx_ras_metabolism_blocks
ON sie_metabolism_event (
    entry_id,
    new_state_revision DESC
)
WHERE payload ->> 'restriction_action' = 'block';


-- Scope-specific blocking event discovery.

CREATE INDEX idx_ras_metabolism_block_scope
ON sie_metabolism_event (
    entry_id,
    (payload -> 'scope' ->> 'scope_type'),
    context_id,
    new_state_revision DESC
)
WHERE payload ->> 'restriction_action' = 'block';


-- Component restriction discovery.

CREATE INDEX idx_ras_metabolism_restricted_components
ON sie_metabolism_event
USING GIN (
    (
        payload
            -> 'scope'
            -> 'component_refs'
    ) jsonb_path_ops
)
WHERE payload ->> 'restriction_action' = 'block';


-- Critical protection linkage.

CREATE INDEX idx_ras_metabolism_critical_protection
ON sie_metabolism_event (
    entry_id,
    validation_event_ref
)
WHERE event_type = 'invalidation'
  AND payload ->> 'restriction_action' = 'block'
  AND payload -> 'critical_falsification' = 'true'::JSONB
  AND payload ->> 'priority_class' = 'P0';


-- ============================================================
-- 18. MAINTENANCE PRIORITY HISTORY
--
-- These indexes support event discovery.
-- They do not implement a durable maintenance-task queue.
-- ============================================================

CREATE INDEX idx_ras_metabolism_priority
ON sie_metabolism_event (
    (payload ->> 'priority_class'),
    recorded_at DESC
)
WHERE payload ? 'priority_class';


CREATE INDEX idx_ras_metabolism_function
ON sie_metabolism_event (
    (payload ->> 'metabolic_function'),
    recorded_at DESC
)
WHERE payload ? 'metabolic_function';


-- ============================================================
-- 19. CORRECTION LINEAGE INVARIANTS
--
-- Supplement trigger-based correction validation with
-- declarative unique indexes.
--
-- A linear correction history must not branch.
-- ============================================================

CREATE UNIQUE INDEX uq_ras_validation_single_successor
ON sie_validation_event (
    supersedes_event_id
)
WHERE supersedes_event_id IS NOT NULL;


CREATE UNIQUE INDEX uq_ras_usage_single_successor
ON sie_usage (
    supersedes_event_id
)
WHERE supersedes_event_id IS NOT NULL;


-- ============================================================
-- 20. INDEX DOCUMENTATION
-- ============================================================

COMMENT ON INDEX idx_ras_entry_search_vector IS
    'Full-text discovery of documented reasoning content.';


COMMENT ON INDEX idx_ras_entry_title_trgm IS
    'Supplementary substring and trigram similarity search.';


COMMENT ON INDEX idx_ras_entry_active_candidates IS
    'Local discovery candidates only; not proof of current eligibility.';


COMMENT ON INDEX idx_ras_entry_review_deadline IS
    'Review deadline discovery; current time is evaluated by queries.';


COMMENT ON INDEX idx_ras_link_dependency_forward IS
    'Forward mandatory runtime dependency traversal.';


COMMENT ON INDEX idx_ras_link_dependency_reverse IS
    'Reverse discovery of assets affected by dependency changes.';


COMMENT ON INDEX idx_ras_validation_critical IS
    'Confirmed critical findings requiring scoped protection.';


COMMENT ON INDEX idx_ras_certificate_empirical_pass IS
    'Empirical passing certificate candidates; freshness requires VGS.';


COMMENT ON INDEX idx_ras_usage_empirical_outcomes IS
    'Candidate population for default empirical usage reliability.';


COMMENT ON INDEX idx_ras_usage_last_execution IS
    'Executed empirical reuse timeline for inactivity analysis.';


COMMENT ON INDEX idx_ras_usage_resource_cost IS
    'Resource-accounting candidates grouped by comparable units and measurement class.';


COMMENT ON INDEX uq_ras_metabolism_block_identity IS
    'Prevents reuse of a restriction identity within one exact record.';


COMMENT ON INDEX uq_ras_metabolism_release_identity IS
    'Prevents repeated release of the same restriction identity.';


COMMENT ON INDEX uq_ras_validation_single_successor IS
    'Prevents branching validation-event correction lineage.';


COMMENT ON INDEX uq_ras_usage_single_successor IS
    'Prevents branching usage-event correction lineage.';


COMMIT;


-- ============================================================
-- 21. INITIAL PLANNER STATISTICS
--
-- Update PostgreSQL planner statistics.
-- Run ANALYZE again after bulk fixture or production loading.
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
-- END OF INDEX ARCHITECTURE
-- ============================================================
