
# Reasoning Asset Lifecycle Protocol

## RAS v0.1 — Dual-State Lifecycle Management

### Verification, Activation, Restriction, and Reactivation

---

## 0. Specification Metadata

| Field | Value |
|---|---|
| Specification | Reasoning Asset Lifecycle Protocol |
| Version | 0.1.0 |
| Status | Experimental Draft |
| Date | 2026-12-15 |
| Parent Specification | RAS v0.1 |
| Related Protocol | Verification Gate Specification (VGS) |
| State Model | Dual-State Architecture |
| Persistence | PostgreSQL / JSON |
| Organization | Kazene Research Institute |

This specification inherits the normative terminology
and invariant core defined in:

- `ras-v0.1.md`
- `reasoning-object.md`
- `data-model.md`
- `reuse-protocol.md`

---

## 1. Purpose

The Reasoning Asset Lifecycle Protocol defines
how reasoning assets enter, remain within,
and leave operational use.

A reasoning asset may retain historical value
even after its original reasoning becomes
outdated, restricted, or invalid.

The lifecycle protocol therefore separates:

- Reasoning preservation
- Structural admission
- Verification
- Operational activation
- Continuous reevaluation
- Reuse restriction
- Dormancy
- Archival
- Invalidation
- Reactivation

The objective is to maintain reusable reasoning
without silently destroying its history.

Verification is not permanent authorization.

Lifecycle management MUST preserve the ability
to reevaluate previously accepted reasoning.

---

## 2. Fundamental Principles

### LC-01: State Separation

Verification status and metabolic status
MUST be represented independently.

### LC-02: Historical Preservation

Operational restrictions MUST NOT erase
historical reasoning or verification records.

### LC-03: Controlled Activation

Normal activation MUST require an applicable
VGS decision.

### LC-04: Conservative Failure

Unknown mandatory conditions MUST prevent
normal reuse authorization.

### LC-05: Explicit Transitions

Operational state changes MUST follow
declared transition rules.

### LC-06: Event Traceability

Every operational state change MUST
produce a traceable event.

### LC-07: Atomicity

A state transition and its corresponding
event MUST be committed atomically.

### LC-08: Version Independence

A new reasoning version MUST NOT
automatically inherit verification
or activation status.

### LC-09: Scoped Invalidation

Context-specific invalidation MUST NOT
automatically establish universal invalidity.

### LC-10: Controlled Reactivation

Restricted reasoning MUST undergo reevaluation
before returning to normal use.

### LC-11: Resource Awareness

Lifecycle maintenance MUST respect
declared resource boundaries.

### LC-12: No Automatic Destruction

Reasoning metabolism MUST NOT perform
automatic irreversible deletion.

---

## 3. Lifecycle Architecture

RAS defines two independent state dimensions.

```text
Reasoning Asset
    |
    +-- Validation Status
    |
    +-- Metabolic Status
    |
    +-- Review Metadata
    |
    +-- Permissions
    |
    +-- Context Restrictions
    |
    +-- State Revision
    |
    +-- Historical Events
```

Validation status describes the current
verification stage or decision.

Metabolic status describes current
operational treatment.

Historical verification results remain
preserved in validation events and
verification certificates.

A change in current validation status
MUST NOT erase previous verification results.

---

## 4. Formal State Representation

The operational state of a reasoning asset
may be represented conceptually as:

```math
S_a(t)=(V,M,R,P,B,n)
```

Where:

| Symbol | Meaning |
|---|---|
| V | Validation status |
| M | Metabolic status |
| R | Review metadata |
| P | Current permissions |
| B | Applicable restriction records |
| n | State revision |

A state transition may be represented as:

```math
S_a(t+1)=\delta(S_a(t),e,p,c)
```

Where:

| Symbol | Meaning |
|---|---|
| delta | State transition function |
| e | Triggering event |
| p | Applicable policy |
| c | Evaluation context |

The transition function MUST validate
all applicable transition guards.

An invalid transition MUST leave
the previous committed state unchanged.

This formalization represents a conceptual
state machine rather than a continuous-time
physical model.

---

## 5. Validation Status

RAS defines five validation states.

```text
draft
candidate
review
verified
rejected
```

### 5.1 Draft

A newly created or incomplete reasoning asset.

Characteristics:

- Content MAY remain incomplete.
- Content MAY be modified before finalization.
- Normal reuse is prohibited.
- Structural admission remains pending.

Initial state:

```json
{
  "validation_status": "draft",
  "metabolic_status": "dormant"
}
```

### 5.2 Candidate

A structurally complete reasoning asset
that has passed admission requirements.

Candidate status requires:

- Required identity fields
- Required Structural DNA components
- Explicit problem statement
- Explicit conclusion
- Valid local references
- Valid relationships
- Declared applicability
- Declared provenance
- Declared permissions

Candidate status does not establish
reasoning correctness.

The first transition into candidate status
finalizes the reasoning content.

### 5.3 Review

A reasoning asset undergoing evaluation.

Review MAY include:

- Structural inspection
- Evidence evaluation
- Reproduction trials
- Falsification trials
- Context evaluation
- Dependency evaluation
- Policy reevaluation

An asset under review MUST NOT
remain normally active.

A review MAY produce a successful,
failed, or unresolved evaluation.

### 5.4 Verified

A reasoning asset that has satisfied
a declared verification policy.

Verified status requires:

- Finalized reasoning content
- Required supporting observations
- Applicable evidence
- Successful verification decision
- Traceable verification certificate
- Declared evaluation policy

Verified status does not independently
authorize normal reuse.

### 5.5 Rejected

A reasoning asset that has failed
a required verification condition.

Rejected status does not necessarily
establish universal reasoning invalidity.

The asset MAY remain available
for historical inspection or authorized
failure research.

A rejected asset MUST NOT be
normally active.

---

## 6. Metabolic Status

RAS defines six metabolic states.

```text
dormant
active
stale
deprecated
archived
obsolete
```

### 6.1 Dormant

A preserved reasoning asset that is
not currently enabled for normal reuse.

Dormancy MAY represent:

- Initial registration
- Awaiting verification
- Temporary operational suspension
- Low current demand
- Resource allocation limitations
- Preparation for activation

Dormancy does not establish
reasoning invalidity.

### 6.2 Active

An asset eligible for consideration
in normal reasoning reuse.

Active status requires:

- Verified validation status
- Applicable successful VGS decision
- Required observations
- Appropriate permissions
- No unresolved asset-wide mandatory review
- No active asset-wide blocking restriction

Active status MUST NOT be interpreted
as unconditional authorization
for every possible context.

Context-specific eligibility checks
remain mandatory.

### 6.3 Stale

An asset requiring reevaluation
before normal reuse.

Staleness MAY result from:

- Review deadline
- Environmental drift
- Unresolved mandatory assumptions
- Dependency changes
- Policy changes
- New counterevidence
- Uncertain applicability

Staleness does not establish that
the reasoning is false.

### 6.4 Deprecated

An asset whose normal reuse
has been restricted.

Deprecation MAY result from:

- Insufficient current validity
- Confirmed applicability limitations
- Repeated relevant failures
- Confirmed critical counterevidence
- Withdrawal of reuse permission
- Unresolved high-risk conditions

Deprecated reasoning remains
historically preserved.

### 6.5 Archived

An asset excluded from default
operational discovery and normal reuse.

Archival MAY result from:

- Extended inactivity
- Replacement by another asset
- Maintenance resource constraints
- Administrative research decisions
- Historical preservation requirements

Archival is an operational
storage-management decision.

It does not establish reasoning falsity.

### 6.6 Obsolete

An asset whose reasoning has been
invalidated across its declared
operational applicability scope.

Obsolescence requires a supported
invalidation decision.

Low popularity, age, or resource
inefficiency alone MUST NOT establish
obsolete status.

When invalidation affects only a subset
of the declared scope, the implementation
SHOULD record a scoped restriction instead
of globally marking the asset obsolete.

---

## 7. Initial State

Every newly registered reasoning asset
MUST begin with:

```json
{
  "validation_status": "draft",
  "metabolic_status": "dormant",
  "state_revision": 0,
  "finalized_at": null,
  "review": {
    "review_required": false,
    "last_verified_at": null,
    "review_due_at": null
  },
  "verification_certificate_refs": []
}
```

A newly created version of an existing
logical asset MUST use the same initial
lifecycle conditions.

Imported verified declarations MUST NOT
bypass local evaluation requirements.

Historical external verification records
MAY be preserved as supporting evidence.

---

## 8. State Compatibility Matrix

Not every combination of validation
and metabolic states is permitted.

The following matrix defines
the initial compatibility rules.

| Validation | Dormant | Active | Stale | Deprecated | Archived | Obsolete |
|---|---|---|---|---|---|---|
| draft | Allowed | Forbidden | Forbidden | Forbidden | Allowed | Forbidden |
| candidate | Allowed | Forbidden | Allowed | Allowed | Allowed | Forbidden |
| review | Allowed | Forbidden | Allowed | Allowed | Allowed | Allowed |
| verified | Allowed | Conditional | Allowed | Allowed | Allowed | Allowed |
| rejected | Allowed | Forbidden | Allowed | Allowed | Allowed | Allowed |

Conditional means that additional
VGS, permission, review, and restriction
requirements MUST be satisfied.

State compatibility alone does not
authorize a transition.

For example:

```json
{
  "validation_status": "verified",
  "metabolic_status": "deprecated"
}
```

is a valid state combination.

It indicates that the asset has passed
verification but is currently restricted.

The historical verification decision
remains preserved.

The following combination is prohibited:

```json
{
  "validation_status": "review",
  "metabolic_status": "active"
}
```

An asset undergoing mandatory review
MUST NOT remain normally active.

---

## 9. Validation State Transitions

The following transitions define
the reference validation lifecycle.

| From | To | Required Condition |
|---|---|---|
| draft | candidate | Structural admission passed |
| candidate | review | Authorized evaluation initiated |
| review | verified | Applicable verification policy satisfied |
| review | rejected | Required verification condition failed |
| review | candidate | Evaluation ended without a final decision |
| verified | review | Authorized reevaluation initiated |
| rejected | review | Authorized reevaluation initiated |

All other direct validation transitions
are prohibited in the reference profile.

### 9.1 Draft to Candidate

This transition MUST:

1. Validate the complete reasoning object.
2. Validate structural references.
3. Validate relationship constraints.
4. Establish the finalization boundary.
5. Record the transition event.
6. Advance state_revision.

### 9.2 Candidate to Review

This transition requires:

- Finalized reasoning content
- Authorized evaluator
- Declared evaluation policy
- Defined evaluation scope
- Appropriate resource budget

### 9.3 Review to Verified

This transition requires:

- Required verification observations
- Satisfied verification policy
- Applicable evidence requirements
- Successful verification decision
- Verification certificate

Metabolic activation remains
a separate decision.

### 9.4 Review to Rejected

This transition requires a recorded
failure of a mandatory verification
condition.

An evaluation process error alone
MUST NOT automatically produce
rejected validation status.

### 9.5 Review to Candidate

An inconclusive or interrupted
evaluation MAY return an asset
to candidate status.

The reason MUST be recorded.

Finalization MUST remain intact.

### 9.6 Verified to Review

Reevaluation MAY be initiated when:

- New evidence becomes available.
- A mandatory review is requested.
- Dependencies change.
- An evaluation policy changes.
- Existing verification becomes unsuitable.

If the asset is active, its metabolic
status MUST be changed to a compatible
non-active state within the same transaction.

### 9.7 Rejected to Review

A rejected asset MAY undergo
a new evaluation when:

- New evidence is available.
- Previous evaluation errors are resolved.
- Evaluation conditions change.
- A new applicable policy is authorized.

Reevaluation MUST NOT silently
modify finalized reasoning content.

---

## 10. Metabolic State Transitions

The following table defines
the reference metabolic transition graph.

| From | To | Required Condition |
|---|---|---|
| dormant | active | Successful activation decision |
| dormant | stale | Mandatory reevaluation required |
| dormant | deprecated | Confirmed restriction |
| dormant | archived | Authorized archival |
| dormant | obsolete | Supported full-scope invalidation |
| active | dormant | Authorized suspension |
| active | stale | Mandatory reevaluation required |
| active | deprecated | Confirmed operational restriction |
| active | archived | Authorized archival |
| active | obsolete | Supported full-scope invalidation |
| stale | dormant | Reevaluation completed or deferred without activation |
| stale | deprecated | Confirmed operational restriction |
| stale | archived | Authorized archival |
| stale | obsolete | Supported full-scope invalidation |
| deprecated | dormant | Authorized reactivation preparation |
| deprecated | stale | Authorized reevaluation |
| deprecated | archived | Authorized archival |
| deprecated | obsolete | Supported full-scope invalidation |
| archived | dormant | Authorized restoration for evaluation |
| archived | stale | Authorized reactivation review |
| archived | obsolete | Supported full-scope invalidation |
| obsolete | stale | Exceptional authorized reevaluation |

All unlisted direct transitions
are prohibited.

Transitions MUST also satisfy
the state compatibility matrix.

In particular:

```text
stale      -> active
deprecated -> active
archived   -> active
obsolete   -> active
```

are prohibited as direct transitions.

Normal activation MUST occur
through the designated dormant-to-active
activation boundary.

---

## 11. Combined State Transitions

A single lifecycle event MAY change
both validation and metabolic states.

Example:

```text
Before:

verified / active

After:

review / stale
```

This combined transition is valid
when an authorized mandatory reevaluation
is initiated.

Both state dimensions MUST be
validated together.

A transaction MUST NOT commit an
intermediate incompatible state.

### 11.1 Combined Transition Examples

| Previous State | New State | Decision |
|---|---|---|
| draft / dormant | candidate / dormant | Allowed after admission |
| candidate / dormant | review / dormant | Allowed |
| review / dormant | verified / dormant | Allowed after verification |
| verified / dormant | verified / active | Allowed after activation |
| verified / active | verified / stale | Allowed |
| verified / stale | review / stale | Allowed |
| review / stale | verified / dormant | Allowed after reevaluation |
| review / stale | rejected / deprecated | Allowed when restriction justified |
| verified / archived | verified / stale | Allowed after authorized review request |
| verified / obsolete | review / stale | Exceptional reevaluation only |
| draft / dormant | verified / active | Prohibited |
| verified / obsolete | verified / active | Prohibited |

A combined transition MUST NOT
be used to bypass required intermediate
verification or activation procedures.

---

## 12. Transition Guards

A transition guard is a mandatory
condition controlling a state change.

The reference lifecycle engine MUST
evaluate applicable guards before
committing a transition.

### 12.1 Admission Guard

Requires:

- Valid identity
- Complete candidate structure
- Valid references
- Required provenance
- Registration permission
- No prohibited graph cycles

### 12.2 Verification Guard

Requires:

- Finalized reasoning content
- Applicable evaluation profile
- Required observations
- Required evidence
- Valid evaluation decision
- Verification certificate

### 12.3 Activation Guard

Requires:

- Verified validation status
- Dormant metabolic status
- Successful current VGS decision
- Sufficient observation counts
- Applicable standard VQS and CVS
- Mandatory gate compliance
- Granted normal reuse permission
- Resolved mandatory review
- No applicable blocking restriction

Bootstrap eligibility MUST NOT
satisfy unrestricted normal activation.

### 12.4 Restriction Guard

Requires:

- Declared restriction reason
- Affected scope
- Triggering observation or authority
- Applicable policy
- Traceable event identity

Emergency blocking MAY occur
before a complete investigation,
provided its provisional nature
is recorded.

### 12.5 Obsolescence Guard

Requires:

- Supported invalidation evidence
- Explicit affected scope
- Authorized invalidation decision
- Traceable verification or review record

Full asset obsolescence MUST NOT
be inferred from a narrow contextual failure.

### 12.6 Archival Guard

Requires:

- Authorized archival decision
- Declared archival reason
- Historical record preservation

### 12.7 Reactivation Guard

Requires:

- Authorized reevaluation
- Applicable new observations
- Resolution of relevant restrictions
- Current verification decision
- Current activation decision

### 12.8 Resource Guard

Requires that the proposed operation
remain within its authorized
resource boundary.

Resource exhaustion MUST NOT
override a mandatory restriction.

---

## 13. Activation Procedure

Activation is a distinct lifecycle operation.

The reference activation sequence is:

```mermaid
flowchart TD
    A[Verified and Dormant] --> B[Resolve Policy]
    B --> C[Evaluate Mandatory Gates]
    C --> D{All Required Gates Pass?}
    D -->|No or Unknown| X[Remain Restricted]
    D -->|Yes| E[Evaluate Observations]
    E --> F[Calculate Applicable Scores]
    F --> G[Evaluate Current Context]
    G --> H[Check Review and Restrictions]
    H --> I{Eligible?}
    I -->|No| X
    I -->|Yes| J[Record Activation Event]
    J --> K[Commit Active Status]
```

The reference activation procedure MUST
preserve the applicable verification
certificate and evaluation policy.

An activation event MUST NOT
create a new scientific verification
result by itself.

Normal activation requires a valid
verification decision.

---

## 14. Verification and Activation Separation

The following states represent
different operational conditions.

```text
verified / dormant

verified / active

verified / stale

verified / deprecated
```

All four MAY preserve the same
historical reasoning content.

Their current operational treatment differs.

The system MUST distinguish:

- Successful historical verification
- Current verification status
- Current metabolic status
- Context-specific reuse eligibility

A verified asset may remain dormant
because it lacks sufficient usage
observations for normal activation.

Controlled evaluation reuse MAY be
authorized under the separate
bootstrap evaluation policy.

---

## 15. Lifecycle Trigger Model

Lifecycle operations MAY be initiated
by the following trigger categories.

| Trigger | Description |
|---|---|
| registration | New asset registered |
| structural_admission | Candidate requirements satisfied |
| verification_requested | Evaluation initiated |
| verification_completed | Evaluation decision produced |
| review_deadline | Scheduled reevaluation required |
| environment_drift | Relevant environmental change |
| assumption_change | Required condition changed |
| dependency_invalidation | Mandatory dependency restricted |
| new_evidence | New supporting observation |
| counterevidence | New contradicting observation |
| critical_falsification | Confirmed critical counterevidence |
| reuse_failure | Relevant unsuccessful reuse |
| inactivity | Extended absence of reuse |
| budget_exhaustion | Maintenance resources unavailable |
| permission_change | Usage permission modified |
| policy_change | Evaluation policy revised |
| archival_request | Authorized archival requested |
| reactivation_request | Authorized reevaluation requested |
| administrative | Authorized administrative operation |

Trigger detection and transition
authorization MUST remain distinct.

A trigger MAY request evaluation
without automatically establishing
the resulting state.

---

## 16. Review Metadata

Lifecycle management preserves:

```json
{
  "review_required": true,
  "last_verified_at": "2026-12-15T00:00:00Z",
  "review_due_at": "2027-12-15T00:00:00Z"
}
```

### 16.1 Review Required

`review_required` indicates that
an asset-wide mandatory review
remains unresolved.

Context-specific review requirements
MAY be represented through
scoped restriction events.

### 16.2 Last Verified At

`last_verified_at` identifies
the most recent successful verification
represented by the current projection.

It MUST NOT be updated by:

- Search
- Ordinary reuse
- Administrative inspection
- Failed verification
- Unresolved verification
- Review scheduling alone

### 16.3 Review Due At

`review_due_at` identifies
the scheduled review deadline.

The applicable policy determines
the review interval.

### 16.4 Deadline Enforcement

When a mandatory review deadline
has been reached, normal reuse
MUST be blocked or deferred.

This requirement applies even when
a scheduled maintenance process has not
yet updated metabolic_status.

The eligibility engine MUST NOT rely
exclusively on stored active status.

### 16.5 Review Completion

A completed review MUST preserve
its decision and supporting observations.

A review requirement MUST NOT
be cleared solely to restore eligibility.

---

## 17. Aging Policy

Reasoning assets may require
time-dependent maintenance.

The initial reference policy uses:

```text
review_interval_days = 365

inactivity_archival_years = 3
```

These values are experimental defaults.

They MUST remain configurable
by domain and risk profile.

### 17.1 Verification Aging

The time elapsed since the last
successful verification MAY trigger
a mandatory review.

Elapsed time alone MUST NOT
establish scientific invalidity.

### 17.2 Inactivity Aging

Extended inactivity MAY trigger:

- Dormancy review
- Archival review
- Resource allocation review

Inactivity MUST NOT be interpreted
as a failed reasoning outcome.

### 17.3 Different Validity Lifetimes

Different reasoning domains may require
different maintenance intervals.

Examples include:

- Formal mathematical reasoning
- Engineering procedures
- Legal interpretation
- Economic observations
- Technical specifications
- Experience-based principles

No universal time-decay function
is required by RAS v0.1.

### 17.4 Never-Used Assets

When no valid reuse observation exists,
the applicable inactivity policy
MUST declare a reference time.

The reference policy uses finalized_at
for finalized assets and created_at
for unfinalized drafts.

Unknown usage history MUST NOT
be represented as a known last-use time.

---

## 18. Score-Based Lifecycle Evaluation

The reference policy uses
Current Validity Score (CVS)
as one lifecycle evaluation input.

```math
CVS(t,c)=VQS(t)\times C(t,c)
```

The initial reference score regions are:

| CVS | Operational Recommendation |
|---|---|
| CVS >= 0.75 | Activation candidate |
| 0.60 <= CVS < 0.75 | Reevaluation required |
| CVS < 0.60 | Deprecation candidate |
| CVS = null | Normal authorization unavailable |

### 18.1 Activation Threshold

The default activation threshold is:

```text
activation_cvs = 0.75
```

Meeting this threshold does not
independently authorize activation.

### 18.2 Deprecation Threshold

The default deprecation threshold is:

```text
deprecation_cvs = 0.60
```

A score below this threshold MAY
produce a deprecation recommendation.

The transition MUST remain traceable
to the applicable policy and context.

### 18.3 Intermediate Region

An asset in the intermediate score region
requires reevaluation before normal reuse
under the default policy.

The intermediate region MUST NOT
be treated as unrestricted eligibility.

### 18.4 Unknown Scores

Unknown scores MUST remain unknown.

Unknown required scores MUST NOT
authorize normal reuse.

Unknown scores alone MUST NOT
establish reasoning falsity.

### 18.5 Scoped Score Interpretation

A low CVS for one context MUST NOT
automatically produce global obsolescence
or global deprecation.

The affected evaluation scope MUST
be preserved.

---

## 19. Mandatory Gate Priority

Hard gate failures override
aggregate numerical scores.

The following conditions MUST
block affected normal reuse:

- Invalid structural integrity
- Violated mandatory assumption
- Invalid required dependency
- Denied reuse permission
- Insufficient required evidence
- Unresolved required observations
- Confirmed critical falsification
- Unresolved mandatory review
- Applicable blocking restriction

Example:

```json
{
  "verification_quality_score": 0.98,
  "current_validity_score": 0.96,
  "critical_falsification": true
}
```

Despite the high scores,
affected normal reuse MUST be blocked.

The lifecycle engine MUST NOT
compensate for a mandatory failure
using another numerical metric.

---

## 20. Context-Specific Restrictions

RAS distinguishes asset-wide
restrictions from scoped restrictions.

### 20.1 Asset-Wide Restriction

An asset-wide restriction applies
to every proposed normal reuse
of the asset record.

An asset subject to an active
asset-wide blocking restriction
MUST NOT remain operationally active.

### 20.2 Context Restriction

A context restriction applies
to a declared context or
applicability boundary.

Example:

```json
{
  "restriction_action": "block",
  "restriction_id": "RST-0001",
  "scope": {
    "context_id": "CTX-002"
  },
  "component_refs": [],
  "reason": "Mandatory assumption violated in the target context."
}
```

An asset MAY remain active as
an operational summary when only
a subset of contexts is restricted.

Affected reuse MUST nevertheless
remain blocked.

### 20.3 Component Restriction

A component restriction applies
to one or more identified reasoning steps.

Component identity is represented by:

```text
record_id + step_no
```

Full reuse MUST be blocked when
it includes a restricted component.

Partial reuse MUST satisfy dependency
closure and all applicable restrictions.

### 20.4 Restriction Resolution

A restriction release MUST reference
the restriction being resolved.

A successful reevaluation MUST NOT
silently release unrelated restrictions.

A release decision MUST remain
traceable to its supporting evaluation.

### 20.5 Unknown Scope

When restriction applicability cannot
be resolved and could affect the request,
normal reuse MUST remain blocked or deferred.

---

## 21. Critical Falsification

A confirmed critical falsification
requires immediate restriction of
affected normal reuse.

The lifecycle operation MUST preserve:

- Affected asset record
- Affected reasoning components
- Supporting validation event
- Falsification evidence
- Applicability scope
- Responsible evaluator
- Applicable policy
- Observation time

### 21.1 Scoped Critical Falsification

When a critical falsification
affects only a specific context,
the system MUST register
a scoped restriction.

The entire asset MUST NOT
automatically become obsolete.

### 21.2 Full-Scope Critical Falsification

When critical falsification affects
the complete declared applicability scope,
the system MUST establish an asset-wide
blocking restriction.

The asset MAY transition to deprecated
or obsolete according to the
supported invalidation decision.

### 21.3 Atomic Registration

Confirmed critical falsification
registration and its applicable
reuse restriction MUST be committed
atomically.

A successful transaction MUST NOT
leave confirmed critical falsification
without its required operational restriction.

### 21.4 Provisional Findings

An unconfirmed but potentially critical
finding MAY justify a temporary
operational restriction.

The provisional finding MUST NOT
be represented as confirmed falsification.

### 21.5 Verification History

Critical falsification MUST NOT
erase previously recorded
verification decisions.

The historical record MUST show
that reasoning was previously accepted
and subsequently challenged or restricted.

---

## 22. Dependency Invalidation

The lifecycle engine MUST consider
mandatory reasoning dependencies.

For example:

```text
Asset A depends_on Asset B
Asset B depends_on Asset C
```

If Asset C becomes unsuitable
for a required context, affected reuse
of Asset B and Asset A must be evaluated.

### 22.1 Propagation

Dependency invalidation MAY trigger:

- Scoped restriction
- Mandatory review
- Stale status
- Deprecation
- Replacement evaluation

### 22.2 Version Specificity

Dependency invalidation MUST reference
the exact dependency record.

A newer version MUST NOT silently
replace an invalidated dependency.

Changing a finalized mandatory
dependency requires a new asset version.

### 22.3 Bounded Traversal

Dependency propagation MUST use
cycle-safe traversal.

Resource limits MAY defer
additional propagation work.

### 22.4 Immediate Eligibility Boundary

Even when propagation is incomplete,
the reuse engine MUST inspect
mandatory dependency eligibility.

Delayed lifecycle processing MUST NOT
authorize reuse through an already
invalidated required dependency.

---

## 23. Dormancy Procedure

Dormancy suspends normal operational use
without declaring reasoning invalid.

Dormancy MAY be selected because of:

- Temporary resource limitations
- Low current demand
- Pending activation
- Administrative suspension
- Incomplete evaluation
- Research prioritization

A dormancy event MUST preserve
the reason for suspension.

Dormant assets MAY remain searchable
through appropriate historical or
evaluation discovery modes.

Normal reuse MUST remain blocked
until a valid activation decision occurs.

---

## 24. Archival Procedure

Archival moves an asset outside
default operational reuse discovery.

An archival operation MUST preserve:

- Asset identity
- Reasoning content
- Version history
- Verification history
- Reuse history
- Metabolism history
- Archival reason
- Archival time

### 24.1 Archival Is Not Deletion

Archived reasoning remains
a historical intellectual asset.

Archival MUST NOT automatically
delete the original record.

### 24.2 Archival Is Not Obsolescence

Archival MUST NOT independently
establish reasoning invalidity.

### 24.3 Historical Access

Archived assets SHOULD remain
accessible through authorized
historical queries.

### 24.4 Archival Storage

Physical movement to lower-cost
storage MAY be introduced
by future implementations.

The v0.1 reference implementation
does not require separate archival storage.

---

## 25. Obsolescence Procedure

Obsolescence represents a supported
invalidation of reasoning across its
declared operational applicability scope.

A supported obsolescence decision
MUST establish more than inactivity
or reduced demand.

### 25.1 Required Evidence

An obsolescence decision MUST reference:

- Confirmed invalidation conditions
- Applicable evidence
- Affected scope
- Authorized evaluation
- Applicable policy

### 25.2 Historical Preservation

An obsolete reasoning asset
MAY remain valuable as:

- A historical observation
- A documented failed method
- A counterexample
- A warning
- A source of future research

### 25.3 Normal Reuse

Obsolete assets MUST NOT be used
as normally valid reasoning.

### 25.4 Failure Research

Authorized inspection or testing
MAY remain possible under separately
declared evaluation conditions.

Such research MUST NOT be described
as normal valid reuse.

---

## 26. Reactivation Protocol

Reactivation restores operational
eligibility after restriction,
dormancy, archival, or invalidation.

Reactivation is not the reversal
of historical facts.

It is a new evaluation of current
conditions.

### 26.1 Standard Reactivation Path

```mermaid
flowchart TD
    A[Restricted or Archived Asset] --> B[Reactivation Request]
    B --> C[Resolve Applicable Restrictions]
    C --> D[Initiate Review]
    D --> E[Evaluate Evidence and Context]
    E --> F{Verification Successful?}
    F -->|No| X[Remain Restricted]
    F -->|Yes| G[Verified and Dormant]
    G --> H[Activation Gate]
    H --> I{Eligible?}
    I -->|No| J[Remain Dormant]
    I -->|Yes| K[Active]
```

### 26.2 Reactivation Requirements

Reactivation MUST establish:

- Authorized reactivation request
- Unchanged or correctly versioned reasoning
- Current evaluation policy
- Required evidence
- Current applicability
- Required observations
- Resolved mandatory restrictions
- Successful current verification
- Successful current activation

### 26.3 Obsolete Asset Reactivation

An obsolete asset MUST NOT
transition directly to active.

The reference exceptional pathway is:

```text
verified / obsolete
        |
        v
review / stale
        |
        v
verified / dormant
        |
        v
verified / active
```

Each transition requires
its own applicable guards.

Exceptional reevaluation of an obsolete
record requires evidence that the earlier
invalidation decision may have been erroneous
or is no longer applicable to the original
declared conditions.

### 26.4 Content Revision During Reactivation

If reactivation requires substantive
modification of:

- Reasoning steps
- Conclusion
- Mandatory assumptions
- Declared applicability
- Failure conditions
- Structural dependencies
- Embedded evidence

a new asset version MUST be created.

The old asset version MUST NOT
be silently repaired in place.

### 26.5 Historical Restriction Preservation

Reactivation MUST NOT erase
historical restriction events.

A valid release event MAY resolve
a restriction for future decisions.

The original restriction remains
part of the historical record.

---

## 27. Version Lifecycle Independence

Each asset version maintains
its own lifecycle state.

Example:

```text
Logical Asset A

Version 1:
    validation = verified
    metabolism = obsolete

Version 2:
    validation = verified
    metabolism = active

Version 3:
    validation = draft
    metabolism = dormant
```

The existence of Version 3
does not automatically invalidate
Version 2.

### 27.1 New Version

Every new reasoning version
MUST begin as:

```text
draft / dormant
```

### 27.2 Independent Verification

New versions MUST undergo
their own applicable verification.

Historical certificates MAY be cited
as background evidence.

They MUST NOT be transferred
as valid certificates for the new version.

### 27.3 Replacement

A successful replacement version MAY
trigger archival or deprecation review
of an older version.

Replacement MUST NOT automatically
establish that the earlier version is false.

---

## 28. Lifecycle Event Architecture

Operational transitions are recorded in:

```text
sie_metabolism_event
```

The event history is distinct
from the current operational projection
stored in sie_entry.

The event history MUST preserve
the basis for lifecycle changes.

The current projection MUST remain
consistent with committed lifecycle events.

### 28.1 Supported Event Types

The reference data model defines:

```text
activation
dormancy
review_request
drift_detected
deprecation
archival
invalidation
reactivation
validation_transition
permission_change
review_update
```

These values correspond to
the metabolism_event_type enumeration
defined in `data-model.md`.

Additional semantic operations MAY
be represented within event payloads.

No new PostgreSQL enumeration value
is required for restriction release
in the initial MVP.

### 28.2 Event Semantics

| Event Type | Typical Effect |
|---|---|
| activation | Establish active status |
| dormancy | Suspend normal operation |
| review_request | Require reevaluation |
| drift_detected | Record contextual change |
| deprecation | Restrict normal reuse |
| archival | Remove from default discovery |
| invalidation | Establish supported invalidation or restriction |
| reactivation | Initiate or complete authorized restoration stages |
| validation_transition | Change validation status |
| permission_change | Modify authorized permission metadata |
| review_update | Update review metadata or resolve review-related restrictions |

An event type MUST NOT independently
authorize arbitrary state transitions.

---

## 29. Metabolism Event Representation

Every lifecycle event MUST preserve
sufficient information to reconstruct
its operational change.

```text
Metabolism Event
├── Identity
│   ├── event_id
│   └── record_id
├── Event Type
├── Context
├── Previous State
│   ├── validation_status
│   ├── metabolic_status
│   └── state_revision
├── New State
│   ├── validation_status
│   ├── metabolic_status
│   └── state_revision
├── Trigger
├── Reason
├── Policy
├── Actor
├── Validation Event Reference
├── Previous Metadata
├── New Metadata
├── Payload
└── Timestamps
```

The machine-readable representation
MUST remain compatible with:

`../schemas/metabolism-event.schema.json`

The database representation
MUST remain compatible with:

`data-model.md`

---

## 30. Example: Mandatory Review Transition

The following example illustrates
an asset-wide review request.

```json
{
  "event_id": "60000000-0000-4000-8000-000000000001",
  "record_id": "10000000-0000-4000-8000-000000000002",
  "event_type": "review_request",
  "context_id": null,
  "previous_validation_status": "verified",
  "new_validation_status": "verified",
  "previous_metabolic_status": "active",
  "new_metabolic_status": "stale",
  "previous_state_revision": 5,
  "new_state_revision": 6,
  "trigger": "review_deadline",
  "reason": "The mandatory verification review deadline has been reached.",
  "policy_id": "VGS-DEFAULT-001",
  "policy_version": "0.1.0",
  "actor": "metabolism-engine",
  "validation_event_ref": null,
  "previous_metadata": {
    "review_required": false,
    "last_verified_at": "2026-12-15T00:00:00Z",
    "review_due_at": "2027-12-15T00:00:00Z"
  },
  "new_metadata": {
    "review_required": true,
    "last_verified_at": "2026-12-15T00:00:00Z",
    "review_due_at": "2027-12-15T00:00:00Z"
  },
  "payload": {
    "restriction_action": "none",
    "experimental": true
  },
  "occurred_at": "2027-12-15T00:00:00Z",
  "recorded_at": "2027-12-15T00:00:01Z"
}
```

This event is synthetic.

It illustrates preservation of
historical verification status
while restricting current operation.

---

## 31. Example: Scoped Invalidation

The following example illustrates
a critical restriction affecting
one declared context.

```json
{
  "event_id": "60000000-0000-4000-8000-000000000002",
  "record_id": "10000000-0000-4000-8000-000000000002",
  "event_type": "invalidation",
  "context_id": "CTX-002",
  "previous_validation_status": "verified",
  "new_validation_status": "verified",
  "previous_metabolic_status": "active",
  "new_metabolic_status": "active",
  "previous_state_revision": 6,
  "new_state_revision": 7,
  "trigger": "critical_falsification",
  "reason": "Critical counterevidence invalidates reuse within CTX-002.",
  "policy_id": "VGS-DEFAULT-001",
  "policy_version": "0.1.0",
  "actor": "gate-engine",
  "validation_event_ref": "70000000-0000-4000-8000-000000000001",
  "previous_metadata": null,
  "new_metadata": null,
  "payload": {
    "restriction_action": "block",
    "restriction_id": "RST-0002",
    "scope": {
      "context_id": "CTX-002"
    },
    "component_refs": [],
    "critical_falsification": true,
    "experimental": true
  },
  "occurred_at": "2026-12-15T02:00:00Z",
  "recorded_at": "2026-12-15T02:00:01Z"
}
```

The asset-level status remains active.

Normal reuse within CTX-002
MUST nevertheless be blocked.

This example represents an independent
synthetic scenario, not a continuation
of the previous example.

---

## 32. Example: Restriction Release

A restriction release identifies
a specific earlier restriction.

```json
{
  "event_type": "review_update",
  "context_id": "CTX-002",
  "validation_event_ref": "70000000-0000-4000-8000-000000000002",
  "payload": {
    "restriction_action": "release",
    "restriction_id": "RST-0002",
    "scope": {
      "context_id": "CTX-002"
    },
    "reason": "A new authorized evaluation resolved the original restriction.",
    "experimental": true
  }
}
```

This fragment is not a complete event.

A complete event MUST contain all
required identity, state, revision,
policy, actor, and timestamp fields.

The release MUST reference an existing
restriction belonging to the same record.

The supporting evaluation MUST justify
the release under the applicable policy.

Release does not independently establish
normal reuse eligibility.

---

## 33. State Revision

Every reasoning asset maintains
an operational revision counter.

```text
state_revision
```

The initial revision is zero.

Every committed operational event
MUST increment the revision by one.

```math
n_{new}=n_{previous}+1
```

The reference database constraint is:

```sql
CHECK (
    new_state_revision = previous_state_revision + 1
)
```

The reference uniqueness constraint is:

```sql
UNIQUE (
    entry_id,
    new_state_revision
)
```

### 33.1 Revision Purpose

State revisions support:

- Concurrent update detection
- Decision freshness
- Operational history ordering
- Context restriction changes
- Permission changes
- Review metadata changes

### 33.2 Same-State Events

An event MAY change operational metadata
or scoped restrictions without changing
either status field.

Such an event MUST still advance
state_revision.

Example:

```text
verified / active / revision 6

        scoped restriction added

verified / active / revision 7
```

### 33.3 Content Version Independence

State revision is not the same
as reasoning content version.

```text
asset version = 2
state revision = 15
```

The first identifies reasoning content.

The second identifies the current
operational projection.

### 33.4 Revision Reset

State revision MUST NOT reset
during ordinary lifecycle management.

A new asset record begins
with its own revision zero.

---

## 34. Transactional Integrity

Every lifecycle transition MUST
be committed atomically with
its corresponding event.

The reference transaction sequence is:

```text
BEGIN

Lock current asset record.

Read current operational projection.

Validate expected state revision.

Resolve applicable policy.

Validate transition compatibility.

Evaluate required transition guards.

Insert metabolism event.

Update current operational projection.

Advance state revision.

COMMIT
```

If any step fails:

```text
ROLLBACK
```

### 34.1 Parent Record Lock

Operational updates MUST coordinate
through a parent-record lock
or equivalent transactional mechanism.

### 34.2 Concurrent Updates

Concurrent operations MUST NOT
silently overwrite newer states.

A stale expected revision MUST
produce a conflict result.

### 34.3 Verification Transaction

When a verification decision
changes validation status,
the following MUST be preserved
within an atomic transaction:

- Validation event
- Verification certificate
- Metabolism event
- Updated operational projection

### 34.4 Finalization Transaction

Candidate admission MUST atomically
establish the content finalization boundary
and record its lifecycle event.

### 34.5 Restriction Transaction

Registration of an applicable confirmed
critical falsification MUST atomically
establish its required restriction.

### 34.6 Failed Transaction

A failed transition MUST leave
neither a partial state update
nor an independently committed
transition event.

---

## 35. Event Ordering and Integrity

### 35.1 Authoritative Ordering

Operational event ordering MUST use
state_revision rather than timestamps alone.

Timestamps MAY be affected by
clock differences or delayed reporting.

### 35.2 Event Time

Lifecycle events preserve:

```text
occurred_at
recorded_at
```

The reference representation requires:

```text
occurred_at <= recorded_at
```

### 35.3 Event Identity

Every lifecycle event MUST have
a unique event identifier.

An identical retry MAY be deduplicated.

A conflicting duplicate identifier
MUST be rejected.

### 35.4 Historical Modification

Committed lifecycle events MUST NOT
be modified or deleted through
ordinary application operations.

### 35.5 Corrections

Corrections MUST be represented
through new traceable events
or separately authorized administrative
procedures.

Corrections MUST NOT silently
rewrite previous transition history.

---

## 36. Operational Projection

The current operational projection
is stored in sie_entry.

Relevant fields include:

```text
validation_status
metabolic_status
review_required
last_verified_at
review_due_at
permissions
finalized_at
state_revision
updated_at
```

Scoped restrictions are represented
through metabolism event records.

### 36.1 Projection Consistency

The current projection MUST agree
with the latest committed operational
event and its resulting metadata.

### 36.2 Restriction Evaluation

Active restrictions MUST be resolved
from their establishment and release
events in revision order.

A release MUST NOT apply to an
unrelated restriction identifier.

### 36.3 Projection Reconstruction

An implementation SHOULD support
consistency checking between:

- Current operational projection
- Initial asset state
- Recorded lifecycle events

Complete event-sourced reconstruction
is not mandatory in RAS v0.1 unless
all necessary historical metadata
has been preserved.

### 36.4 Projection Failure

If operational consistency cannot
be established, affected normal reuse
MUST be blocked or deferred.

---

## 37. Permission Lifecycle

Permission changes are operational
state changes.

Permission values include:

```text
normal_reuse
evaluation_reuse
partial_reuse
attribution_required
```

### 37.1 Permission Withdrawal

Withdrawal of normal reuse permission
MUST immediately block affected
future normal reuse authorization.

If the withdrawal applies asset-wide,
an active asset MUST transition
to a compatible non-active state
within the same transaction.

### 37.2 Permission Restoration

Restored permission MUST NOT
automatically restore active status.

A new applicable activation decision
is required.

### 37.3 Evaluation Permission

Evaluation reuse permission
does not independently authorize
normal reuse.

### 37.4 Permission Event

A permission change MUST preserve:

- Previous permission declaration
- New permission declaration
- Authorized actor
- Change reason
- Effective operational revision

Historical permission decisions
MUST remain traceable.

---

## 38. Resource-Aware Lifecycle Management

Continuous verification and maintenance
consume resources.

Lifecycle processing MUST NOT assume
unlimited maintenance capacity.

### 38.1 Priority Factors

Reevaluation priority MAY consider:

- Risk of incorrect reasoning
- Environmental drift
- Dependency impact
- Observation uncertainty
- Expected reuse demand
- Verification cost
- Maintenance cost

### 38.2 Budget Exhaustion

When an applicable maintenance budget
is exhausted, the system MAY:

- Defer reevaluation
- Suspend normal operation
- Maintain stale status
- Request additional resources
- Initiate archival review

Budget exhaustion MUST NOT
automatically clear review requirements.

### 38.3 Utility and Validity

Low expected resource benefit
MUST NOT independently establish
reasoning invalidity.

An asset MAY remain scientifically valid
while being economically unsuitable
for continuous operational maintenance.

### 38.4 RRG and RRAP

RRG MAY provide maintenance
resource allocation policies.

RRAP MAY provide resource
consumption observations.

Lifecycle decisions remain subject
to VGS and authorized governance.

---

## 39. Lifecycle Decision Reason Codes

The reference implementation defines
machine-readable lifecycle reason codes.

| Code | Meaning |
|---|---|
| TRANSITION_ALLOWED | Requested transition permitted |
| TRANSITION_FORBIDDEN | Requested transition not permitted |
| STATE_INCOMPATIBLE | Resulting state combination invalid |
| STATE_CONFLICT | Expected state revision changed |
| ADMISSION_PASSED | Structural admission successful |
| ADMISSION_FAILED | Structural admission unsuccessful |
| VERIFICATION_PASSED | Required verification satisfied |
| VERIFICATION_FAILED | Required verification failed |
| VERIFICATION_INCONCLUSIVE | Evaluation unresolved |
| ACTIVATION_ELIGIBLE | Activation requirements satisfied |
| ACTIVATION_BLOCKED | Activation requirements not satisfied |
| REVIEW_REQUIRED | Mandatory review pending |
| REVIEW_DEADLINE_REACHED | Scheduled review due |
| DRIFT_DETECTED | Relevant environmental change |
| ASSUMPTION_INVALIDATED | Mandatory condition invalidated |
| DEPENDENCY_INVALIDATED | Required dependency unsuitable |
| CRITICAL_FALSIFICATION | Confirmed critical counterevidence |
| SCORE_BELOW_THRESHOLD | Required score insufficient |
| SCORE_UNKNOWN | Required score unavailable |
| INACTIVITY_THRESHOLD | Inactivity review triggered |
| PERMISSION_WITHDRAWN | Required permission removed |
| PERMISSION_RESTORED | Permission restored |
| RESTRICTION_ESTABLISHED | Blocking restriction registered |
| RESTRICTION_RELEASED | Specific restriction resolved |
| ARCHIVAL_APPROVED | Archival authorized |
| OBSOLESCENCE_CONFIRMED | Full-scope invalidation established |
| REACTIVATION_REQUESTED | Reevaluation requested |
| REACTIVATION_ELIGIBLE | Reactivation requirements satisfied |
| CONTENT_REVISION_REQUIRED | New reasoning version required |
| BUDGET_EXHAUSTED | Available resources insufficient |
| POLICY_UNRESOLVED | Required policy unavailable |
| EVALUATION_ERROR | Evaluation process failed |

Reason codes MAY be stored
within the metabolism event payload.

Human-readable explanations
MUST remain available.

---

## 40. Reference Transition Algorithm

The following pseudocode illustrates
the lifecycle control boundary.

```python
def apply_transition(
    repository,
    record_id,
    expected_revision,
    event,
    policy
):
    with repository.transaction():

        asset = repository.lock_entry(record_id)

        if asset is None:
            raise TransitionError("ASSET_NOT_FOUND")

        if policy is None:
            raise TransitionError("POLICY_UNRESOLVED")

        if asset.state_revision != expected_revision:
            raise TransitionError("STATE_CONFLICT")

        existing = repository.find_event(event.event_id)

        if existing is not None:
            if same_event(existing, event):
                return existing

            raise TransitionError("DUPLICATE_EVENT_CONFLICT")

        validate_event_identity(asset, event)

        validate_actor_authorization(event, policy)

        validate_previous_state(asset, event)

        validate_event_type(event)

        validate_validation_transition(
            asset.validation_status,
            event.new_validation_status
        )

        validate_metabolic_transition(
            asset.metabolic_status,
            event.new_metabolic_status
        )

        validate_state_compatibility(
            event.new_validation_status,
            event.new_metabolic_status
        )

        validate_transition_guards(
            asset,
            event,
            policy
        )

        validate_content_finalization(
            asset,
            event
        )

        validate_restriction_operation(
            asset,
            event,
            policy
        )

        validate_resulting_eligibility(
            asset,
            event,
            policy
        )

        if event.new_state_revision != expected_revision + 1:
            raise TransitionError("INVALID_STATE_REVISION")

        repository.insert_metabolism_event(event)

        repository.update_operational_projection(
            record_id=record_id,
            expected_revision=expected_revision,
            event=event
        )

        return event
```

This pseudocode is illustrative.

It is not a complete executable
reference implementation.

Unchanged status fields are permitted
when the event represents a valid
operational metadata or restriction change.

For idempotent retries after a committed
transition, event identity lookup MUST
occur before rejecting a stale expected
revision, or an equivalent retry-resolution
mechanism MUST be provided.

Concurrent identical retries MUST NOT
create additional operational revisions.

---

## 41. Reference Lifecycle Evaluation

The following pseudocode illustrates
a conservative asset-wide maintenance policy.

```python
def evaluate_lifecycle(asset, evaluation, policy):

    if evaluation.policy_unresolved:
        return defer("POLICY_UNRESOLVED")

    if evaluation.confirmed_full_scope_invalidation:
        return recommend(
            "obsolete",
            "OBSOLESCENCE_CONFIRMED"
        )

    if evaluation.asset_wide_critical_falsification:
        return recommend(
            "deprecated",
            "CRITICAL_FALSIFICATION"
        )

    if evaluation.asset_wide_permission_denied:
        return recommend(
            "dormant",
            "PERMISSION_WITHDRAWN"
        )

    if evaluation.mandatory_review_pending:
        return recommend(
            "stale",
            "REVIEW_REQUIRED"
        )

    if evaluation.required_conditions_unknown:
        return recommend(
            "stale",
            "REVIEW_REQUIRED"
        )

    if evaluation.asset_wide_dependency_invalid:
        return recommend(
            "stale",
            "DEPENDENCY_INVALIDATED"
        )

    if evaluation.current_validity is None:
        return defer("SCORE_UNKNOWN")

    if evaluation.current_validity < policy.deprecation_cvs:
        return recommend(
            "deprecated",
            "SCORE_BELOW_THRESHOLD"
        )

    if evaluation.current_validity < policy.activation_cvs:
        return recommend(
            "stale",
            "REVIEW_REQUIRED"
        )

    if evaluation.inactivity_threshold_reached:
        return recommend_review(
            "archived",
            "INACTIVITY_THRESHOLD"
        )

    if asset.metabolic_status == "active":
        return maintain_current_state()

    return request_activation_evaluation()
```

This algorithm produces recommendations
rather than unconditional state mutations.

Every recommendation MUST be processed
through the transition guards and
authorized transition procedure.

The algorithm MUST NOT apply
context-specific CVS values as
asset-wide invalidation decisions.

A deferred result MUST block
affected normal reuse when mandatory
eligibility cannot be established.

---

## 42. Lifecycle Policy Registry

Lifecycle rules are governed by
explicit and versioned policies.

The reference policy identifier is:

```text
VGS-DEFAULT-001
```

The initial policy registry
is maintained in:

```text
registry/verification-policies.json
```

A lifecycle policy SHOULD define:

```json
{
  "policy_id": "VGS-DEFAULT-001",
  "policy_version": "0.1.0",
  "minimum_rs": 0.70,
  "activation_cvs": 0.75,
  "deprecation_cvs": 0.60,
  "review_interval_days": 365,
  "inactivity_archival_years": 3,
  "critical_falsification_override": true,
  "automatic_irreversible_deletion": false,
  "require_reactivation_review": true,
  "experimental": true
}
```

This example illustrates lifecycle-related
policy parameters only.

The complete policy registry
MUST additionally define applicable
verification and observation requirements.

Policy versions MUST NOT be
silently redefined.

Historical transitions MUST preserve
the policy version originally applied.

---

## 43. Lifecycle and Reuse Integration

Normal reuse MUST inspect current
lifecycle conditions.

The following table summarizes
asset-level normal reuse treatment.

| Metabolic Status | Normal Reuse |
|---|---|
| dormant | Blocked |
| active | Conditional eligibility |
| stale | Blocked pending review |
| deprecated | Blocked |
| archived | Blocked |
| obsolete | Blocked |

Only active assets MAY proceed
to normal reuse evaluation.

Active status alone is insufficient.

The reuse engine MUST additionally
inspect:

- Current validation status
- Applicable certificate
- Current permissions
- Required assumptions
- Required dependencies
- Review deadlines
- Context-specific restrictions
- Component-specific restrictions
- Applicable VGS requirements

Controlled evaluation reuse is governed
by its separate evaluation policy.

---

## 44. Lifecycle and Metabolism Integration

The lifecycle protocol defines
which state changes are permitted.

The metabolism protocol defines
how maintenance operations are
identified, prioritized, and evaluated.

These responsibilities MUST remain distinct.

```text
Observation
    |
    v
Metabolism Evaluation
    |
    v
Lifecycle Recommendation
    |
    v
Transition Guard Evaluation
    |
    v
Authorized Transition
    |
    v
Metabolism Event
    |
    v
Updated Operational Projection
```

The metabolism engine MUST NOT
directly overwrite operational states
outside the authorized lifecycle
transition mechanism.

---

## 45. External Interoperability

The lifecycle protocol is designed
to interoperate with related
Kazene research specifications.

| Framework | Intended Responsibility |
|---|---|
| Structural DNA | Preserve reasoning content identity |
| RTL | Evaluate reasoning structure and dependencies |
| VGS | Verify eligibility |
| RRG | Allocate maintenance resources |
| RRAP | Record maintenance resource observations |
| RCV Ledger | Preserve circulation observations |
| RAS | Maintain lifecycle and asset history |
| SIE | Future reasoning ecosystem infrastructure |

External integration is optional
in RAS v0.1.

The lifecycle engine MUST remain
capable of standalone rule-based
transition validation.

Unverified external interoperability
MUST NOT be described as established.

---

## 46. Security and Governance

### 46.1 Authorized Actors

Lifecycle transitions MUST be
performed through authorized
operational procedures.

A reasoning asset MUST NOT
modify its own eligibility policy
merely through its stored content.

### 46.2 Policy Authority

The gate engine MUST NOT grant itself
permission to redefine mandatory
verification conditions.

### 46.3 Transition Authority

An actor requesting a transition
does not independently establish
authorization for that transition.

### 46.4 Untrusted Content

Reasoning content and evidence
MUST be treated as untrusted data.

They MUST NOT automatically become
state-transition instructions.

### 46.5 Administrative Exceptions

Applicable privacy, legal, or security
requirements MAY require controlled
administrative removal.

Such operations are outside
ordinary reasoning metabolism.

### 46.6 Production Boundary

RAS v0.1 does not establish
production-grade authentication,
tamper-proof storage, or distributed
authorization infrastructure.

---

## 47. Prohibited Operations

A conforming lifecycle implementation MUST NOT:

1. Activate an unverified asset for normal reuse.
2. Treat verified status as permanent eligibility.
3. Commit incompatible state combinations.
4. Bypass mandatory transition guards.
5. Activate obsolete reasoning directly.
6. Activate archived reasoning directly.
7. Activate deprecated reasoning directly.
8. Activate stale reasoning directly.
9. Erase previous verification certificates.
10. Rewrite finalized reasoning content.
11. Reassign history to a newer version.
12. Clear unresolved mandatory review without evaluation.
13. Ignore applicable critical falsification.
14. Override mandatory failures using numerical scores.
15. Treat inactivity as proof of falsity.
16. Treat low resource benefit as scientific invalidity.
17. Apply narrow contextual invalidation universally.
18. Release unrelated restrictions.
19. Restore permission as automatic activation.
20. Reset state revisions during ordinary operation.
21. Commit state changes without lifecycle events.
22. Commit lifecycle events without corresponding updates.
23. Silently overwrite concurrent operational changes.
24. Count repeated event delivery as independent transitions.
25. Perform automatic irreversible metabolic deletion.
26. Treat evaluation errors as confirmed reasoning falsity.
27. Transfer verification eligibility to a new version.
28. Allow stored reasoning content to authorize state changes.

---

## 48. Minimum Validation Cases

| Test ID | Scenario | Expected Result |
|---|---|---|
| LC-T001 | New asset registered | Draft and dormant |
| LC-T002 | Complete draft admitted | Candidate and dormant |
| LC-T003 | Incomplete draft admitted as candidate | Reject |
| LC-T004 | Candidate enters review | Accept |
| LC-T005 | Review passes verification | Verified |
| LC-T006 | Review fails mandatory condition | Rejected |
| LC-T007 | Evaluation process error | Preserve inconclusive result |
| LC-T008 | Draft directly becomes verified | Reject |
| LC-T009 | Candidate directly becomes active | Reject |
| LC-T010 | Verified dormant asset passes activation | Accept |
| LC-T011 | Verified asset without certificate activated | Reject |
| LC-T012 | Active asset enters mandatory review | Atomically restrict |
| LC-T013 | Review and active state combination | Reject |
| LC-T014 | Verified and stale state combination | Accept |
| LC-T015 | Verified and deprecated state combination | Accept |
| LC-T016 | Review deadline reached | Block normal reuse |
| LC-T017 | Deadline reached before scheduler updates status | Block normal reuse |
| LC-T018 | Unknown required score | Block or defer |
| LC-T019 | CVS equals 0.75 | Evaluate activation guards |
| LC-T020 | CVS equals 0.60 | Require reevaluation |
| LC-T021 | CVS below 0.60 | Deprecation candidate |
| LC-T022 | Critical falsification with high CVS | Restrict |
| LC-T023 | Scoped critical falsification | Block affected context |
| LC-T024 | Full-scope invalidation | Evaluate obsolete transition |
| LC-T025 | Inactivity alone produces obsolete status | Reject |
| LC-T026 | Authorized archival | Accept |
| LC-T027 | Archival deletes historical content | Reject |
| LC-T028 | Dormant asset passes activation | Accept |
| LC-T029 | Stale directly becomes active | Reject |
| LC-T030 | Deprecated directly becomes active | Reject |
| LC-T031 | Archived directly becomes active | Reject |
| LC-T032 | Obsolete directly becomes active | Reject |
| LC-T033 | Archived enters authorized reevaluation | Accept |
| LC-T034 | Obsolete enters exceptional review | Evaluate guards |
| LC-T035 | Valid staged reactivation | Accept |
| LC-T036 | Reactivation modifies finalized reasoning | Require new version |
| LC-T037 | New version inherits active status | Reject |
| LC-T038 | Mandatory dependency invalidated | Block affected reuse |
| LC-T039 | Dependency propagation incomplete | Check dependency directly |
| LC-T040 | Normal reuse permission withdrawn | Block |
| LC-T041 | Permission restored without activation | Remain non-active |
| LC-T042 | Valid scoped restriction added | Advance revision |
| LC-T043 | Restriction release references unknown restriction | Reject |
| LC-T044 | Valid restriction release | Record release |
| LC-T045 | Release attempts to clear unrelated restriction | Reject |
| LC-T046 | State revision increment equals one | Accept |
| LC-T047 | State revision skipped | Reject |
| LC-T048 | State revision reset | Reject |
| LC-T049 | Concurrent conflicting transition | Detect conflict |
| LC-T050 | State update without event | Reject |
| LC-T051 | Event insertion without required projection update | Reject transaction |
| LC-T052 | Failed transition transaction | Roll back |
| LC-T053 | Duplicate event retry | Deduplicate |
| LC-T054 | Conflicting duplicate event | Reject |
| LC-T055 | Historical event modification | Reject |
| LC-T056 | Historical certificate erased by restriction | Reject |
| LC-T057 | Maintenance budget exhausted | Defer or restrict |
| LC-T058 | Budget exhaustion clears mandatory review | Reject |
| LC-T059 | Negative resource benefit creates obsolete status | Reject |
| LC-T060 | Context mismatch creates scoped restriction | Accept |
| LC-T061 | Context restriction leaves global active status | Accept conditionally |
| LC-T062 | Unknown restriction scope | Block affected reuse |
| LC-T063 | Automatic irreversible deletion | Reject |
| LC-T064 | Unauthorized actor requests activation | Reject |
| LC-T065 | Gate engine modifies its own policy without authority | Reject |
| LC-T066 | Same-state permission event | Advance revision |
| LC-T067 | Same-state restriction event | Advance revision |
| LC-T068 | Operational projection inconsistent with history | Block reuse |
| LC-T069 | Verification history retained after rejection | Accept |
| LC-T070 | Archived asset inspected historically | Allow if authorized |

These cases define expected behavior.

They do not represent completed
implementation or empirical test results.

---

## 49. Enforcement Architecture

Lifecycle requirements are enforced
through multiple layers.

| Requirement | Enforcement Layer |
|---|---|
| Valid enum values | PostgreSQL / JSON Schema |
| State compatibility | PostgreSQL / lifecycle validator |
| Transition graph | Transactional lifecycle validator |
| Mandatory gate evaluation | VGS |
| Certificate association | PostgreSQL / validator |
| Revision arithmetic | PostgreSQL |
| Unique operational revision | PostgreSQL |
| Finalized content protection | Database triggers |
| Event immutability | Database triggers / authorized roles |
| Atomic transition | Transactional implementation |
| Scope comparison | Lifecycle / VGS evaluator |
| Context restriction resolution | Transactional application logic |
| Policy resolution | Registry validator |
| Decision freshness | Reuse evaluator |
| Actor authorization | Authorized application layer |

Application-level enforcement MUST NOT
be presented as a database-level guarantee.

A direct database write path that bypasses
mandatory lifecycle requirements MUST NOT
be described as conforming.

---

## 50. Reference Implementation Files

```text
reasoning-asset-store/
├── specs/
│   ├── lifecycle-protocol.md
│   ├── verification-gate-v0.1.md
│   ├── metabolism-protocol.md
│   └── validity-model.md
│
├── schemas/
│   ├── reasoning-object.schema.json
│   ├── validation-event.schema.json
│   └── metabolism-event.schema.json
│
├── registry/
│   └── verification-policies.json
│
├── sql/
│   ├── schema.sql
│   ├── constraints.sql
│   └── views.sql
│
├── examples/
│   ├── candidate-asset.json
│   ├── active-asset.json
│   ├── dormant-asset.json
│   ├── stale-asset.json
│   ├── deprecated-asset.json
│   ├── expired-asset.json
│   ├── obsolete-asset.json
│   ├── reactivated-asset.json
│   ├── metabolism-event.json
│   ├── critical-falsification.json
│   └── invalid-transition.json
│
├── scripts/
│   ├── evaluate_gate.py
│   └── evaluate_metabolism.py
│
└── tests/
    ├── test_database.py
    ├── test_verification_gate.py
    └── test_metabolism.py
```

The expired-asset example represents
an asset with an expired review or
eligibility condition.

It does not introduce an additional
expired metabolic enumeration value.

The listed files represent the planned
reference implementation.

---

## 51. Conformance Requirements

A conforming lifecycle implementation MUST:

- Maintain independent validation and metabolic states.
- Enforce state compatibility.
- Enforce explicit transition graphs.
- Evaluate mandatory transition guards.
- Preserve the initial state of new versions.
- Protect finalized reasoning content.
- Preserve historical verification records.
- Support scoped restrictions.
- Preserve restriction establishment and release history.
- Enforce mandatory review deadlines.
- Prevent unauthorized activation.
- Prevent direct reactivation of restricted states.
- Maintain operational state revisions.
- Detect conflicting concurrent changes.
- Commit transitions and events atomically.
- Preserve committed lifecycle history.
- Distinguish scientific validity from operational utility.
- Respect authorized resource boundaries.
- Prevent automatic irreversible metabolic deletion.
- Document implementation limitations.

Lifecycle conformance does not
independently establish scientific
validity or full RAS conformance.

---

## 52. Research Limitations

The lifecycle model remains experimental.

The following issues require
implementation and empirical evaluation:

- Domain-specific validity lifetimes
- Appropriate review intervals
- Context-specific restriction semantics
- Dependency invalidation propagation
- Transition policy calibration
- Maintenance resource allocation
- Reactivation effectiveness
- Long-term history preservation
- Concurrent state management
- Large-scale lifecycle evaluation
- Lifecycle stability under changing observations

The protocol does not establish
that every reasoning domain can
be adequately represented by
the initial state model.

---

## 53. Future Extensions

Potential extensions include:

- Formal lifecycle policy languages
- Domain-specific transition profiles
- Risk-aware review scheduling
- Context-specific activation projections
- Automated environmental drift interfaces
- Distributed verification observations
- Independent evaluator governance
- Component-level lifecycle management
- Low-cost archival storage
- Resource-aware reactivation scheduling
- Formal state-machine verification
- Distributed lifecycle synchronization

Future extensions MUST preserve
the invariant core of RAS.

---

## 54. Design Declaration

Reasoning does not remain valid
merely because it survives in storage.

Verification records the conditions
under which reasoning was accepted.

Activation determines whether
reasoning may enter operational use.

Metabolism evaluates whether
that use should continue.

Archival preserves history.

Invalidation protects future reasoning.

Reactivation allows previously
restricted reasoning to be evaluated again.

The lifecycle of reasoning is not
a one-way path from creation to deletion.

It is a controlled cycle of preservation,
verification, application, restriction,
reevaluation, and inheritance.

The objective is not permanent activation.

The objective is sustainable validity.

---

## Kazene Research Institute

### Reasoning Asset Lifecycle Protocol v0.1

**Preserve the History.**

**Verify the Conditions.**

**Control the Transitions.**

**Maintain the Validity.**

**Reactivate with Evidence.**

---

End of Specification.
