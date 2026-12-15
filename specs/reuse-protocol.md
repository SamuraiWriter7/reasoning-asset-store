
# Reasoning Reuse Protocol

## RAS v0.1 — Context-Aware Reasoning Reuse

### Retrieve, Match, Verify, Reuse, and Circulate

---

## 0. Specification Metadata

| Field | Value |
|---|---|
| Specification | Reasoning Reuse Protocol |
| Version | 0.1.0 |
| Status | Experimental Draft |
| Date | 2026-12-15 |
| Parent Specification | RAS v0.1 |
| Related Protocol | Verification Gate Specification (VGS) |
| Persistence | PostgreSQL |
| Representation | JSON |
| Organization | Kazene Research Institute |

This specification inherits the normative terminology
and invariant core defined in:

- `ras-v0.1.md`
- `reasoning-object.md`
- `data-model.md`

---

## 1. Purpose

The Reasoning Reuse Protocol defines the conditions
under which previously recorded reasoning assets
may be applied to new reasoning tasks.

Conventional information retrieval identifies
potentially relevant information.

Reasoning reuse requires additional evaluation.

An existing reasoning structure may be relevant
to a question while remaining unsuitable
for the current operating conditions.

This protocol therefore separates:

- Retrieval
- Context matching
- Verification
- Authorization
- Reuse
- Observation
- Feedback

The objective is to reduce unnecessary repeated
reasoning without sacrificing structural integrity,
applicability, or operational control.

Reasoning reuse is not assumed to be beneficial
under every condition.

---

## 2. Fundamental Principles

### RR-01: Retrieval Is Not Authorization

A retrieved reasoning asset MUST NOT
automatically become eligible for reuse.

### RR-02: Context Before Reuse

Reasoning reuse MUST evaluate
the current task context.

### RR-03: Mandatory Assumptions

All applicable mandatory assumptions
MUST be evaluated before normal reuse.

### RR-04: Verification Before Normal Reuse

Normal reuse MUST satisfy the applicable
VGS activation requirements.

### RR-05: Permission Before Execution

Reasoning reuse MUST respect
declared usage permissions.

### RR-06: Exact Version Association

Every reuse observation MUST identify
the exact reasoning asset version used.

### RR-07: Component-Level Evaluation

Partial reuse MUST evaluate the specific
components selected for reuse.

### RR-08: Conservative Failure

Unknown mandatory conditions MUST result
in blocked or deferred normal reuse.

### RR-09: Resource Comparability

Resource reduction MUST be evaluated
using compatible accounting conditions.

### RR-10: Outcome Preservation

Successful, failed, and unknown outcomes
MUST remain distinguishable.

### RR-11: Feedback Without Overwriting

Reuse observations MUST NOT silently
modify finalized reasoning content.

### RR-12: Historical Integrity

Historical reuse observations MUST remain
associated with their original decisions,
contexts, and asset versions.

---

## 3. Scope

### 3.1 Included

The protocol defines:

- Reuse requests
- Candidate retrieval
- Version selection
- Context representation
- Assumption matching
- Dependency evaluation
- VGS eligibility evaluation
- Full reasoning reuse
- Partial reasoning reuse
- Controlled evaluation reuse
- Reuse rejection
- Reuse deferral
- Decision freshness
- Outcome recording
- Resource measurement
- Reuse reliability evaluation
- Verification feedback
- Metabolism feedback

### 3.2 Excluded

RAS v0.1 does not require:

- Autonomous reasoning execution
- Automatic semantic truth determination
- Automatic proof generation
- Autonomous external tool execution
- Unrestricted reuse of third-party content
- Automatic financial settlement
- Distributed transaction consensus
- Autonomous modification of reasoning assets

The protocol authorizes the use of reasoning
structures within declared boundaries.

It does not independently authorize
external actions or system permissions.

---

## 4. Definitions

### 4.1 Reasoning Reuse

Reasoning reuse is the application of a previously
recorded reasoning structure, or an identified
portion of that structure, to a new reasoning task.

### 4.2 Reuse Request

A reuse request describes the task,
target context, requested asset or component,
permissions, and operational constraints.

### 4.3 Candidate Asset

A candidate asset is a reasoning asset
identified as potentially relevant.

A candidate asset is not necessarily
in the candidate validation state.

### 4.4 Reuse Context

A reuse context represents the conditions
under which reasoning is intended to be applied.

### 4.5 Reuse Decision

A reuse decision represents the result
of evaluating a proposed use of a reasoning asset.

### 4.6 Reuse Observation

A reuse observation records the decision,
execution outcome, and available resource
measurements associated with a reuse attempt.

### 4.7 Reuse Eligibility

Reuse eligibility represents authorization
under the applicable verification policy,
context, permissions, and operational conditions.

Eligibility is not a guarantee of success.

---

## 5. Protocol Architecture

```mermaid
flowchart TD
    Q[Reuse Request] --> S[Search]
    S --> C[Candidate Selection]
    C --> M[Context Matching]
    M --> V[VGS Evaluation]

    V --> H{Mandatory Gates Passed?}

    H -->|No| X[Reject]
    H -->|Unknown| D[Defer]
    H -->|Yes| E{Reuse Eligibility}

    E -->|Eligible| R[Reuse Decision]
    E -->|Not Eligible| X

    R --> F[Full Reuse]
    R --> P[Partial Reuse]

    F --> O[Record Observation]
    P --> O
    X --> O
    D --> O

    O --> A[Resource Accounting]
    O --> G[Verification Feedback]
    G --> T[Metabolism Evaluation]
```

The protocol consists of seven logical phases.

| Phase | Responsibility |
|---|---|
| Search | Identify relevant assets |
| Select | Select candidate versions and components |
| Match | Evaluate contextual compatibility |
| Validate | Evaluate VGS requirements |
| Decide | Determine reuse authorization |
| Record | Preserve decision and outcome |
| Feedback | Return observations to maintenance systems |

An implementation MAY combine phases internally.

It MUST preserve their logical distinctions.

---

## 6. Reuse Request

A reuse request MUST contain sufficient
information to evaluate the proposed use.

The minimum logical request structure is:

```text
Reuse Request
├── request_id
├── question
├── context_id
├── context
├── requested_mode
├── requested_components
├── operational_constraints
├── actor
└── requested_at
```

Example:

```json
{
  "request_id": "50000000-0000-4000-8000-000000000001",
  "question": "How can shared infrastructure dependencies affect systemic failure risk?",
  "context_id": "CTX-001",
  "context": {
    "domain": "distributed-ai-architecture",
    "conditions": [
      "Multiple services share a critical component.",
      "Independent fallback capacity is insufficient."
    ]
  },
  "requested_mode": "normal",
  "requested_components": [],
  "operational_constraints": {
    "max_resource_budget": 100,
    "cost_unit": "virtual-rp",
    "allow_partial_reuse": true
  },
  "actor": "research-agent-001",
  "requested_at": "2026-12-15T01:00:00Z"
}
```

This request is illustrative.

The resource budget uses a synthetic accounting unit.

It does not represent an empirically measured
quantity of computational resources.

### 6.1 Request Identity

A request identifier MUST distinguish
one logical reuse request from another.

A single request MAY produce multiple
candidate evaluations and reuse observations.

Each completed observation MUST receive
its own event identifier.

### 6.2 Request Boundaries

A reuse request MUST NOT grant permissions
that the requesting actor does not possess.

The requested mode does not independently
establish eligibility for that mode.

### 6.3 Request Representation

A separate persistent request table
is not required by RAS v0.1.

Request information MAY be preserved
within the metadata of associated usage events.

---

## 7. Search Phase

Search identifies potentially relevant
reasoning asset records.

The reference implementation supports:

- Title matching
- Tag matching
- Partial text matching
- Full-text search
- Asset type filtering
- Validation status filtering
- Metabolic status filtering
- Relationship-based exploration

Search results MUST contain or resolve to
the exact asset record identifier.

### 7.1 Search Modes

RAS distinguishes two search modes.

| Mode | Purpose |
|---|---|
| operational | Discover candidates for normal reuse |
| historical | Inspect historical or restricted assets |

Operational search SHOULD prioritize
verified and active assets.

Historical search MAY include:

- Draft assets
- Rejected assets
- Dormant assets
- Stale assets
- Deprecated assets
- Archived assets
- Obsolete assets

Historical discovery MUST NOT authorize
normal reasoning reuse.

### 7.2 Search Ranking

Search ranking MAY consider:

- Textual relevance
- Domain compatibility
- Tag compatibility
- Historical evaluation quality
- Recency of applicable verification
- Expected resource benefit

Search ranking MUST NOT override
mandatory reuse restrictions.

Popularity MUST NOT be treated
as proof of reasoning reliability.

### 7.3 Search Output

A search result SHOULD expose:

```text
record_id
asset_id
version
type
title
validation_status
metabolic_status
relevance
```

Search relevance is distinct from
Verification Quality Score and
Current Validity Score.

---

## 8. Version Selection

Multiple reasoning records MAY share
the same logical asset identifier.

The most recent version is not
necessarily the most suitable version.

Version selection MUST consider:

- Current verification status
- Current metabolic status
- Applicable verification certificate
- Target context
- Required dependencies
- Outstanding restrictions
- Usage permissions

Example:

| Version | Validation | Metabolism | Decision |
|---|---|---|---|
| 1 | verified | stale | Reevaluation required |
| 2 | verified | active | Evaluate as candidate |
| 3 | draft | dormant | Normal reuse blocked |

Version 2 may remain the appropriate
reuse candidate even though version 3 exists.

### 8.1 Version Pinning

Once a reasoning version is selected
for a reuse decision, its record_id
MUST remain fixed for that decision.

A newer version MUST NOT silently
replace the selected version.

A version change requires a new
reuse eligibility evaluation.

### 8.2 Historical Association

Reuse observations MUST reference
the actual version used.

They MUST NOT be reassigned to
the latest version during reporting.

---

## 9. Context Representation

A reuse context describes the environment
in which reasoning will be applied.

A context SHOULD include:

```text
context_id
domain
conditions
constraints
available_inputs
dependency_conditions
evaluation_time
```

Context identifiers MUST remain associated
with stable context definitions.

A context identifier MUST NOT silently
acquire a different meaning.

RAS v0.1 does not require a separate
context registry table.

Context definitions MAY be preserved
in validation and usage event metadata.

### 9.1 Context Compatibility

Context compatibility is evaluated
through an explicit evaluation method.

The context compatibility score is:

```math
0 \leq C(t,c) \leq 1
```

A high textual similarity between two
contexts MUST NOT automatically establish
high context compatibility.

Unknown required context information
MUST NOT default to complete compatibility.

### 9.2 Context Boundaries

A reasoning asset MUST NOT be treated
as applicable outside its declared scope.

Applicability scope matching requires
more than keyword similarity.

The MVP MAY use explicit condition matching
and externally supplied evaluations.

Automatic understanding of arbitrary
natural-language context is not required.

---

## 10. Assumption Matching

Every applicable mandatory assumption
MUST be evaluated against the target context.

Supported assumption assessment states are:

| State | Meaning |
|---|---|
| satisfied | Available observations support the condition |
| violated | Available observations contradict the condition |
| unknown | Insufficient information |
| not_applicable | Policy establishes that the condition does not apply |

Example:

```json
{
  "assumption_results": [
    {
      "assumption_id": "A1",
      "result": "satisfied",
      "reason": "The target architecture contains a shared critical dependency."
    },
    {
      "assumption_id": "A2",
      "result": "unknown",
      "reason": "Independent fallback capacity has not been evaluated."
    }
  ]
}
```

This assessment does not authorize
normal reuse because A2 is unresolved.

### 10.1 Mandatory Assumption Rules

For an applicable mandatory assumption:

- satisfied permits continued evaluation.
- violated blocks affected reuse.
- unknown blocks or defers affected reuse.

A mandatory assumption MUST NOT be marked
not_applicable merely to bypass a restriction.

A not_applicable result requires
an explicit policy-supported justification.

### 10.2 Optional Assumptions

Optional assumptions MAY influence
context compatibility or expected utility.

They MUST NOT be silently promoted
to mandatory assumptions without
a declared evaluation rule.

### 10.3 Assumption Matching Is Not Proof

A declared assumption assessment is
an evaluation observation.

Its existence does not independently
establish that the condition is true.

Supporting observations and limitations
SHOULD remain inspectable.

---

## 11. Dependency Evaluation

Reasoning assets MAY depend on
other reasoning asset records.

The `depends_on` relationship identifies
mandatory dependencies in RAS v0.1.

Every applicable mandatory dependency
MUST be evaluated before normal reuse.

Dependency evaluation MUST inspect:

- Dependency identity
- Exact dependency version
- Required applicability
- Verification status
- Current restrictions
- Required permissions
- Relevant review requirements

An invalid or unresolved mandatory dependency
MUST block affected normal reuse.

### 11.1 Transitive Dependencies

Dependency evaluation MUST consider
relevant transitive mandatory dependencies.

Traversal MUST be cycle-safe.

Resource limits MAY restrict
the maximum evaluation depth.

If evaluation terminates before
required dependencies are resolved,
normal reuse MUST remain blocked or deferred.

### 11.2 Derivation Independence

A `derived_from` relationship
describes historical or structural origin.

Derivation alone MUST NOT automatically
be interpreted as a mandatory
runtime dependency.

### 11.3 Dependency Freshness

A dependency MAY become restricted
after an earlier successful evaluation.

Reuse eligibility MUST consider
current dependency restrictions rather
than relying exclusively on an old certificate.

---

## 12. VGS Evaluation

Normal reasoning reuse requires
an applicable VGS decision.

The evaluation MUST consider:

- Structural integrity
- Reproducibility
- Falsification resistance
- Evidence quality
- Usage reliability
- Current context compatibility
- Required observations
- Current review requirements

The reference standard formula is:

```math
VQS = 0.3RS + 0.3FR + 0.2EV + 0.2UR
```

Current validity is:

```math
CVS(t,c)=VQS(t)\times C(t,c)
```

These formulas are experimental
evaluation profiles.

They do not represent probabilities
of reasoning truth.

### 12.1 Mandatory Gates

Normal reuse MUST satisfy
all applicable mandatory gates.

| Gate | Required Result |
|---|---|
| Structural integrity | pass |
| Mandatory assumptions | pass |
| Required dependencies | pass |
| Reuse permission | pass |
| Required evidence | pass |
| Required observations | pass |
| Critical falsification | false |
| Mandatory review pending | false |

A failed or unresolved mandatory gate
MUST NOT be overridden by numerical scores.

### 12.2 Default Numerical Requirements

The initial reference policy defines:

```text
RS >= 0.70
CVS >= 0.75
```

The required evidence profile and
minimum observation counts MUST
also be satisfied.

These thresholds are configurable
experimental defaults.

### 12.3 Certificate Applicability

The verification certificate used
for normal reuse MUST:

- Reference the exact record_id.
- Reference the correct asset version.
- Identify the applied policy.
- Identify its applicability scope.
- Contain the required observations.
- Remain applicable to the current context.
- Not be superseded by an applicable restriction.

A stored certificate is not permanent
authorization for future reuse.

---

## 13. Normal Reuse Eligibility

Let the proposed reuse request be r,
the reasoning asset version be a,
the context be c, and the evaluation time be t.

The conceptual eligibility function is:

```math
Eligible(a,r,c,t)=
V \land M \land H \land P \land Q \land F
```

Where:

| Symbol | Meaning |
|---|---|
| V | Required verification status satisfied |
| M | Required metabolic status satisfied |
| H | All applicable hard gates satisfied |
| P | Requested reuse permissions granted |
| Q | Numerical and observation criteria satisfied |
| F | Decision and dependency information remain current |

Normal reuse is eligible only when
every required condition is satisfied.

The reference normal reuse requirements are:

```text
validation_status = verified

AND

metabolic_status = active

AND

applicable mandatory gates = pass

AND

required observations = sufficient

AND

current validity = sufficient

AND

reuse permissions = granted

AND

mandatory review = resolved

AND

applicable restrictions = none
```

Any unknown mandatory condition
MUST prevent normal authorization.

---

## 14. Reuse Decision Model

RAS distinguishes decision status,
reuse mode, reuse type, and outcome.

These dimensions MUST NOT be conflated.

### 14.1 Decision Status

| Status | Meaning |
|---|---|
| eligible | Proposed use authorized within declared scope |
| rejected | Proposed use not authorized |
| deferred | Additional information or evaluation required |

### 14.2 Reuse Mode

```text
normal
evaluation
```

### 14.3 Reuse Type

```text
full
partial
rejected
```

### 14.4 Reuse Outcome

```text
success
failure
unknown
```

Decision status describes authorization.

Reuse mode describes the operational purpose.

Reuse type describes what was applied
or whether application was blocked.

Outcome describes the observed result.

An eligible decision does not guarantee
a successful outcome.

### 14.5 Deferred Requests

Deferred requests are not authorized
for execution while unresolved.

To preserve compatibility with
the existing reuse_type enumeration,
a completed deferred observation uses:

```text
reuse_type = rejected
outcome = unknown
metadata.decision_status = deferred
```

A deferred request MAY later be
reevaluated as a new decision.

Its original observation MUST remain unchanged.

---

## 15. Full Reasoning Reuse

Full reuse applies the complete declared
reasoning structure of an eligible asset.

Full reuse requires:

- Normal or evaluation mode authorization
- Applicable verification requirements
- Applicable mandatory assumptions
- Required dependencies
- Permission for the requested mode
- No applicable blocking restrictions
- Sufficient operational resources

Example:

```text
Existing asset:

Input
  ↓
Step 1
  ↓
Step 2
  ↓
Step 3
  ↓
Conclusion

New task:

Reuse the complete applicable structure.
```

Full reuse does not mean that
the historical conclusion must be copied
without contextual evaluation.

A reasoning procedure MAY produce
a different result when applied
to different valid inputs.

The resulting conclusion MUST remain
consistent with the actual task conditions.

---

## 16. Partial Reasoning Reuse

Partial reuse applies selected components
of an existing reasoning asset.

A component is identified by:

```text
record_id + step_no
```

Example:

```json
{
  "record_id": "10000000-0000-4000-8000-000000000001",
  "component_refs": [
    {
      "step_no": 1
    },
    {
      "step_no": 3
    }
  ]
}
```

The record identifier fixes
the originating reasoning version.

### 16.1 Component Eligibility

Each selected component MUST be evaluated
against its relevant:

- Inputs
- Assumptions
- Evidence
- Required preceding steps
- Required dependencies
- Applicability scope
- Usage permissions
- Current restrictions

A component MUST NOT be considered
independently reusable merely because
it appears in a verified asset.

### 16.2 Dependency Closure

Selected components MUST preserve
their required reasoning dependencies.

For example:

```text
Step 1 → Step 2 → Step 3
```

Selecting Step 3 alone is insufficient
when Step 3 depends on outputs from
Steps 1 and 2.

The reference representation does not
provide a complete formal graph of
step-level dependencies.

Where component independence or dependency
closure cannot be established, partial
reuse MUST be rejected or deferred.

### 16.3 Partial Reuse Permission

Partial reuse requires:

```text
permissions.partial_reuse = true
```

The permission required for the requested
normal or evaluation mode MUST also be granted.

### 16.4 Restriction Inheritance

Asset-wide restrictions apply to all
components unless an explicit policy
defines and validates an exception.

Component-specific restrictions apply
to the affected components.

An applicable critical falsification
MUST NOT be bypassed through decomposition.

RAS v0.1 does not permit partial reuse
to bypass an inactive asset's mandatory
normal reuse requirements.

An independently valid component MAY be
registered as a new derived reasoning asset
and undergo its own verification.

### 16.5 Partial Reuse Observation

The resulting observation MUST preserve
all reused component references.

Unselected components MUST NOT be
reported as having been reused.

---

## 17. Controlled Evaluation Reuse

New reasoning assets may lack sufficient
usage observations for normal activation.

Controlled evaluation reuse provides
a mechanism for collecting such observations.

This mode is distinct from normal reuse.

### 17.1 Bootstrap Evaluation

The reference bootstrap formula is:

```math
VQS_{bootstrap} =
\frac{0.3RS + 0.3FR + 0.2EV}{0.8}
```

Bootstrap scores MUST be explicitly
identified by their formula profile.

They MUST NOT be presented as
standard VQS values.

### 17.2 Evaluation Conditions

Controlled evaluation reuse requires:

- A finalized reasoning object
- Structural integrity
- Explicit evaluation permission
- A declared evaluation policy
- Defined test conditions
- A defined resource budget
- A defined evaluation scope
- Appropriate safeguards
- Traceable observations

The applicable policy MUST determine
which additional verification conditions
are required.

An evaluation mode MUST NOT bypass
authorization, safety boundaries,
or applicable critical restrictions.

### 17.3 Operational Boundary

Evaluation reuse is intended for controlled
testing, simulation, or research.

Bootstrap eligibility MUST NOT authorize
unrestricted production use.

### 17.4 Evaluation Outcomes

Evaluation reuse outcomes MUST remain
distinguishable from normal reuse outcomes.

They MAY contribute to an activation
evaluation only when explicitly permitted
by the applicable observation profile.

Simulated outcomes MUST NOT be presented
as empirical usage outcomes.

### 17.5 Failure Testing

Research on failed or obsolete reasoning
MAY be performed under a separately
authorized evaluation procedure.

Such inspection or testing MUST NOT
be represented as normal valid reasoning reuse.

---

## 18. Rejected and Deferred Reuse

RAS MUST preserve the distinction
between authorization failure and
reasoning execution failure.

### 18.1 Rejection Conditions

Reuse MAY be rejected because of:

- Invalid asset identity
- Missing permission
- Structural failure
- Mandatory assumption violation
- Invalid dependency
- Insufficient required evidence
- Applicable critical falsification
- Context mismatch
- Metabolic restriction
- Insufficient numerical eligibility

### 18.2 Deferral Conditions

Reuse MAY be deferred because of:

- Unknown mandatory assumptions
- Insufficient observation data
- Pending verification
- Pending dependency evaluation
- Unresolved context comparison
- Insufficient verification resources
- Temporary evaluation process error

### 18.3 Outcome Representation

A rejected or deferred request MUST NOT
be counted as an executed reasoning failure.

The reference representation is:

```json
{
  "reuse_type": "rejected",
  "outcome": "unknown"
}
```

The reason for rejection or deferral
MUST remain traceable.

### 18.4 Reuse Rejection Is Not Asset Invalidation

A reasoning asset may be unsuitable
for one task while remaining valid
for another task.

Context-specific rejection MUST NOT
automatically establish universal invalidity.

---

## 19. Decision Reason Codes

The reference implementation defines
machine-readable reason codes.

| Code | Meaning |
|---|---|
| REUSE_ELIGIBLE | Requested use is eligible |
| ASSET_NOT_FOUND | Referenced asset unavailable |
| STRUCTURE_INVALID | Structural requirements failed |
| NOT_VERIFIED | Required verification unavailable |
| NOT_ACTIVE | Required metabolic status unavailable |
| PERMISSION_DENIED | Requested permission not granted |
| ASSUMPTION_VIOLATED | Mandatory assumption violated |
| ASSUMPTION_UNKNOWN | Mandatory assumption unresolved |
| CONTEXT_MISMATCH | Target context incompatible |
| CONTEXT_UNKNOWN | Required context information missing |
| DEPENDENCY_INVALID | Mandatory dependency invalid |
| DEPENDENCY_UNKNOWN | Mandatory dependency unresolved |
| EVIDENCE_INSUFFICIENT | Required evidence unavailable |
| OBSERVATIONS_INSUFFICIENT | Required observations unavailable |
| CRITICAL_FALSIFICATION | Applicable critical counterevidence |
| REVIEW_REQUIRED | Mandatory reevaluation pending |
| SCORE_BELOW_THRESHOLD | Numerical requirement not satisfied |
| SCORE_UNKNOWN | Required numerical score unavailable |
| CERTIFICATE_INVALID | Certificate unsuitable for decision |
| CERTIFICATE_STALE | Certificate requires current review |
| POLICY_UNRESOLVED | Required policy unavailable |
| COMPONENT_INVALID | Selected component unavailable or unsuitable |
| COMPONENT_DEPENDENCY_UNKNOWN | Component dependencies unresolved |
| RESOURCE_BUDGET_EXHAUSTED | Available resources insufficient |
| STATE_CONFLICT | Operational state changed during evaluation |
| EVALUATION_ERROR | Evaluation process failed |

An implementation MAY return multiple
reason codes for one decision.

Reason codes MUST NOT be interpreted
without their associated decision context.

The reference usage record stores
decision_reason as human-readable text.

Machine-readable codes MAY be preserved
in the event metadata.

---

## 20. Decision Freshness

Reasoning eligibility may change
between search, evaluation, and execution.

RAS MUST evaluate eligibility
at the reuse authorization boundary.

The decision MUST preserve:

```text
record_id
asset_id
asset_version
context_id
certificate_ref
policy_id
policy_version
decision_state_revision
decided_at
```

### 20.1 State Revision

The reference database maintains
a state_revision for operational changes.

A reuse decision MUST identify
the revision observed during authorization.

If the revision changes before execution,
the implementation MUST reevaluate
the relevant eligibility conditions.

### 20.2 Context Changes

A material change to the target context
requires reevaluation even when the
asset's state_revision remains unchanged.

### 20.3 Dependency Changes

A dependency may change independently
of the selected asset.

Decision freshness MUST therefore
consider mandatory dependency conditions
as well as the selected entry's revision.

Dependency evaluation snapshots MAY be
preserved within usage event metadata.

### 20.4 Long-Running Operations

Long-running reuse operations SHOULD
recheck applicable authorization before:

- Consequential external use
- Publication
- Irreversible operations
- Material changes to the task

The reasoning reuse protocol does not
guarantee atomic execution across
external systems.

### 20.5 Historical Decisions

A completed historical observation
MUST preserve the decision that
authorized the original use.

Later invalidation MUST NOT silently
rewrite that historical decision.

---

## 21. Reuse Outcome Model

Reuse outcomes are defined as:

| Outcome | Meaning |
|---|---|
| success | Declared task success criteria satisfied |
| failure | Executed reuse failed its declared criteria |
| unknown | Outcome unavailable or unresolved |

Success criteria MUST be declared
or otherwise traceable.

### 21.1 Successful Reuse

Successful reuse requires an observed
outcome satisfying the applicable
evaluation criteria.

Successful retrieval alone does not
constitute successful reuse.

### 21.2 Failed Reuse

Failed reuse represents an executed
reuse attempt that did not satisfy
its declared criteria.

Failure MAY result from:

- Incorrect reasoning
- Invalid assumptions
- Context mismatch
- Dependency failure
- Implementation failure
- Execution error
- Incomplete inputs

The cause of failure SHOULD be recorded
when it can be established.

An execution error MUST NOT automatically
be treated as a confirmed logical defect
in the reasoning asset.

### 21.3 Unknown Outcome

An unknown outcome MUST remain unknown.

It MUST NOT be counted as a successful
or failed reasoning outcome.

### 21.4 Mixed Outcomes

When several components produce different
results, the observation SHOULD preserve
their individual outcomes.

The aggregate outcome MUST follow
a declared evaluation policy.

An implementation MUST NOT select only
successful components while suppressing
relevant failed components.

---

## 22. Reuse Event Representation

A completed reuse observation MUST
be represented as a machine-readable event.

The logical event includes:

```text
Reuse Event
├── Identity
│   ├── event_id
│   ├── record_id
│   ├── asset_id
│   └── asset_version
├── Context
│   ├── context_id
│   └── actor
├── Reuse
│   ├── reuse_mode
│   ├── reuse_type
│   ├── component_refs
│   └── outcome
├── Authorization
│   ├── decision_reason
│   ├── certificate_ref
│   ├── policy_id
│   ├── policy_version
│   └── decision_state_revision
├── Resource Accounting
│   ├── baseline_cost
│   ├── actual_cost
│   ├── cost_unit
│   ├── measurement_type
│   └── accounting_context
├── Metadata
└── Timestamps
    ├── decided_at
    ├── occurred_at
    └── recorded_at
```

The event_id identifies one completed
observation.

The record_id identifies the exact
reasoning asset version involved.

The asset_id and asset_version fields
MUST match the referenced reasoning record.

---

## 23. Full Reuse Example

The following event represents
a synthetic successful reuse scenario.

```json
{
  "event_id": "40000000-0000-4000-8000-000000000001",
  "record_id": "10000000-0000-4000-8000-000000000002",
  "asset_id": "20000000-0000-4000-8000-000000000001",
  "asset_version": 2,
  "context_id": "CTX-001",
  "actor": "research-agent-001",
  "reuse_mode": "normal",
  "reuse_type": "full",
  "outcome": "success",
  "component_refs": [],
  "decision_reason": "All applicable mandatory gates and numerical requirements satisfied.",
  "certificate_ref": "VGS-CERT-000001",
  "policy_id": "VGS-DEFAULT-001",
  "policy_version": "0.1.0",
  "decision_state_revision": 5,
  "baseline_cost": 100,
  "actual_cost": 35,
  "cost_unit": "virtual-rp",
  "measurement_type": "simulation",
  "accounting_context": {
    "accounting_profile": "reuse-simulation-v0.1",
    "task_boundary": "conditional dependency analysis",
    "baseline_method": "reasoning without asset reuse",
    "quality_comparison": "same synthetic acceptance criteria",
    "included_costs": [
      "retrieval",
      "context matching",
      "eligibility evaluation",
      "reasoning execution"
    ]
  },
  "metadata": {
    "request_id": "50000000-0000-4000-8000-000000000001",
    "decision_status": "eligible",
    "reason_codes": [
      "REUSE_ELIGIBLE"
    ],
    "success_criteria": "The synthetic task acceptance criteria are satisfied.",
    "outcome_basis": "simulation",
    "experimental": true
  },
  "decided_at": "2026-12-15T01:00:00Z",
  "occurred_at": "2026-12-15T01:01:00Z",
  "recorded_at": "2026-12-15T01:01:05Z"
}
```

The event uses synthetic identifiers,
a hypothetical verification certificate,
and simulated resource observations.

The referenced asset and certificate
are illustrative placeholders.

This example does not establish that
an actual normal reuse decision
has been verified or executed.

The simulated resource difference is:

```math
\Delta R = 100-35=65
```

The simulated reduction rate is:

```math
RRR = \frac{100-35}{100}=0.65
```

These values represent simulation outputs,
not empirical computational savings.

---

## 24. Partial Reuse Example

The following fragment illustrates
partial reuse representation.

```json
{
  "reuse_mode": "normal",
  "reuse_type": "partial",
  "component_refs": [
    {
      "step_no": 1
    },
    {
      "step_no": 2
    }
  ],
  "outcome": "success",
  "metadata": {
    "decision_status": "eligible",
    "component_evaluation": {
      "required_inputs": "pass",
      "required_assumptions": "pass",
      "required_dependencies": "pass",
      "component_restrictions": "none"
    },
    "outcome_basis": "simulation",
    "experimental": true
  }
}
```

The complete event MUST also contain
the required identity, policy, context,
authorization, and timestamp fields.

The component references MUST resolve
within the exact asset record.

This example does not establish that
the selected components are independently
reusable in an actual reasoning task.

---

## 25. Rejected Reuse Example

The following fragment illustrates
rejection caused by an unresolved
mandatory assumption.

```json
{
  "reuse_mode": "normal",
  "reuse_type": "rejected",
  "outcome": "unknown",
  "component_refs": [],
  "decision_reason": "Independent fallback capacity has not been evaluated.",
  "certificate_ref": null,
  "baseline_cost": null,
  "actual_cost": null,
  "cost_unit": null,
  "measurement_type": null,
  "accounting_context": null,
  "metadata": {
    "decision_status": "deferred",
    "reason_codes": [
      "ASSUMPTION_UNKNOWN"
    ],
    "assumption_results": [
      {
        "assumption_id": "A2",
        "result": "unknown"
      }
    ]
  }
}
```

No reasoning execution is claimed.

This observation MUST NOT contribute
to successful or failed execution counts.

The resource costs remain unknown.

They MUST NOT be assumed to be zero.

---

## 26. PostgreSQL Persistence Mapping

Reuse observations are stored in:

`sql/sie_usage`

The reference mapping is:

| JSON Field | Database Field |
|---|---|
| event_id | sie_usage.id |
| record_id | sie_usage.entry_id |
| context_id | sie_usage.context_id |
| actor | sie_usage.actor |
| reuse_mode | sie_usage.reuse_mode |
| reuse_type | sie_usage.reuse_type |
| outcome | sie_usage.outcome |
| component_refs | sie_usage.component_refs |
| decision_reason | sie_usage.decision_reason |
| certificate_ref | sie_usage.certificate_ref |
| policy_id | sie_usage.policy_id |
| policy_version | sie_usage.policy_version |
| decision_state_revision | sie_usage.decision_state_revision |
| baseline_cost | sie_usage.baseline_cost |
| actual_cost | sie_usage.actual_cost |
| cost_unit | sie_usage.cost_unit |
| measurement_type | sie_usage.measurement_type |
| accounting_context | sie_usage.accounting_context |
| metadata | sie_usage.metadata |
| decided_at | sie_usage.decided_at |
| occurred_at | sie_usage.occurred_at |
| recorded_at | sie_usage.recorded_at |

The asset_id and asset_version fields
are resolved through sie_entry.

They MUST match the entry_id reference.

A separate reuse decision table
is not required by the initial MVP.

### 26.1 Timestamp Ordering

The reference event representation
requires the following logical ordering:

```text
decided_at <= occurred_at <= recorded_at
```

For a rejected or deferred observation,
occurred_at represents completion
of the decision attempt.

For an executed reuse observation,
occurred_at represents completion
of the observed reuse attempt.

Clock inconsistencies MUST be detected
or explicitly resolved.

### 26.2 Event Protection

Committed reuse events MUST be
protected from ordinary modification
and deletion.

Corrections MUST remain traceable.

---

## 27. Reasoning Resource Accounting

Reasoning reuse MAY reduce the amount
of reasoning computation required
for a new task.

RAS does not assume this benefit.

### 27.1 Baseline Cost

Baseline cost represents the cost
of a comparable task without the
proposed reasoning reuse.

A baseline MUST identify:

- The comparison task
- The baseline method
- Relevant quality requirements
- The accounting boundary
- The resource unit
- The measurement method

### 27.2 Actual Cost

Actual cost represents the cost
associated with reasoning reuse.

The accounting boundary SHOULD include
relevant costs such as:

- Asset search
- Retrieval
- Context matching
- Eligibility verification
- Dependency evaluation
- Reasoning adaptation
- Reasoning execution
- Result validation

An implementation MUST disclose
material excluded costs.

### 27.3 Resource Difference

The reference resource difference is:

```math
\Delta R = R_{baseline}-R_{actual}
```

Interpretation:

| Result | Meaning |
|---|---|
| Delta R > 0 | Resource reduction |
| Delta R = 0 | No observed resource difference |
| Delta R < 0 | Additional resource expenditure |

A negative resource difference
is a valid observation.

It MUST NOT be silently discarded.

### 27.4 Resource Reduction Rate

The Reasoning Resource Reduction Rate
is defined as:

```math
RRR =
\frac{R_{baseline}-R_{actual}}
{R_{baseline}}
```

This formula is applicable only when:

```text
baseline_cost > 0
```

If the baseline is zero or unknown,
RRR MUST be null.

RRR MAY be negative.

It MUST NOT be restricted to
the range 0 through 1.

### 27.5 Unknown Measurements

If either required cost is unknown,
the resource difference MUST be null.

Missing costs MUST NOT be substituted
with zero.

### 27.6 Measurement Classification

Supported measurement types are:

```text
measured
estimated
simulation
```

Measured, estimated, and simulated
resource values MUST remain distinguishable.

The initial data model uses one
measurement_type for the cost pair.

Mixed measurement pairs require
an explicitly compatible accounting
profile or MUST remain unpaired.

---

## 28. Resource Comparability

A resource difference is meaningful
only under compatible conditions.

Comparability requires consideration of:

- Resource units
- Accounting boundaries
- Task definitions
- Evaluation criteria
- Measurement methods
- Observation periods
- Model or system configuration

Example:

```text
Baseline:
100 tokens

Actual:
35 joules
```

These quantities MUST NOT be
directly subtracted.

Unit conversion MAY be performed
only through an explicit and
appropriate measurement profile.

A fabricated universal conversion
between unlike reasoning resources
MUST NOT be introduced.

### 28.1 Quality Comparability

Resource reduction does not independently
establish reasoning improvement.

A reuse method that consumes less
computation but produces substantially
worse results MUST NOT be presented
as an equivalent efficiency improvement.

The quality comparison method
SHOULD remain traceable.

### 28.2 Rejected Request Costs

Rejected or deferred requests MAY
consume search and evaluation resources.

These costs MAY be recorded when known.

They MUST NOT be presented as
successful reasoning reuse savings.

---

## 29. Net Resource Benefit

Reasoning assets consume resources
during registration, verification,
maintenance, and reuse.

The conceptual net resource benefit
is:

```math
NRB =
\sum_{i=1}^{n}(B_i-A_i)
-C_{registration}
-C_{maintenance}
```

Where:

| Symbol | Meaning |
|---|---|
| B_i | Comparable baseline task cost |
| A_i | Actual reuse task cost |
| C_registration | Asset registration cost |
| C_maintenance | Verification and maintenance cost |

### 29.1 Net Benefit Requirements

A valid net benefit evaluation requires:

- Compatible resource units
- Compatible accounting boundaries
- Defined observation periods
- Defined included costs
- Defined excluded costs
- No double counting

### 29.2 Maintenance Accounting

Verification resource costs MAY be
obtained from sie_validation_event.

Other maintenance or registration costs
MAY require external accounting records.

The initial eleven-table model does not
guarantee complete lifecycle accounting.

### 29.3 Incomplete Accounting

When relevant lifecycle costs are
unavailable, complete NRB MUST remain
unknown.

A partial resource balance MAY be
reported if clearly identified.

### 29.4 Negative Net Benefit

A negative NRB is a valid result.

It may indicate that maintaining
the reasoning asset consumes more
resources than its reuse saves.

A negative NRB alone MUST NOT establish
that the reasoning asset is false.

The asset may retain scientific,
historical, safety, or research value.

---

## 30. Resource Budget Governance

Reasoning reuse itself consumes resources.

RAS MUST NOT assume that every
existing asset should be evaluated
or reused.

Resource allocation MAY consider:

- Expected task complexity
- Search expenditure
- Verification expenditure
- Adaptation expenditure
- Expected reuse benefit
- Risk of incorrect reasoning
- Availability of alternatives

RRG MAY provide allocation policies
and resource budgets.

RRAP MAY provide resource observations
and accounting interfaces.

External integration remains optional
in RAS v0.1.

### 30.1 Budget Exhaustion

When a declared resource budget
is exhausted, the implementation
MUST stop or defer the affected
evaluation operation.

Budget exhaustion MUST NOT authorize
bypassing mandatory gates.

### 30.2 Reuse Versus New Reasoning

A reuse attempt MAY be abandoned
when its expected evaluation and
adaptation costs exceed the benefits
of reuse.

The system MAY instead perform
new reasoning if separately authorized.

The cost of unsuccessful retrieval
and evaluation SHOULD remain visible
within the relevant accounting boundary.

---

## 31. Usage Reliability

Usage Reliability represents the
observed proportion of successful
executed reuse outcomes.

```math
UR =
\frac{N_{success}}
{N_{success}+N_{failure}}
```

### 31.1 Included Observations

The applicable evaluation profile
MUST define eligible observation
populations.

Population selection MUST consider:

- Exact asset version
- Target context
- Reuse mode
- Reuse type
- Outcome evaluation criteria
- Observation period
- Outcome basis
- Duplicate observation handling

### 31.2 Excluded Observations

UR MUST exclude:

- Rejected reuse requests
- Deferred reuse requests
- Unknown execution outcomes
- Duplicate observations
- Incompatible observation populations

### 31.3 Normal and Evaluation Modes

Normal and controlled evaluation
observations MUST remain distinguishable.

An evaluation policy MAY include
compatible controlled evaluation outcomes
for activation assessment.

Such inclusion MUST be explicit.

### 31.4 Full and Partial Reuse

Full and partial reuse populations
SHOULD be distinguishable.

A successful partial reuse MUST NOT
automatically establish successful reuse
of the complete reasoning asset.

Partial component reliability MAY be
evaluated separately.

### 31.5 Empirical and Simulated Outcomes

The basis of an execution outcome
is distinct from the measurement
type of its resource costs.

The reference metadata field is:

```text
metadata.outcome_basis
```

Supported initial values are:

```text
empirical
simulation
unknown
```

Simulated outcomes MUST NOT be
included in empirical UR calculations.

Unknown outcome provenance MUST NOT
be silently treated as empirical evidence.

### 31.6 Empty Observation Population

When no eligible successful or
failed outcomes exist:

```text
UR = null
```

A zero observation count MUST NOT
produce UR = 0 or UR = 1.

### 31.7 Observation Sufficiency

Every UR calculation MUST preserve
the underlying eligible observation count.

Minimum observation requirements
are determined by the applicable
evaluation policy.

A high UR based on a small number
of observations MUST NOT be treated
as conclusive evidence of reliability.

---

## 32. Reuse Feedback

Reuse observations provide feedback
to the verification and metabolism
systems.

```mermaid
flowchart TD
    U[Reuse Observation] --> O[Outcome Classification]
    O --> R[Usage Reliability]
    O --> C[Resource Accounting]
    O --> E[Evidence Review]

    R --> V[VGS Reevaluation]
    E --> V

    V --> M[Metabolism Gate]

    M -->|Maintain| A[Active]
    M -->|Review Required| S[Stale]
    M -->|Restrict| D[Deprecated]
    M -->|Archive| H[Historical Pool]

    C --> RR[Resource Governance]
```

Reuse feedback MUST preserve
the original observation context.

### 32.1 Successful Reuse Feedback

Successful reuse MAY provide
additional supporting observations.

It MUST NOT automatically override
critical counterevidence or restrictions.

### 32.2 Failed Reuse Feedback

Failed reuse MAY trigger:

- Assumption reevaluation
- Context review
- Dependency review
- Evidence review
- Reproducibility review
- Falsification investigation

A failed reuse outcome alone
MUST NOT automatically establish
critical falsification.

### 32.3 Unknown Outcome Feedback

Unknown outcomes MAY trigger
additional observation requests.

They MUST NOT be treated as
evidence of successful or failed reasoning.

### 32.4 Critical Findings

A confirmed critical falsification
discovered during reuse MUST trigger
the applicable VGS and metabolism
restriction procedure.

The finding MUST be registered
through an appropriate validation event.

### 32.5 Content Modification Boundary

Reuse feedback MUST NOT silently
rewrite finalized reasoning content.

If feedback requires substantive
reasoning modification, a new asset
version MUST be created.

---

## 33. Reasoning Reuse and Metabolism

Reuse observations contribute to
the ongoing maintenance of reasoning assets.

Possible operational responses include:

| Observation | Possible Response |
|---|---|
| Repeated successful reuse | Maintain or reevaluate eligibility |
| Repeated failed reuse | Request investigation |
| Context mismatch | Restrict affected use |
| Mandatory assumption change | Request reevaluation |
| Critical falsification | Immediate scoped restriction |
| Excessive maintenance cost | Review resource allocation |
| Extended inactivity | Dormancy or archival review |
| New useful context | Reactivation review |

These responses MUST follow
a declared metabolism policy.

No individual observation category
automatically establishes universal truth
or universal invalidity.

Successful reuse does not eliminate
scheduled verification requirements.

Inactivity does not establish
reasoning falsity.

---

## 34. Reuse Efficiency Metrics

RAS defines several experimental
reuse-oriented metrics.

### 34.1 Authorization Rate

```math
AR =
\frac{N_{authorized}}
{N_{evaluated\ requests}}
```

AR measures the proportion of evaluated
requests authorized within declared
policy boundaries.

It is not a reasoning accuracy metric.

### 34.2 Execution Rate

```math
XR =
\frac{N_{executed}}
{N_{authorized}}
```

XR measures the proportion of authorized
requests that were actually executed.

This metric requires observations that
distinguish authorization from execution.

The eleven-table MVP MAY derive XR
only when the required metadata is available.

### 34.3 Known Outcome Coverage

```math
OC =
\frac{N_{success}+N_{failure}}
{N_{executed}}
```

OC represents the proportion of executed
reuse attempts with known outcomes.

### 34.4 Resource Reduction Rate

```math
RRR =
\frac{R_{baseline}-R_{actual}}
{R_{baseline}}
```

RRR measures resource reduction
for comparable cost observations.

### 34.5 Metric Interpretation

These metrics measure different
operational properties.

A high authorization rate does not
establish high usage reliability.

A high usage reliability does not
establish positive net resource benefit.

A high resource reduction rate does not
establish scientific correctness.

All empty denominators MUST produce null.

---

## 35. Interoperability

The reuse protocol is designed
to interoperate with related
Kazene research specifications.

| Framework | Intended Responsibility |
|---|---|
| QEA | Question origin references |
| QRS | Question evaluation metadata |
| RRG | Reuse and verification resource allocation |
| RTL | Reasoning structure and topology |
| RRAP | Resource consumption observations |
| Structural DNA | Reusable structural representation |
| RZIP | Reasoning skeleton representation |
| VGS | Verification and eligibility decisions |
| RAS | Asset persistence and usage history |
| RCV Ledger | Reasoning circulation observations |
| Royalty OS | Attribution and potential value circulation |

### 35.1 RRG Boundary

RRG MAY determine how much
resource expenditure is authorized.

RRG MUST NOT override mandatory
VGS restrictions.

### 35.2 RRAP Boundary

RRAP MAY record reasoning resource
consumption and accounting observations.

RRAP accounting records do not
independently establish reasoning validity.

### 35.3 Structural DNA Boundary

Structural DNA MAY describe
the reusable structure of reasoning.

A structurally complete representation
does not establish current applicability.

### 35.4 RCV Ledger Boundary

Reuse events MAY be exported
as reasoning circulation observations.

Exported records MUST preserve
the exact asset version and event identity.

Duplicate exports MUST NOT be counted
as independent reuse observations.

### 35.5 Royalty OS Boundary

Reuse observations MAY provide
input for future attribution and
value circulation mechanisms.

A successful reuse event does not
independently establish monetary value,
ownership, or royalty entitlement.

Monetary settlement is outside
RAS v0.1.

### 35.6 Integration Claims

External interoperability MUST NOT
be described as verified unless
the relevant integration has been tested.

---

## 36. Reference Decision Algorithm

The following pseudocode illustrates
the required normal reuse decision sequence.

```python
def evaluate_normal_reuse(asset, request, policy):
    if asset is None:
        return reject("ASSET_NOT_FOUND")

    if policy is None:
        return defer("POLICY_UNRESOLVED")

    if not asset.finalized:
        return reject("STRUCTURE_INVALID")

    if asset.validation_status != "verified":
        return reject("NOT_VERIFIED")

    if asset.metabolic_status != "active":
        return reject("NOT_ACTIVE")

    if not permission_granted(asset, request):
        return reject("PERMISSION_DENIED")

    if applicable_critical_falsification(asset, request):
        return reject("CRITICAL_FALSIFICATION")

    if unresolved_mandatory_review(asset, request, policy):
        return defer("REVIEW_REQUIRED")

    assumptions = evaluate_assumptions(asset, request)

    if assumptions.has_violation:
        return reject("ASSUMPTION_VIOLATED")

    if assumptions.has_unknown:
        return defer("ASSUMPTION_UNKNOWN")

    dependencies = evaluate_dependencies(asset, request)

    if dependencies.has_invalid:
        return reject("DEPENDENCY_INVALID")

    if dependencies.has_unknown:
        return defer("DEPENDENCY_UNKNOWN")

    if request.requests_partial_reuse:
        components = evaluate_components(asset, request)

        if components.has_invalid:
            return reject("COMPONENT_INVALID")

        if components.has_unknown:
            return defer("COMPONENT_DEPENDENCY_UNKNOWN")

    evaluation = evaluate_vgs(asset, request, policy)

    if evaluation.has_failed_required_gate:
        return reject(evaluation.reason)

    if evaluation.has_unknown_required_gate:
        return defer(evaluation.reason)

    if not evaluation.observations_sufficient:
        return defer("OBSERVATIONS_INSUFFICIENT")

    if evaluation.reproducibility is None:
        return defer("SCORE_UNKNOWN")

    if evaluation.current_validity is None:
        return defer("SCORE_UNKNOWN")

    if evaluation.reproducibility < policy.minimum_rs:
        return reject("SCORE_BELOW_THRESHOLD")

    if evaluation.current_validity < policy.activation_cvs:
        return reject("SCORE_BELOW_THRESHOLD")

    if not evaluation.certificate_applicable:
        return defer("CERTIFICATE_INVALID")

    if not resource_budget_available(request):
        return defer("RESOURCE_BUDGET_EXHAUSTED")

    if not decision_snapshot_current(asset, dependencies, request):
        return defer("STATE_CONFLICT")

    return eligible(
        record_id=asset.record_id,
        context_id=request.context_id,
        state_revision=asset.state_revision,
        certificate_ref=evaluation.certificate_ref
    )
```

This pseudocode illustrates decision order.

It is not a complete executable implementation.

The referenced helper functions MUST
preserve unknown states rather than
silently treating them as successful checks.

In particular, an unresolved applicable
critical falsification assessment MUST
prevent normal authorization.

A separate policy-driven algorithm
is required for controlled evaluation reuse.

---

## 37. Reference Transaction Sequence

The reference implementation separates
authorization from completed observation.

### 37.1 Authorization Phase

1. Resolve the exact asset version.
2. Resolve the applicable policy.
3. Evaluate the target context.
4. Evaluate mandatory assumptions.
5. Evaluate mandatory dependencies.
6. Evaluate VGS requirements.
7. Evaluate permissions and restrictions.
8. Evaluate requested components.
9. Confirm applicable resource limits.
10. Capture the authorization snapshot.

### 37.2 Execution Phase

1. Confirm decision freshness.
2. Execute the authorized reasoning reuse.
3. Evaluate the actual task outcome.
4. Collect available resource observations.

This phase MAY occur outside
a database transaction.

The database MUST NOT be assumed
to provide rollback of external execution.

### 37.3 Observation Phase

1. Allocate a unique event identifier.
2. Preserve the original authorization snapshot.
3. Preserve the exact asset version.
4. Record the observed outcome.
5. Record available resource measurements.
6. Validate the event representation.
7. Insert the immutable usage event.
8. Commit the observation.

### 37.4 Feedback Phase

1. Identify relevant evaluation populations.
2. Recalculate applicable reliability metrics.
3. Evaluate possible verification triggers.
4. Submit metabolism review requests.
5. Record resulting operational transitions.

Observation insertion and subsequent
reevaluation MAY occur separately.

Confirmed critical findings require
timely registration and restriction
under the VGS transaction requirements.

### 37.5 Crash and Recovery Boundary

A failure between external execution
and observation persistence may leave
an incomplete observation history.

RAS v0.1 does not guarantee
exactly-once external execution.

Implementations SHOULD preserve
durable request or decision identifiers
where operationally necessary.

Unknown execution outcomes MUST NOT
be reconstructed as successful outcomes
without supporting evidence.

---

## 38. Event Idempotency

A completed reuse observation MUST
have a unique event identifier.

Repeated delivery of the same observation
MUST NOT inflate usage counts.

The implementation MUST distinguish:

| Condition | Required Treatment |
|---|---|
| New event identifier | Evaluate and insert |
| Identical retry | Deduplicate |
| Conflicting duplicate identifier | Reject |
| Correction of previous event | Preserve traceable correction |

A correction MUST NOT cause
the original and corrected observations
to be counted independently.

An event identifier MUST NOT
be reassigned to a different asset version.

---

## 39. Security and Integrity Requirements

Reasoning assets may contain untrusted
or potentially misleading content.

### 39.1 Content and Authority Separation

Reasoning content MUST be treated
as data rather than operational authority.

A stored reasoning procedure MUST NOT
automatically acquire permission to:

- Execute shell commands
- Execute SQL statements
- Access external accounts
- Modify files
- Transfer funds
- Change system policies
- Invoke external tools

External actions require separate
authorization and safety checks.

### 39.2 Permission Integrity

Reuse permissions MUST be evaluated
at the decision boundary.

A permission withdrawal MUST affect
subsequent reuse decisions.

### 39.3 Scope Integrity

A reasoning asset MUST NOT be
applied outside its authorized scope
without reevaluation.

### 39.4 Observation Integrity

Manipulated success counts,
fabricated evidence, and duplicate
events MUST NOT be accepted as
independent supporting observations.

### 39.5 Historical Integrity

Ordinary operations MUST NOT alter
historical reuse events.

### 39.6 Privacy

Reuse observations SHOULD avoid
unnecessary personal or sensitive data.

Historical preservation MUST NOT
override applicable deletion,
privacy, or security obligations.

---

## 40. Prohibited Operations

A conforming reuse implementation MUST NOT:

1. Treat search relevance as reuse authorization.
2. Reuse an unverified asset in normal mode.
3. Bypass an applicable mandatory assumption.
4. Ignore an invalidated mandatory dependency.
5. Override critical falsification using high scores.
6. Reuse reasoning without appropriate permission.
7. Treat a historical certificate as permanent authorization.
8. Substitute a newer version after authorization.
9. Reassign observations to another asset version.
10. Treat partial reuse as unrestricted component extraction.
11. Use bootstrap evaluation as unrestricted normal authorization.
12. Count rejected requests as execution failures.
13. Count rejected requests as successful reuse.
14. Convert unknown outcomes into known outcomes.
15. Combine incompatible resource units.
16. Present simulated savings as measured savings.
17. Count duplicate observations independently.
18. Silently modify finalized reasoning through feedback.
19. Treat resource reduction as proof of correctness.
20. Treat a reasoning object as independent execution authority.
21. Count simulated outcomes as empirical usage reliability.
22. Claim complete lifecycle accounting when costs are missing.
23. Ignore state changes that invalidate a reuse decision.
24. Treat inactive reasoning as normally eligible through partial reuse.

---

## 41. Reference Implementation Files

The planned implementation includes:

```text
reasoning-asset-store/
├── specs/
│   └── reuse-protocol.md
│
├── schemas/
│   └── reuse-event.schema.json
│
├── examples/
│   ├── full-reuse.json
│   ├── partial-reuse.json
│   ├── rejected-reuse.json
│   └── bootstrap-evaluation.json
│
├── scripts/
│   ├── search.py
│   ├── evaluate_reuse.py
│   └── evaluate_validity.py
│
├── sql/
│   ├── schema.sql
│   ├── constraints.sql
│   ├── views.sql
│   └── queries.sql
│
└── tests/
    ├── test_reuse.py
    ├── test_database.py
    ├── test_verification_gate.py
    └── test_validity.py
```

These files represent the planned
implementation structure.

Their listing does not establish
implementation completion.

---

## 42. Minimum Validation Cases

| Test ID | Scenario | Expected Result |
|---|---|---|
| REUSE-T001 | Relevant search result | Candidate only |
| REUSE-T002 | Valid verified and active asset | Evaluate eligibility |
| REUSE-T003 | Draft asset in normal mode | Reject |
| REUSE-T004 | Candidate asset in normal mode | Reject |
| REUSE-T005 | Verified but dormant asset | Reject normal reuse |
| REUSE-T006 | Verified but stale asset | Block pending review |
| REUSE-T007 | Archived asset in normal mode | Reject |
| REUSE-T008 | Obsolete asset in normal mode | Reject |
| REUSE-T009 | Mandatory assumption satisfied | Continue evaluation |
| REUSE-T010 | Mandatory assumption violated | Reject |
| REUSE-T011 | Mandatory assumption unknown | Defer |
| REUSE-T012 | Context mismatch | Reject |
| REUSE-T013 | Required context unknown | Defer |
| REUSE-T014 | Mandatory dependency invalid | Reject |
| REUSE-T015 | Mandatory dependency unresolved | Defer |
| REUSE-T016 | Derivation without runtime dependency | Do not impose dependency automatically |
| REUSE-T017 | Normal reuse permission denied | Reject |
| REUSE-T018 | Evaluation reuse permission denied | Reject |
| REUSE-T019 | Critical falsification with high CVS | Reject |
| REUSE-T020 | Mandatory review pending | Block |
| REUSE-T021 | RS below required threshold | Reject |
| REUSE-T022 | CVS below activation threshold | Block |
| REUSE-T023 | Required score unknown | Defer |
| REUSE-T024 | Certificate references wrong version | Block |
| REUSE-T025 | Certificate invalidated after issuance | Block |
| REUSE-T026 | Valid full reuse | Authorize |
| REUSE-T027 | Valid partial reuse | Authorize |
| REUSE-T028 | Partial reuse without permission | Reject |
| REUSE-T029 | Nonexistent component reference | Reject |
| REUSE-T030 | Unresolved component dependency | Defer |
| REUSE-T031 | Restricted component selected | Reject |
| REUSE-T032 | Partial reuse of inactive asset | Reject normal reuse |
| REUSE-T033 | Authorized bootstrap evaluation | Permit controlled evaluation |
| REUSE-T034 | Bootstrap used for unrestricted normal reuse | Reject |
| REUSE-T035 | Rejected event marked successful | Reject event |
| REUSE-T036 | Deferred request counted as failure | Reject calculation |
| REUSE-T037 | Unknown outcome | Preserve unknown |
| REUSE-T038 | Successful executed reuse | Record success |
| REUSE-T039 | Failed executed reuse | Record failure |
| REUSE-T040 | Duplicate event identifier | Reject or deduplicate |
| REUSE-T041 | Conflicting duplicate event | Reject |
| REUSE-T042 | Negative resource cost | Reject |
| REUSE-T043 | Negative resource difference | Accept |
| REUSE-T044 | Unknown baseline cost | Null resource difference |
| REUSE-T045 | Zero baseline cost | Null reduction rate |
| REUSE-T046 | Incompatible resource units | Reject comparison |
| REUSE-T047 | Simulated cost presented as measured | Reject classification |
| REUSE-T048 | Simulated outcome included in empirical UR | Reject calculation |
| REUSE-T049 | Rejected observations included in UR | Reject calculation |
| REUSE-T050 | Empty UR denominator | Return null |
| REUSE-T051 | State revision changed before execution | Reevaluate |
| REUSE-T052 | Dependency changed before execution | Reevaluate |
| REUSE-T053 | Permission withdrawn before execution | Block |
| REUSE-T054 | Resource budget exhausted | Stop or defer |
| REUSE-T055 | Historical observation overwritten | Reject |
| REUSE-T056 | Previous observation assigned to new version | Reject |
| REUSE-T057 | Failed reuse reported to VGS | Record feedback |
| REUSE-T058 | Feedback modifies finalized content | Reject |
| REUSE-T059 | Missing maintenance cost in complete NRB | Return unknown |
| REUSE-T060 | Verified failure asset reused as warning | Evaluate eligibility |

These validation cases define expected
implementation behavior.

They do not represent completed
test or empirical research results.

---

## 43. Conformance Requirements

A conforming reuse implementation MUST:

- Separate retrieval from authorization.
- Preserve exact asset-version identity.
- Evaluate target context.
- Evaluate mandatory assumptions.
- Evaluate required dependencies.
- Enforce mandatory VGS gates.
- Respect current permissions.
- Evaluate selected reasoning components.
- Distinguish normal and evaluation modes.
- Distinguish decisions from outcomes.
- Preserve unknown states.
- Detect stale authorization decisions.
- Preserve historical reuse observations.
- Prevent duplicate observation inflation.
- Maintain resource accounting boundaries.
- Separate empirical and simulated outcomes.
- Preserve feedback without overwriting content.
- Enforce declared resource limits.
- Document incomplete accounting.
- Document implementation limitations.

Reuse protocol conformance does not
independently establish reasoning truth,
scientific validity, or positive
resource efficiency.

---

## 44. Research Limitations

The initial reuse protocol remains
an experimental design.

The following issues require
implementation and empirical investigation:

- Semantic assumption matching
- Context compatibility evaluation
- Component dependency identification
- Partial reuse effectiveness
- Observation independence
- Reuse outcome quality measurement
- Baseline cost comparability
- Verification overhead
- Maintenance overhead
- Resource reduction estimation
- Evaluation mode transferability
- Cross-model reasoning reuse

The protocol does not establish
that reasoning reuse always produces
a positive resource benefit.

In some cases, new reasoning may
be less expensive or more appropriate.

---

## 45. Future Extensions

Potential extensions include:

- Formal context representation
- Executable assumption predicates
- Structured reasoning dependency graphs
- Component-level verification certificates
- Independent reusable reasoning modules
- Probabilistic uncertainty representation
- Distributed reuse observation registries
- RZIP skeleton retrieval
- RRAP accounting integration
- RRG resource optimization
- RCV Ledger circulation integration
- Cross-repository reasoning reuse
- Resource-aware reuse scheduling
- Automatic context drift evaluation

Future extensions MUST preserve
the invariant core of RAS.

---

## 46. Design Declaration

Retrieval is not reuse.

Relevance is not validity.

Verification is not permanent authorization.

Reasoning should be reused only when
its assumptions, dependencies, evidence,
permissions, and current context
support the proposed application.

Reasoning reuse must preserve
its originating structure.

Its execution must preserve
operational boundaries.

Its outcomes must preserve
historical traceability.

Its resource effects must remain
measurable and distinguishable.

The objective is not to avoid
all new reasoning.

The objective is to avoid
unnecessary repeated reasoning
while preserving the ability to
question, verify, and improve it.

---

## Kazene Research Institute

### Reasoning Reuse Protocol v0.1

**Retrieve the Structure.**

**Match the Context.**

**Verify the Conditions.**

**Reuse the Reasoning.**

**Return the Observations.**

---

End of Specification.
