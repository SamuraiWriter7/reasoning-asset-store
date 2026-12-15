
# Reasoning Metabolism Protocol

## RAS v0.1 — Sustainable Reasoning Asset Management

### Generation, Assimilation, Decomposition, Repair, Selection, and Reactivation

---

## 0. Specification Metadata

| Field | Value |
|---|---|
| Specification | Reasoning Metabolism Protocol |
| Abbreviation | RMP |
| Version | 0.1.0 |
| Status | Experimental Draft |
| Date | 2026-12-15 |
| Parent Architecture | Reasoning Asset Store (RAS) |
| Parent Framework | Reasoning Management System (RMS) |
| Control Protocol | Verification Gate Specification (VGS) |
| Metabolic Functions | 6 |
| Implementation | Python / JSON / PostgreSQL |
| Organization | Kazene Research Institute |

This specification inherits the normative terminology
and invariant core defined in:

- `ras-v0.1.md`
- `reasoning-object.md`
- `data-model.md`
- `reuse-protocol.md`
- `lifecycle-protocol.md`
- `verification-gate-v0.1.md`
- `verification-certificate.md`
- `validity-model.md`

---

## 1. Purpose

The Reasoning Metabolism Protocol defines
the continuous maintenance architecture
of Reasoning Asset Store.

Conventional knowledge repositories
primarily emphasize accumulation.

RAS additionally considers whether
stored reasoning remains:

- Structurally intact.
- Supported by applicable evidence.
- Suitable for current conditions.
- Eligible for operational reuse.
- Economically sustainable to maintain.
- Available for future reevaluation.

Reasoning metabolism manages the relationship
between accumulated reasoning assets,
changing environments, verification resources,
and operational demand.

The objective is not unlimited accumulation.

The objective is sustainable reasoning validity.

Reasoning metabolism is an engineering abstraction.

It does not imply biological life,
consciousness, or autonomous intelligence.

---

## 2. Fundamental Principles

### RMP-01: Preservation Before Destruction

Reasoning assets SHOULD remain historically
preserved when their operational usefulness
declines.

### RMP-02: Continuous Eligibility

Historical verification MUST NOT establish
permanent reuse eligibility.

### RMP-03: Contextual Selection

Selection MUST preserve the applicability
scope of its supporting evaluation.

### RMP-04: Mandatory Gate Priority

Mandatory VGS restrictions MUST override
resource or utility considerations.

### RMP-05: Resource Awareness

Metabolic processing MUST operate within
authorized resource boundaries.

### RMP-06: Controlled Repair

Substantive changes to finalized reasoning
MUST create a new asset version.

### RMP-07: Historical Integrity

Metabolic operations MUST NOT silently
rewrite historical observations.

### RMP-08: Conditional Reactivation

Restricted reasoning MUST undergo
applicable reevaluation before reactivation.

### RMP-09: Inactivity Is Not Invalidity

Extended inactivity MUST NOT independently
establish scientific falsity.

### RMP-10: Utility Is Not Truth

Resource efficiency and scientific validity
MUST remain distinguishable.

### RMP-11: Explicit Governance

Metabolic recommendations MUST pass
authorized lifecycle transition controls.

### RMP-12: Bounded Processing

Maintenance operations MUST have
defined resource and termination conditions.

### RMP-13: Unknown Preservation

Unresolved evaluation information MUST NOT
be converted into favorable eligibility.

### RMP-14: No Automatic Irreversible Deletion

Ordinary reasoning metabolism MUST NOT
automatically destroy reasoning history.

### RMP-15: No Autonomous Policy Expansion

A metabolism engine MUST NOT expand
its own authority or redefine its
evaluation policies without authorization.

---

## 3. Scope

### 3.1 Included

The protocol defines:

- Reasoning generation and registration.
- Assimilation through verification and reuse.
- Structural decomposition.
- Reasoning repair and version revision.
- Operational selection.
- Controlled reactivation.
- Review triggers.
- Environmental drift handling.
- Dependency invalidation.
- Maintenance prioritization.
- Verification resource allocation.
- Resource accounting.
- Repository health evaluation.
- Metabolic event persistence.
- Termination and recovery conditions.

### 3.2 Excluded

RAS v0.1 does not require:

- Autonomous scientific discovery.
- Autonomous reasoning generation.
- Unrestricted self-modification.
- Autonomous environmental monitoring.
- Automatic semantic truth determination.
- Distributed metabolic consensus.
- Continuous background execution.
- Automatic financial settlement.
- Automatic irreversible asset deletion.
- Biological or consciousness simulation.

The MVP supports explicit, bounded,
rule-based metabolic evaluation.

---

## 4. Architectural Position

```text
SIE
Super Intelligence Encyclopedia
    |
    v
RMS
Reasoning Management System
    |
    v
RAS
Reasoning Asset Store
    |
    +-- Reasoning Object
    +-- Structural Relationships
    +-- Reuse Engine
    +-- Verification Gate
    +-- Validity Model
    +-- Lifecycle Engine
    |
    +-- Reasoning Metabolism
        |
        +-- Observation
        +-- Prioritization
        +-- Resource Allocation
        +-- Reevaluation
        +-- Selection
        +-- Reactivation
```

Reasoning metabolism operates within RAS.

It does not require a separate repository
or additional core database tables.

The existing eleven-table persistence
architecture remains the reference MVP.

---

## 5. Architectural Responsibilities

| Component | Responsibility |
|---|---|
| Reasoning Object | Represent reasoning assets |
| Structural DNA | Preserve explicit reasoning structure |
| Reuse Protocol | Evaluate and record reasoning reuse |
| VGS | Evaluate verification and eligibility |
| Validity Model | Calculate evaluation metrics |
| Lifecycle Protocol | Control state transitions |
| Metabolism Protocol | Coordinate maintenance operations |
| RRG | Allocate authorized resources |
| RRAP | Record resource observations |
| RCV Ledger | Preserve circulation observations |

The metabolism engine coordinates maintenance.

It MUST NOT replace VGS, the lifecycle engine,
or authorized policy maintainers.

---

## 6. Three Reasoning Lifetimes

RAS distinguishes three forms
of reasoning lifetime.

### 6.1 Storage Lifetime

Storage lifetime represents the period
during which a reasoning record remains
preserved and accessible under applicable
retention and access policies.

Archived and obsolete assets MAY retain
substantial historical value.

### 6.2 Validity Lifetime

Validity lifetime represents the conditions
and periods during which reasoning remains
applicable under a declared evaluation policy.

Validity lifetime is context-dependent.

It is not necessarily continuous.

An asset may become unsuitable and later
become applicable again.

### 6.3 Utility Lifetime

Utility lifetime represents the period
during which maintaining or reusing
reasoning provides sufficient operational,
scientific, historical, or safety value.

Utility MAY decline independently
of scientific validity.

### 6.4 Lifetime Independence

```text
Storage lifetime
    != Validity lifetime
    != Utility lifetime
```

A reasoning asset MAY remain:

- Stored but unsuitable.
- Valid but operationally inactive.
- Useful for research but invalid for normal reuse.
- Historically valuable but expensive to maintain.

No universal lifetime ordering is required.

---

## 7. Dual-State Metabolic Model

The metabolism protocol inherits
the RAS dual-state architecture.

### 7.1 Validation Status

```text
draft
candidate
review
verified
rejected
```

### 7.2 Metabolic Status

```text
dormant
active
stale
deprecated
archived
obsolete
```

### 7.3 State Interpretation

| Metabolic Status | Metabolic Meaning |
|---|---|
| dormant | Preserved without normal activation |
| active | Available for conditional normal reuse evaluation |
| stale | Mandatory reevaluation required |
| deprecated | Normal operational use restricted |
| archived | Excluded from default operational discovery |
| obsolete | Supported invalidation across declared applicability |

All state combinations and transitions
MUST conform to:

`lifecycle-protocol.md`

### 7.4 State Independence

A reasoning asset MAY retain verified
validation status while its metabolic
status becomes stale or deprecated.

Its historical certificates MUST remain
unchanged.

Current reuse eligibility MUST be
evaluated independently.

---

## 8. Six Metabolic Functions

RAS defines six logical metabolic functions.

| Function | Responsibility |
|---|---|
| Generation | Introduce reasoning assets |
| Assimilation | Evaluate and incorporate reasoning |
| Decomposition | Identify potentially reusable components |
| Repair | Correct or revise reasoning |
| Selection | Maintain, restrict, or archive reasoning |
| Reactivation | Restore eligibility through reevaluation |

These functions are not additional
PostgreSQL enumeration values.

They describe logical maintenance operations.

A reasoning asset is not required to pass
through all six functions sequentially.

---

## 9. Generation

### 9.1 Definition

Generation introduces a new reasoning
asset or a new version of an existing asset.

### 9.2 Generation Sources

Reasoning MAY originate from:

- Human research.
- Human-AI collaboration.
- AI-generated proposals.
- Existing reasoning decomposition.
- Failure analysis.
- New empirical observations.
- Revision of earlier reasoning.
- External reasoning imports.

### 9.3 Registration Requirements

New reasoning MUST preserve:

- Logical asset identity.
- Exact record identity.
- Version.
- Problem statement.
- Explicit reasoning structure.
- Assumptions.
- Conclusion.
- Applicability.
- Failure conditions.
- Provenance.
- Permissions.

Incomplete content MAY remain draft
subject to minimum registration requirements.

### 9.4 Initial Lifecycle State

Every newly generated record MUST begin with:

```text
validation_status = draft

metabolic_status = dormant

state_revision = 0
```

### 9.5 Generation Boundary

Generation does not establish:

- Scientific correctness.
- Verification success.
- Operational eligibility.
- Independent evidence.
- Ownership or royalty entitlement.

### 9.6 Resource Boundary

Generation MUST remain within
authorized task and resource limits.

The metabolism engine MUST NOT generate
unlimited new reasoning merely to increase
repository size.

---

## 10. Assimilation

### 10.1 Definition

Assimilation is the controlled incorporation
of reasoning into the usable asset population.

### 10.2 Assimilation Sequence

```text
Draft Registration
        |
        v
Admission Gate
        |
        v
Candidate Finalization
        |
        v
Verification
        |
        v
Controlled Evaluation, if required
        |
        v
Standard Verification
        |
        v
Activation Gate
        |
        v
Operational Reuse
```

### 10.3 Assimilation Requirements

Assimilation MUST evaluate:

- Structural completeness.
- Evidence sufficiency.
- Reproducibility.
- Falsification resistance.
- Usage reliability.
- Context compatibility.
- Applicable permissions.
- Required observations.

### 10.4 Bootstrap Assimilation

Assets lacking initial eligible usage
observations MAY undergo bootstrap evaluation.

Bootstrap eligibility permits only
authorized controlled evaluation use.

Normal activation requires a separate
standard evaluation and activation decision.

### 10.5 Assimilation Failure

Failed assimilation MUST NOT automatically
destroy the asset.

The asset MAY remain available as:

- A research hypothesis.
- A rejected reasoning record.
- A documented failure.
- A counterexample.
- A candidate for later reevaluation.

### 10.6 Assimilation Feedback

Successful assimilation MUST NOT eliminate
future review requirements.

Operational reuse outcomes contribute
to subsequent VGS evaluations.

---

## 11. Decomposition

### 11.1 Definition

Decomposition identifies potentially
reusable components within a reasoning asset.

### 11.2 Decomposition Targets

Potential components include:

- Reasoning steps.
- Assumption structures.
- Analytical procedures.
- Mathematical expressions.
- Evidence relationships.
- Boundary-condition analyses.
- Failure-detection procedures.
- Decision structures.

### 11.3 Component Identity

A component MUST identify its origin through:

```text
record_id + step_no
```

### 11.4 Dependency Closure

A decomposed component MUST preserve
its required inputs, assumptions,
evidence, and reasoning dependencies.

A component MUST NOT be treated
as independently reusable merely
because it can be extracted.

### 11.5 Derived Reasoning Asset

An independently registered component
MUST receive a new reasoning record.

When it forms a distinct logical asset,
it MUST receive a new asset_id.

Its origin SHOULD be preserved through:

```text
derived_from
```

relationships.

### 11.6 Verification Independence

A decomposed asset MUST undergo
its own applicable verification.

The originating asset's certificate
MUST NOT be transferred automatically.

### 11.7 Restriction Inheritance

Decomposition MUST NOT bypass applicable
critical falsification or reuse restrictions.

If an extracted component is claimed
to remain valid independently,
that independence MUST be evaluated.

### 11.8 Decomposition Is Not Deletion

Decomposition MUST NOT destroy or modify
the finalized originating reasoning asset.

---

## 12. Repair

### 12.1 Definition

Repair addresses identified defects,
unsupported assumptions, outdated conditions,
or unsuitable reasoning structures.

### 12.2 Repair Triggers

Repair MAY be requested following:

- Confirmed structural defects.
- Reproduction failures.
- Relevant counterexamples.
- New supporting evidence.
- Invalid assumptions.
- Dependency changes.
- Changed applicability conditions.
- Repeated reasoning reuse failures.

### 12.3 Operational Repair

Operational repair addresses mutable
management information without changing
finalized reasoning content.

Examples:

- Correcting review scheduling through
  an authorized event.
- Updating permitted reuse conditions.
- Resolving a documented restriction.
- Restoring a consistent operational projection.

Operational repair MUST preserve
event traceability and lifecycle constraints.

### 12.4 Substantive Repair

Substantive repair changes reasoning content.

Examples:

- Modifying a reasoning step.
- Replacing a mandatory assumption.
- Changing the conclusion.
- Altering embedded evidence.
- Changing a required dependency.
- Expanding the declared applicability.

Substantive repair MUST create
a new reasoning record.

### 12.5 Version Creation

```text
Logical Asset A

Version 1
    |
    | identified reasoning defect
    |
    v
Version 2
    draft / dormant
```

Version 1 MUST remain historically preserved
subject to applicable retention obligations.

Version 2 MUST undergo independent
admission and verification.

### 12.6 Repair Is Not Historical Rewriting

Historical certificates, usage observations,
and metabolism events MUST NOT be reassigned
to the repaired version.

### 12.7 Repair Budget

Repair MAY be deferred when its authorized
resource budget is unavailable.

The existing restriction MUST remain
effective until appropriately resolved.

---

## 13. Selection

### 13.1 Definition

Selection determines whether a reasoning
asset should remain operationally active,
undergo reevaluation, become dormant,
be restricted, or enter archival preservation.

### 13.2 Selection Factors

Selection MAY consider:

- Mandatory gate results.
- Current validity.
- Evidence sufficiency.
- Environmental compatibility.
- Dependency conditions.
- Review requirements.
- Reuse demand.
- Resource expenditure.
- Historical importance.
- Scientific or safety value.

### 13.3 Selection Recommendations

The metabolism engine MAY produce:

```text
maintain
review
dormancy
deprecation
archival
invalidation
reactivation_review
content_revision
```

These values correspond to the
VGS metabolism recommendation vocabulary.

They are not direct database state mutations.

### 13.4 Selection Authority

Every state-changing recommendation
MUST pass the lifecycle transition guards.

### 13.5 Selection Is Not Truth Ranking

Selection determines operational treatment.

It MUST NOT establish scientific truth
through popularity, resource consumption,
or reuse frequency alone.

### 13.6 Negative Results

Failed reasoning MAY remain valuable
as a documented warning or counterexample.

Selection SHOULD preserve such value
when consistent with retention policies.

---

## 14. Reactivation

### 14.1 Definition

Reactivation restores operational eligibility
after dormancy, restriction, archival,
or supported invalidation.

### 14.2 Reactivation Triggers

Reactivation MAY be requested when:

- New evidence becomes available.
- A previous evaluation error is resolved.
- Environmental conditions become suitable.
- Required dependencies are restored.
- Appropriate permissions are restored.
- New operational demand appears.
- Maintenance resources become available.

### 14.3 Standard Reactivation Path

```text
Restricted or Archived Asset
        |
        v
Authorized Reactivation Review
        |
        v
Current Verification
        |
        v
Explicit Restriction Resolution
        |
        v
Verified / Dormant
        |
        v
Activation Gate
        |
        v
Verified / Active
```

The exact intermediate transitions
MUST follow the lifecycle protocol.

### 14.4 Obsolete Asset Boundary

An obsolete asset MUST NOT become
active directly.

Exceptional reevaluation requires
evidence that its previous full-scope
invalidation may have been erroneous
or no longer applies to its original
declared conditions.

### 14.5 Reactivation and Revision

If reactivation requires substantive
reasoning modification, the operation
MUST create a new version instead.

### 14.6 Historical Restriction Preservation

Reactivation MUST NOT erase
the original restriction history.

Restriction release requires an explicit
and authorized lifecycle event.

---

## 15. Metabolism Control Loop

```mermaid
flowchart TD
    A[Reasoning Asset Population] --> B[Collect Observations]
    B --> C[Detect Mandatory Restrictions]
    C --> D[Evaluate Maintenance Triggers]
    D --> E[Prioritize Maintenance]
    E --> F[Allocate Resources]
    F --> G[Perform Bounded Evaluation]
    G --> H[Generate Recommendation]
    H --> I[Lifecycle Transition Guards]
    I --> J[Commit Authorized Operation]
    J --> K[Record Metabolism Event]
    K --> A

    C -->|Critical Finding| R[Immediate Scoped Restriction]
    R --> K

    F -->|Budget Unavailable| S[Defer Evaluation]
    S --> T[Preserve Existing Restrictions]
```

The control loop MAY operate through
explicit invocation or an authorized
maintenance schedule.

Continuous background execution is not
required by RAS v0.1.

---

## 16. Observation Sources

The metabolism engine MAY consume
observations from:

| Source | Observation |
|---|---|
| sie_entry | Current asset projection |
| sie_assumption | Declared assumptions |
| sie_entry_link | Structural dependencies |
| sie_validation_event | Verification observations |
| sie_usage | Reuse outcomes and costs |
| sie_metabolism_event | Previous operational transitions |
| Policy registry | Evaluation requirements |
| Formula registry | Calculation semantics |
| Evidence registry | Evidence evaluation profiles |

External RRAP or RCV Ledger observations
MAY be imported when compatible.

Imported observations MUST preserve
identity and provenance.

Duplicate delivery MUST NOT inflate
evaluation populations.

---

## 17. Metabolic Trigger Model

The reference trigger categories include:

| Trigger | Meaning |
|---|---|
| review_deadline | Scheduled reevaluation required |
| environment_drift | Relevant environment changed |
| assumption_change | Declared condition changed |
| dependency_invalidation | Mandatory dependency restricted |
| new_evidence | Supporting evidence available |
| counterevidence | Contradicting evidence available |
| critical_falsification | Confirmed critical defect |
| reuse_failure | Relevant unsuccessful reuse |
| inactivity | Extended absence of executed reuse |
| budget_exhaustion | Maintenance resources exhausted |
| permission_change | Operational permission changed |
| policy_change | Applicable evaluation policy changed |
| archival_request | Authorized archival requested |
| reactivation_request | Authorized reevaluation requested |

Trigger detection MUST remain distinct
from scientific evaluation and state
transition authorization.

A trigger MAY request investigation
without independently establishing
a resulting state.

---

## 18. Verification Aging

The reference default policy uses:

```text
review_interval_days = 365
```

### 18.1 Review Age

```math
A_{review}=t-t_{last\ verified}
```

### 18.2 Review Age Index

```math
RAI=
\frac{A_{review}}{T_{review}}
```

Where T_review is a positive
policy-defined review interval.

### 18.3 Interpretation

| RAI | Meaning |
|---|---|
| RAI < 1 | Reference review interval not yet reached |
| RAI >= 1 | Reference review interval reached or exceeded |
| null | Required temporal information unavailable |

RAI is a maintenance indicator.

It is not a reasoning validity score.

### 18.4 Deadline Enforcement

An applicable mandatory review deadline
MUST block or defer normal reuse.

This requirement applies even if
maintenance processing has not yet
changed the stored metabolic status.

### 18.5 Domain-Specific Aging

Review intervals MAY differ between:

- Mathematical reasoning.
- Engineering procedures.
- Legal reasoning.
- Economic observations.
- Technical specifications.
- Experience-based principles.

The 365-day interval is an experimental
default rather than a universal validity lifetime.

---

## 19. Inactivity Management

The reference default policy proposes:

```text
inactivity_archival_years = 3
```

The threshold represents three calendar years.

The implementation MUST define a
consistent calendar arithmetic policy,
including leap-day handling.

### 19.1 Inactivity Reference Time

The reference policy uses:

1. Most recent known executed reuse time,
   when available.
2. finalized_at for a never-used finalized asset.
3. created_at for a never-used unfinalized draft.

Missing usage history MUST NOT
be treated as a known absence of reuse.

### 19.2 Inactivity Recommendations

Extended inactivity MAY trigger:

- Demand reevaluation.
- Maintenance priority reduction.
- Dormancy review.
- Archival review.

### 19.3 Inactivity Boundary

Inactivity MUST NOT independently:

- Reduce RS.
- Reduce FR.
- Reduce EV.
- Reduce UR.
- Establish scientific falsity.
- Establish obsolete status.

### 19.4 Archival Approval

An inactivity threshold generates
an archival review candidate.

It MUST NOT automatically authorize
irreversible deletion.

---

## 20. Environmental Drift

Environmental drift describes changes
that MAY affect reasoning applicability.

### 20.1 Compatibility Change

```math
\Delta C=C(t_2,c)-C(t_1,c)
```

### 20.2 Validity Change

```math
\Delta CVS=CVS(t_2,c)-CVS(t_1,c)
```

### 20.3 Drift Magnitude

An optional descriptive indicator is:

```math
D_C=|\Delta C|
```

D_C represents the magnitude of
a measured compatibility change.

It MUST NOT independently establish
the cause of environmental drift.

### 20.4 Example

```text
VQS = 0.842

Previous compatibility = 1.00
Current compatibility  = 0.70

Previous CVS = 0.842
Current CVS  = 0.5894

Delta C   = -0.30
Delta CVS = -0.2526

Drift magnitude = 0.30
```

The current score enters the
reference deprecation candidate region.

The affected scope MUST be evaluated
before any asset-wide transition.

### 20.5 Monitoring Boundary

The MVP does not require autonomous
detection of environmental changes.

Drift observations MAY be supplied
by authorized human or external evaluators.

---

## 21. Dependency Metabolism

Reasoning assets MAY rely on
other reasoning assets.

```text
Asset A
    |
    depends_on
    |
Asset B
    |
    depends_on
    |
Asset C
```

### 21.1 Dependency Invalidation

When a mandatory dependency becomes
unsuitable, affected dependent reasoning
MUST undergo appropriate evaluation.

### 21.2 Propagation

Propagation MAY produce:

- Mandatory review requests.
- Context-specific restrictions.
- Stale status recommendations.
- Deprecation recommendations.
- Content revision requests.

### 21.3 Bounded Traversal

Dependency propagation MUST be:

- Cycle-safe.
- Version-specific.
- Scope-aware.
- Resource-bounded.

### 21.4 Deferred Propagation

When resource limits prevent complete
propagation, unresolved dependent assets
MUST NOT be assumed eligible.

Current reuse checks MUST inspect
required dependency conditions directly.

### 21.5 Replacement Boundary

A newer dependency version MUST NOT
silently replace a finalized dependency.

Substantive dependency replacement
requires an appropriate new reasoning version.

---

## 22. Critical Metabolic Override

Confirmed applicable critical falsification
MUST receive immediate operational treatment.

### 22.1 Mandatory Restriction

```math
CF(a,t,c)=true
\Rightarrow E(a,t,c)=0
```

Affected normal reuse MUST be blocked.

### 22.2 Score Independence

Critical restriction applies regardless of:

- RS.
- FR.
- EV.
- UR.
- VQS.
- CVS.
- Reuse demand.
- Resource efficiency.
- Historical importance.

### 22.3 Resource Independence

A required critical restriction MUST NOT
be delayed merely because the ordinary
maintenance evaluation budget is exhausted.

The implementation MUST provide a bounded
restriction mechanism or fail closed.

### 22.4 Transaction Requirement

Registration of confirmed critical falsification
and its applicable restriction MUST occur
atomically.

### 22.5 Full-Scope Invalidation

Obsolete status requires supported
full-scope invalidation and authorized
lifecycle approval.

Critical falsification in one context
does not automatically satisfy this condition.

---

## 23. Score-Based Metabolic Evaluation

The reference validity model uses:

```math
CVS(t,c)=VQS(t)\times C(t,c)
```

The default policy defines:

| CVS | Recommendation |
|---|---|
| CVS >= 0.75 | Maintain or evaluate activation |
| 0.60 <= CVS < 0.75 | Mandatory reevaluation |
| CVS < 0.60 | Deprecation candidate |
| null | Normal authorization unresolved |

### 23.1 Mandatory Gate Priority

The numerical regions apply only
in conjunction with applicable mandatory
gate and observation requirements.

### 23.2 Context Scope

A low score for one context MUST NOT
automatically restrict unrelated contexts.

### 23.3 Unknown Scores

An unknown score MUST remain unresolved.

It MUST NOT establish activation.

It MUST NOT independently establish
scientific falsity.

### 23.4 Historical Score Preservation

Current metabolic evaluation MUST NOT
overwrite historical certificate scores.

---

## 24. Maintenance Priority

The metabolism engine MAY prioritize
maintenance according to explicit
operational requirements.

Relevant factors include:

| Factor | Meaning |
|---|---|
| Risk | Consequences of unsuitable reasoning reuse |
| Drift | Observed environmental incompatibility |
| Dependency Impact | Effect on dependent reasoning assets |
| Uncertainty | Missing or unresolved evaluation information |
| Demand | Expected need for reasoning reuse |
| Cost | Expected evaluation expenditure |

Maintenance priority is distinct
from verification quality.

A low-priority asset MAY remain
scientifically valuable.

---

## 25. Optional Metabolism Priority Index

### 25.1 Purpose

The Metabolism Priority Index (MPI)
is an optional experimental scheduling
indicator.

It estimates which reasoning assets
should receive maintenance attention first.

MPI MUST NOT determine scientific
validity or normal reuse authorization.

### 25.2 Priority Factors

Define normalized factors:

```text
R = Risk

D = Drift

I = Dependency impact

U = Evaluation uncertainty

Q = Expected reuse demand
```

Each known factor MUST be within 0 and 1.

### 25.3 Reference Research Formula

```math
MPI =
0.30R+
0.20D+
0.20I+
0.20U+
0.10Q
```

### 25.4 Reference Weights

| Factor | Proposed Weight |
|---|---:|
| Risk | 0.30 |
| Drift | 0.20 |
| Dependency impact | 0.20 |
| Uncertainty | 0.20 |
| Demand | 0.10 |

The weights are provisional.

They have not been empirically calibrated.

### 25.5 Example

```text
Risk              = 0.90
Drift             = 0.70
Dependency impact = 0.80
Uncertainty       = 0.60
Demand            = 0.50

MPI =
    0.270
  + 0.140
  + 0.160
  + 0.120
  + 0.050

MPI = 0.740
```

### 25.6 Missing Priority Factors

If a required priority factor is unknown:

```text
MPI = null
```

Unknown priority MUST NOT automatically
place a potentially high-risk asset
at the end of the maintenance queue.

Such assets require an explicit
unresolved-priority triage process.

### 25.7 Research Profile

Proposed formula identifier:

```text
metabolism-priority-v0.1
```

This profile is optional.

It MUST NOT become an operational
scheduling rule until its factor definitions,
evaluation criteria, and missing-value
handling have been registered.

---

## 26. Priority Classes

Ordinary numerical priority MUST NOT
override mandatory restriction processing.

The reference maintenance architecture
distinguishes three priority classes.

| Class | Responsibility |
|---|---|
| P0 | Immediate protection and required restriction |
| P1 | Mandatory or risk-relevant reevaluation |
| P2 | Discretionary maintenance and optimization |

### 26.1 P0 — Immediate Protection

Examples:

- Confirmed critical falsification.
- Applicable permission withdrawal.
- Confirmed mandatory dependency invalidation.
- An unresolved integrity defect requiring fail-closed handling.

Required protection MUST NOT wait
for ordinary numerical scheduling.

### 26.2 P1 — Mandatory Reevaluation

Examples:

- Mandatory review deadline.
- Relevant environmental drift.
- Unresolved mandatory assumptions.
- Material policy changes.
- Significant evidence correction.

Normal reuse remains blocked
where required until evaluation succeeds.

### 26.3 P2 — Discretionary Maintenance

Examples:

- Demand-based dormancy review.
- Optional decomposition.
- Noncritical optimization.
- Archival review.
- Potential future reactivation.

### 26.4 Class Precedence

The reference processing precedence is:

```text
P0 before P1 before P2
```

MPI MAY rank compatible tasks
within an appropriate priority class.

MPI MUST NOT move discretionary work
ahead of required protection.

---

## 27. Verification Resource Budget

Metabolic evaluation consumes resources.

The implementation MUST establish
an authorized resource budget.

Let:

```math
B_M
```

represent the authorized maintenance budget
for a defined accounting period.

The allocation constraint is:

```math
\sum_{i=1}^{n} b_i \leq B_M
```

Where b_i is the authorized allocation
to maintenance task i.

### 27.1 Unit Compatibility

Allocations MUST use compatible
resource units and accounting boundaries.

A token budget MUST NOT be silently
combined with a monetary, energy,
or human-time budget.

### 27.2 Resource Categories

Maintenance MAY consume:

- Computational resources.
- Human review time.
- External evaluation services.
- Storage resources.
- Network resources.
- Energy resources.

Separate resource dimensions MAY
require separate budget constraints.

### 27.3 Budget Exhaustion

When an evaluation budget is exhausted,
the operation MUST stop or defer.

Mandatory restrictions MUST remain effective.

### 27.4 RRG Integration

RRG MAY determine maintenance
resource allocations.

Resource allocation MUST NOT
override mandatory VGS conditions.

---

## 28. Cost-Aware Maintenance Scheduling

For discretionary maintenance,
an optional cost-aware priority
indicator MAY be evaluated.

```math
MEP_i=
\frac{MPI_i}{K_i}
```

Where:

- MEP is Metabolic Evaluation Priority per cost.
- MPI is the maintenance priority index.
- K is a positive comparable expected evaluation cost.

### 28.1 Applicability

MEP MAY be used only when:

- MPI is known.
- Expected cost is known and positive.
- Cost units are compatible.
- Tasks belong to a compatible priority class.
- Mandatory deadlines remain protected.

### 28.2 Zero or Unknown Cost

If cost is zero or unknown:

```text
MEP = null
```

Such tasks require separate scheduling treatment.

### 28.3 Scheduling Boundary

MEP MUST NOT be used to postpone
mandatory safety restrictions.

It MUST NOT establish scientific validity.

### 28.4 Starvation Prevention

A maintenance scheduler SHOULD prevent
required high-cost tasks from being
indefinitely postponed by cheaper tasks.

Unresolved mandatory tasks MUST remain
visible and appropriately restricted.

### 28.5 Research Status

MEP is an optional research indicator.

It is not a mandatory v0.1 formula
or an established optimal scheduling method.

---

## 29. Maintenance Allocation Example

Consider a synthetic maintenance budget:

```text
Total budget = 100 virtual-rp
```

Three discretionary tasks are available.

| Asset | MPI | Expected Cost | MPI / Cost |
|---|---:|---:|---:|
| A | 0.80 | 40 | 0.0200 |
| B | 0.60 | 20 | 0.0300 |
| C | 0.90 | 50 | 0.0180 |

A simple greedy cost-aware heuristic
would consider:

```text
B -> A -> C
```

Under indivisible task allocations:

```text
Allocate B = 20

Allocate A = 40

Remaining budget = 40

C requires 50

C is deferred.
```

This example illustrates one scheduling
heuristic.

It does not establish that greedy
allocation is globally optimal.

If C represents a mandatory reevaluation
or immediate protection requirement,
the priority-class rules MUST take precedence.

All values are synthetic.

---

## 30. Resource Accounting

The metabolism protocol inherits
the RAS resource accounting model.

### 30.1 Reuse Resource Difference

```math
\Delta R=R_{baseline}-R_{actual}
```

### 30.2 Net Resource Benefit

```math
NRB=
\sum_{i=1}^{n}(B_i-A_i)
-C_{registration}
-C_{maintenance}
```

### 30.3 Maintenance Cost

Maintenance costs MAY include:

- Structural reevaluation.
- Reproduction trials.
- Falsification trials.
- Evidence review.
- Dependency inspection.
- Context reevaluation.
- Certificate issuance.
- Metabolic selection.
- Reactivation evaluation.

### 30.4 Cost Boundary

Costs already included in actual
reuse expenditure MUST NOT be
counted again as maintenance costs.

### 30.5 Negative Net Benefit

A negative NRB is a valid observation.

It MAY justify resource allocation review,
dormancy review, or archival review.

It MUST NOT establish reasoning falsity.

### 30.6 Incomplete Accounting

If relevant registration or maintenance
costs are unavailable, complete NRB
MUST remain unknown.

Partial balances MUST be clearly identified.

### 30.7 RRAP Integration

RRAP MAY provide compatible resource
accounting observations.

Measured, estimated, and simulated
resource values MUST remain distinguishable.

---

## 31. Optional Metabolic Cost Ratio

A repository MAY report a descriptive
maintenance cost ratio.

```math
MCR=
\frac{C_{maintenance}}
{C_{total}}
```

Where C_total is a positive,
known lifecycle resource cost
including C_maintenance.

### 31.1 Constraints

```math
0\leq C_{maintenance}\leq C_{total}
```

If the denominator is zero or unknown:

```text
MCR = null
```

### 31.2 Interpretation

MCR describes the proportion of recorded
lifecycle resources allocated to maintenance.

High MCR does not independently
establish inefficiency.

A repository containing high-risk
reasoning MAY legitimately require
substantial verification resources.

### 31.3 Comparison Boundary

MCR comparisons require compatible:

- Resource units.
- Accounting periods.
- Included maintenance activities.
- Lifecycle boundaries.
- Measurement classifications.

MCR is an optional research metric.

---

## 32. Repository Health Metrics

Reasoning metabolism MAY be evaluated
at repository scale.

The reference validity model defines:

```math
ERD=
\frac{N_{eligible}}{N_{evaluated}}
```

```math
EC=
\frac{N_{evaluated}}{N_{registered}}
```

```math
RER=
\frac{N_{eligible}}{N_{registered}}
```

For compatible nonempty populations:

```math
RER=ERD\times EC
```

### 32.1 Interpretation

| Metric | Operational Meaning |
|---|---|
| ERD | Eligibility within evaluated assets |
| EC | Evaluation coverage |
| RER | Established eligibility within registered assets |
| REC | Resolved evaluation coverage, when available |
| NRB | Net resource benefit |
| MCR | Maintenance share of recorded resource costs |

### 32.2 Population Integrity

Repository metrics MUST preserve
declared population definitions,
counting units, contexts, and policies.

### 32.3 Anti-Gaming Requirement

A repository MUST NOT improve reported
ERD merely by hiding deferred assets
or selectively excluding restricted assets
without disclosing the population change.

### 32.4 Health Is Not Intelligence

Repository health metrics do not
measure universal intelligence,
scientific truth, or consciousness.

---

## 33. Metabolic Throughput

The repository MAY report descriptive
maintenance activity counts within
a defined observation period.

Examples include:

- New assets registered.
- Candidate admissions.
- Verification decisions.
- Activation transitions.
- Review requests.
- Restrictions established.
- Restrictions released.
- Archival transitions.
- Reactivation transitions.
- Revised versions created.

### 33.1 Event Versus Asset Counts

Event counts MUST remain distinguishable
from distinct asset counts.

One reasoning asset MAY undergo
multiple maintenance events.

### 33.2 Throughput Boundary

High maintenance throughput does not
independently establish effective
reasoning management.

Repeated unnecessary reevaluation
may increase activity without
increasing operational value.

### 33.3 Reporting Period

All throughput reports MUST preserve
their observation period.

---

## 34. Metabolism Event Architecture

Operational metabolic changes are recorded in:

```text
sie_metabolism_event
```

The supported event types are:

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

These values inherit the enumeration
defined in `data-model.md`.

The six metabolic functions MUST NOT
be introduced as new event enum values
without an explicit schema revision.

Generation and decomposition MAY be
represented through asset registration,
version identity, structural relationships,
and applicable lifecycle events.

---

## 35. Metabolism Event Requirements

Every committed operational event
MUST preserve:

- Event identity.
- Exact reasoning record.
- Event category.
- Previous validation status.
- New validation status.
- Previous metabolic status.
- New metabolic status.
- Previous state revision.
- New state revision.
- Trigger.
- Reason.
- Applied policy.
- Responsible actor.
- Supporting validation event reference,
  when required.
- Relevant metadata.
- Applicable scope.
- Observation and recording timestamps.

### 35.1 Revision Integrity

```math
revision_{new}=revision_{previous}+1
```

### 35.2 Same-State Events

A metabolism event MAY preserve
both status values while changing
review metadata or scoped restrictions.

Such an operational event MUST
still advance state_revision.

### 35.3 Recommendation Boundary

A recommendation that does not
change operational state, metadata,
or restrictions is not required
to create a metabolism event.

An ordinary no-op maintenance scan
MUST NOT inflate state revisions.

---

## 36. Example: Environmental Drift Event

The following example represents
a synthetic asset-wide review request.

```json
{
  "event_id": "60000000-0000-4000-8000-000000000010",
  "record_id": "10000000-0000-4000-8000-000000000002",
  "event_type": "drift_detected",
  "context_id": null,
  "previous_validation_status": "verified",
  "new_validation_status": "verified",
  "previous_metabolic_status": "active",
  "new_metabolic_status": "stale",
  "previous_state_revision": 5,
  "new_state_revision": 6,
  "trigger": "environment_drift",
  "reason": "A mandatory operating condition changed across the asset's declared applicability scope.",
  "policy_id": "VGS-DEFAULT-001",
  "policy_version": "0.1.0",
  "actor": "metabolism-engine",
  "validation_event_ref": "70000000-0000-4000-8000-000000000010",
  "previous_metadata": {
    "review_required": false
  },
  "new_metadata": {
    "review_required": true
  },
  "payload": {
    "restriction_action": "none",
    "metabolic_function": "selection",
    "priority_class": "P1",
    "previous_context_compatibility": 1.0,
    "current_context_compatibility": 0.7,
    "previous_current_validity": 0.842,
    "current_validity": 0.5894,
    "experimental": true,
    "evaluation_basis": "simulation"
  },
  "occurred_at": "2026-12-15T01:30:00Z",
  "recorded_at": "2026-12-15T01:30:01Z"
}
```

The event illustrates a supported
mandatory review transition.

The low synthetic CVS alone does not
establish asset-wide environmental drift.

The referenced validation event MUST
support the declared scope in a complete
referentially valid fixture.

This example is not an actual observation
or committed operational transition.

---

## 37. Example: Dormancy Recommendation

```json
{
  "record_id": "10000000-0000-4000-8000-000000000002",
  "recommendation": "dormancy",
  "priority_class": "P2",
  "reason_codes": [
    "LOW_OPERATIONAL_DEMAND"
  ],
  "reason": "Current maintenance demand exceeds expected operational utility.",
  "scientific_invalidation": false,
  "requires_authorization": true,
  "experimental": true
}
```

This object represents a recommendation.

It is not a committed metabolism event.

The resulting lifecycle transition
requires authorization and applicable guards.

---

## 38. Example: Scoped Critical Restriction

```json
{
  "event_type": "invalidation",
  "context_id": "CTX-002",
  "previous_validation_status": "verified",
  "new_validation_status": "verified",
  "previous_metabolic_status": "active",
  "new_metabolic_status": "active",
  "payload": {
    "restriction_action": "block",
    "restriction_id": "RST-MET-001",
    "scope": {
      "context_id": "CTX-002"
    },
    "component_refs": [],
    "metabolic_function": "selection",
    "priority_class": "P0",
    "critical_falsification": true,
    "reason": "Confirmed counterevidence invalidates the reasoning within CTX-002."
  }
}
```

This fragment is not a complete event.

The asset-level active projection
MAY remain unchanged.

Affected normal reuse MUST nevertheless
remain blocked within CTX-002.

The restriction and supporting confirmed
critical finding MUST be committed atomically.

---

## 39. Example: Reactivation Recommendation

```json
{
  "record_id": "10000000-0000-4000-8000-000000000002",
  "recommendation": "reactivation_review",
  "metabolic_status": "archived",
  "priority_class": "P2",
  "reason_codes": [
    "NEW_OPERATIONAL_DEMAND",
    "NEW_EVIDENCE_AVAILABLE"
  ],
  "required_actions": [
    "resolve_applicable_policy",
    "evaluate_current_evidence",
    "evaluate_current_context",
    "resolve_applicable_restrictions",
    "perform_current_verification",
    "evaluate_activation"
  ],
  "direct_activation_allowed": false,
  "experimental": true
}
```

A reactivation recommendation MUST NOT
directly establish active status.

---

## 40. Metabolic Maintenance Queue

The reference MVP MAY derive
a maintenance queue from existing
reasoning and observation records.

A separate persistent queue table
is not required.

### 40.1 Queue Entry Information

A logical maintenance task SHOULD contain:

```text
task_id
record_id
expected_state_revision
context_id
trigger
priority_class
priority_score
estimated_cost
cost_unit
required_operation
policy_id
policy_version
```

### 40.2 Queue Freshness

Before performing a queued operation,
the implementation MUST reevaluate
its triggering condition.

A queued task MAY become unnecessary
because of intervening observations.

### 40.3 Deduplication

Equivalent maintenance tasks
SHOULD be deduplicated.

Deduplication MUST NOT discard
distinct critical findings or restrictions.

### 40.4 Persistence Boundary

The initial eleven-table MVP does not
guarantee durable maintenance queue
delivery or exactly-once scheduling.

Unfinished tasks MAY be rediscovered
through subsequent maintenance scans.

Required eligibility restrictions
MUST remain independently enforceable.

---

## 41. Maintenance Cycle Boundaries

Every maintenance invocation MUST have
defined termination conditions.

A maintenance cycle SHOULD declare:

- Maximum number of assets inspected.
- Maximum number of evaluation operations.
- Maximum resource expenditure.
- Maximum dependency traversal scope.
- Maximum execution duration.
- Authorized operations.

### 41.1 Termination Conditions

The cycle MUST terminate when:

- The authorized task is complete.
- The applicable resource budget is exhausted.
- The maximum execution boundary is reached.
- Required authorization is withdrawn.
- A critical operational integrity failure occurs.
- No further authorized maintenance task remains.

### 41.2 Termination Is Not Failure

A bounded maintenance cycle MAY end
with unresolved tasks.

Such tasks MUST NOT be recorded
as successful evaluations.

### 41.3 No Recursive Expansion

A maintenance operation MUST NOT
recursively generate unlimited
maintenance tasks.

New tasks MUST remain subject to
the original or separately authorized
resource and execution boundaries.

---

## 42. Reference Maintenance Recommendation

The following pseudocode illustrates
a conservative asset-level maintenance evaluator.

```python
from fractions import Fraction


def evaluate_metabolism(asset, observation, policy):
    # Protection takes precedence over ordinary evaluation.
    if observation.confirmed_full_scope_invalidation:
        return {
            "recommendation": "invalidation",
            "priority_class": "P0",
            "scope": "asset-wide"
        }

    if observation.confirmed_critical_falsification:
        return {
            "recommendation": "deprecation",
            "priority_class": "P0",
            "scope": observation.affected_scope
        }

    if observation.permission_withdrawn:
        return {
            "recommendation": "dormancy",
            "priority_class": "P0",
            "scope": observation.affected_scope
        }

    if observation.required_dependency_invalid:
        return {
            "recommendation": "review",
            "priority_class": "P0",
            "scope": observation.affected_scope
        }

    if policy is None:
        return {
            "recommendation": "review",
            "priority_class": "P1",
            "reason": "POLICY_UNRESOLVED"
        }

    if observation.mandatory_review_pending:
        return {
            "recommendation": "review",
            "priority_class": "P1"
        }

    if observation.required_conditions_unknown:
        return {
            "recommendation": "review",
            "priority_class": "P1"
        }

    if observation.mandatory_gate_failed:
        return {
            "recommendation": "deprecation",
            "priority_class": "P1",
            "scope": observation.affected_scope
        }

    if observation.current_validity is None:
        return {
            "recommendation": "review",
            "priority_class": "P1",
            "reason": "SCORE_UNKNOWN"
        }

    cvs = Fraction(str(observation.current_validity))

    if cvs < Fraction(str(policy.deprecation_cvs)):
        return {
            "recommendation": "deprecation",
            "priority_class": "P1",
            "scope": observation.affected_scope
        }

    if cvs < Fraction(str(policy.activation_cvs)):
        return {
            "recommendation": "review",
            "priority_class": "P1",
            "scope": observation.affected_scope
        }

    if observation.inactivity_threshold_reached:
        return {
            "recommendation": "archival",
            "priority_class": "P2",
            "requires_authorization": True
        }

    if observation.resource_utility_low:
        return {
            "recommendation": "dormancy",
            "priority_class": "P2",
            "requires_authorization": True
        }

    if asset.metabolic_status == "active":
        return {
            "recommendation": "maintain",
            "priority_class": "P2"
        }

    return {
        "recommendation": "reactivation_review",
        "priority_class": "P2"
    }
```

This pseudocode produces recommendations.

It does not directly commit state transitions.

The observation object MUST be derived
from authorized evaluation records.

Untrusted Boolean claims MUST NOT
be accepted as confirmed observations.

All known blocking findings MUST be
collected and preserved, even when
the illustrated function returns one
primary recommendation.

An invalidation recommendation MUST NOT
establish obsolete status without the
required lifecycle authorization.

P0 findings require an independently
enforceable immediate protection path.

---

## 43. Reference Priority Calculation

The following example implements
the optional MPI arithmetic.

```python
from decimal import Decimal
from fractions import Fraction


def normalized_score(value):
    if value is None:
        return None

    if isinstance(value, bool):
        raise ValueError("Boolean is not a score")

    parsed = Decimal(str(value))

    if not parsed.is_finite():
        raise ValueError("Non-finite priority factor")

    result = Fraction(parsed)

    if not 0 <= result <= 1:
        raise ValueError("Priority factor outside range")

    return result


def calculate_mpi(risk, drift, impact, uncertainty, demand):
    factors = [
        normalized_score(value)
        for value in (
            risk,
            drift,
            impact,
            uncertainty,
            demand
        )
    ]

    if any(value is None for value in factors):
        return None

    weights = [
        Fraction(3, 10),
        Fraction(2, 10),
        Fraction(2, 10),
        Fraction(2, 10),
        Fraction(1, 10)
    ]

    return sum(
        (
            value * weight
            for value, weight in zip(factors, weights)
        ),
        Fraction(0)
    )


def calculate_mep(mpi, estimated_cost):
    if mpi is None or estimated_cost is None:
        return None

    if isinstance(mpi, bool):
        raise ValueError("Boolean is not a priority score")

    if isinstance(mpi, Fraction):
        priority = mpi
    else:
        priority = normalized_score(mpi)

    if not 0 <= priority <= 1:
        raise ValueError("Invalid priority score")

    if isinstance(estimated_cost, bool):
        raise ValueError("Boolean is not a resource cost")

    parsed_cost = Decimal(str(estimated_cost))

    if not parsed_cost.is_finite():
        raise ValueError("Non-finite resource cost")

    cost = Fraction(parsed_cost)

    if cost < 0:
        raise ValueError("Negative resource cost")

    if cost == 0:
        return None

    return priority / cost
```

These functions implement arithmetic only.

They do not determine:

- Actual risk.
- Actual environmental drift.
- Evaluator independence.
- Dependency importance.
- Future reasoning demand.
- Operational authorization.

The optional priority formulas MUST NOT
be used without defined evaluation profiles.

---

## 44. Reference Maintenance Cycle

```python
def run_maintenance_cycle(repository, policy, limits):
    report = new_cycle_report()

    # A bounded protection scan is independent
    # of ordinary numerical maintenance ranking.
    protection_findings = repository.find_protection_findings(
        limit=limits.max_protection_findings
    )

    for finding in protection_findings:
        enforce_required_restriction(finding)

    tasks = discover_maintenance_tasks(
        repository=repository,
        policy=policy,
        limit=limits.max_assets
    )

    tasks = deduplicate_compatible_tasks(tasks)

    tasks = prioritize_by_class_and_policy(tasks)

    for task in tasks:

        if termination_condition_reached(report, limits):
            report.defer(task, "EXECUTION_BOUNDARY_REACHED")
            continue

        if not authorization_current(task):
            report.defer(task, "AUTHORIZATION_UNAVAILABLE")
            continue

        if not task_still_applicable(task):
            report.skip(task, "TRIGGER_RESOLVED")
            continue

        allocation = request_bounded_allocation(task, limits)

        if not allocation.granted:
            report.defer(task, "BUDGET_EXHAUSTED")
            continue

        observation = perform_bounded_evaluation(
            task,
            allocation
        )

        record_observation(observation)

        recommendation = evaluate_metabolism(
            task.asset,
            observation,
            policy
        )

        process_authorized_recommendation(
            task,
            recommendation,
            expected_revision=task.expected_state_revision
        )

        report.record(task, observation, recommendation)

    return report
```

This pseudocode is illustrative.

A complete implementation MUST preserve:

- Resource reservation and actual consumption.
- Execution deadline enforcement.
- Atomic restriction transactions.
- Current revision checks.
- Failure recovery.
- Unresolved task reporting.
- Event idempotency.

A bounded protection scan is not a
guarantee that every repository-wide
critical finding has been processed.

Normal reuse MUST independently fail
closed whenever required current
protection information is unresolved.

---

## 45. Lifecycle Transaction Boundary

Metabolic recommendations MUST be
processed through the lifecycle engine.

The reference transaction sequence is:

```text
BEGIN

Resolve exact reasoning record.

Lock or protect current asset projection.

Validate expected state revision.

Resolve applicable policy.

Validate authorized actor.

Evaluate transition guards.

Validate applicable restriction operation.

Insert metabolism event.

Update operational projection.

Advance state revision.

COMMIT
```

A failed transaction MUST roll back
all associated operational changes.

### 45.1 Recommendation Is Not Transition

The metabolism engine MUST NOT
directly update metabolic_status
outside the authorized transition procedure.

### 45.2 Concurrent Maintenance

Concurrent maintenance operations
MUST NOT silently overwrite one another.

### 45.3 State Conflict

A conflicting state revision MUST
trigger reevaluation or deferral.

### 45.4 Idempotency

Identical committed event retries
MAY be deduplicated.

Retry resolution MUST consider existing
event identity before rejecting a stale
revision caused by the original commit.

---

## 46. Policy Registry Integration

The mandatory metabolism policy
parameters remain defined within:

`../registry/verification-policies.json`

No additional policy table is required.

### 46.1 Reference Parameters

```json
{
  "policy_id": "VGS-DEFAULT-001",
  "policy_version": "0.1.0",
  "minimum_rs": 0.7,
  "activation_cvs": 0.75,
  "deprecation_cvs": 0.6,
  "review_interval_days": 365,
  "inactivity_archival_years": 3,
  "critical_falsification_override": true,
  "automatic_irreversible_deletion": false,
  "require_reactivation_review": true,
  "experimental": true
}
```

This fragment preserves parameters
defined in the preceding specifications.

It is not a complete verification policy.

### 46.2 Optional Research Parameters

Future or optional policy extensions
MAY define:

```json
{
  "maintenance_priority_profile": "metabolism-priority-v0.1",
  "cost_aware_scheduling_enabled": false,
  "priority_classes_enabled": true,
  "maximum_assets_per_cycle": 100,
  "maximum_evaluation_operations": 20
}
```

These parameters are proposed
maintenance configuration values.

They do not redefine an existing
authorized policy version.

A deployed policy MUST be versioned
when its normative behavior changes.

### 46.3 Formula Registry

Optional metabolism formulas MAY
be registered in:

`../registry/formula-profiles.json`

The standard VQS and bootstrap VQS
profiles remain unchanged.

---

## 47. Failure and Recovery

Maintenance operations MAY fail because of:

- Missing observations.
- Unresolved policy references.
- Invalid data.
- Dependency traversal limits.
- Resource exhaustion.
- Concurrent state changes.
- Database errors.
- External evaluation failures.
- Authorization withdrawal.

### 47.1 Conservative Recovery

A failed maintenance evaluation
MUST NOT establish eligibility.

### 47.2 Existing Restrictions

Existing restrictions MUST remain
effective until appropriately resolved.

### 47.3 Partial Results

Partial observations MAY be preserved
when their status and limitations
are explicitly identified.

Partial observations MUST NOT be
represented as completed verification.

### 47.4 Interrupted Transactions

Interrupted state-changing transactions
MUST preserve database consistency.

### 47.5 Restart Behavior

A restarted maintenance process SHOULD
rediscover unresolved maintenance work.

The initial MVP does not guarantee
durable task delivery across external
systems.

---

## 48. Security and Governance

### 48.1 Human Governance

Maintenance policy and operational
authority MUST remain accountable
to authorized governance.

### 48.2 Authority Separation

The metabolism engine MUST NOT:

- Expand its own resource budget.
- Grant itself new permissions.
- Modify its evaluation thresholds.
- Remove mandatory restrictions.
- Authorize unrestricted external actions.

### 48.3 Untrusted Reasoning

Reasoning content, source records,
evidence, and evaluation payloads
MUST be treated as data.

They MUST NOT automatically become
maintenance instructions.

### 48.4 Resource Attack Resistance

The implementation SHOULD consider:

- Artificial generation of maintenance requests.
- Repeated unnecessary reevaluation triggers.
- Duplicate failure observations.
- Fabricated demand signals.
- Manipulated priority scores.
- Excessive dependency traversal.
- Unauthorized reactivation attempts.

### 48.5 Retention Exceptions

Applicable legal, privacy, or security
requirements MAY require controlled
administrative deletion or removal.

Such operations are outside
ordinary reasoning metabolism.

### 48.6 Production Boundary

RAS v0.1 does not establish
production-grade authorization,
tamper-proof persistence, or autonomous
security monitoring.

---

## 49. Metabolism Reason Codes

The reference implementation MAY use:

| Code | Meaning |
|---|---|
| REVIEW_REQUIRED | Mandatory reevaluation required |
| REVIEW_DEADLINE_REACHED | Review deadline reached |
| DRIFT_DETECTED | Relevant contextual change |
| ASSUMPTION_INVALIDATED | Mandatory assumption violated |
| DEPENDENCY_INVALIDATED | Required dependency unsuitable |
| CRITICAL_FALSIFICATION | Confirmed critical counterexample |
| OBSOLESCENCE_CONFIRMED | Supported full-scope invalidation |
| SCORE_BELOW_THRESHOLD | Required numerical condition failed |
| SCORE_UNKNOWN | Required score unavailable |
| LOW_OPERATIONAL_DEMAND | Reduced current reuse demand |
| NEGATIVE_RESOURCE_BENEFIT | Negative compatible net resource benefit |
| INACTIVITY_THRESHOLD | Inactivity review triggered |
| NEW_EVIDENCE_AVAILABLE | New supporting evidence available |
| NEW_OPERATIONAL_DEMAND | New potential reuse demand |
| CONTENT_REVISION_REQUIRED | New reasoning version required |
| BUDGET_EXHAUSTED | Evaluation budget unavailable |
| PRIORITY_UNRESOLVED | Maintenance priority cannot be calculated |
| POLICY_UNRESOLVED | Applicable policy unavailable |
| STATE_CONFLICT | Operational revision changed |
| TRIGGER_RESOLVED | Maintenance operation no longer required |
| EXECUTION_BOUNDARY_REACHED | Authorized cycle limit reached |
| EVALUATION_ERROR | Evaluation process unsuccessful |

Reason codes MUST remain associated
with their evaluation context.

They MUST NOT independently authorize
state changes.

---

## 50. External Interoperability

The metabolism protocol is designed
to interoperate with the wider
Kazene research architecture.

| Framework | Intended Responsibility |
|---|---|
| QEA | Reasoning question origin |
| QRS | Question evaluation metadata |
| Structural DNA | Explicit reasoning structure |
| RTL | Reasoning topology and dependencies |
| RZIP | Reusable reasoning skeletons |
| RRG | Maintenance resource allocation |
| RRAP | Maintenance resource accounting |
| VGS | Verification and eligibility |
| RAS | Reasoning persistence |
| RCV Ledger | Usage and circulation observations |
| Royalty OS | Potential attribution and value circulation |
| SIE | Future reasoning ecosystem infrastructure |

### 50.1 RCV Ledger Boundary

Circulation observations MAY contribute
to usage demand and compatible
evaluation populations.

Popularity MUST NOT establish validity.

### 50.2 Royalty OS Boundary

Reasoning maintenance and reuse
observations MAY support future
value circulation research.

They do not independently establish
monetary entitlement or settlement.

### 50.3 Standalone Operation

RAS v0.1 MUST remain capable
of standalone rule-based maintenance.

External integrations are optional.

Interoperability MUST NOT be claimed
as established without integration tests.

---

## 51. Prohibited Operations

A conforming metabolism implementation MUST NOT:

1. Automatically destroy reasoning history.
2. Treat inactivity as scientific falsity.
3. Treat resource utility as proof of correctness.
4. Activate an unverified reasoning asset.
5. Override mandatory VGS restrictions.
6. Treat high MPI as reasoning validity.
7. Delay required protection for discretionary optimization.
8. Automatically transfer certificates to derived assets.
9. Rewrite finalized reasoning during substantive repair.
10. Reassign historical observations to newer versions.
11. Treat obsolete reasoning as directly reactivatable.
12. Silently release applicable restrictions.
13. Apply narrow contextual failure universally.
14. Combine incompatible resource measurements.
15. Present simulated maintenance outcomes as empirical results.
16. Continue processing beyond authorized resource limits.
17. Automatically expand maintenance authority.
18. Generate unlimited recursive maintenance tasks.
19. Treat unknown scores as favorable evidence.
20. Count duplicate observations independently.
21. Commit incompatible lifecycle states.
22. Modify operational state without required events.
23. Inflate state revisions through ordinary no-op scans.
24. Use new formula versions to overwrite historical scores.
25. Claim complete repository intelligence from ERD.
26. Treat archived reasoning as necessarily false.
27. Treat resource exhaustion as completed verification.
28. Execute operational instructions embedded in stored reasoning.

---

## 52. Minimum Validation Cases

| Test ID | Scenario | Expected Result |
|---|---|---|
| RMP-T001 | New reasoning record generated | Draft and dormant |
| RMP-T002 | Complete candidate admitted | Finalize content |
| RMP-T003 | Incomplete candidate admitted | Reject admission |
| RMP-T004 | Bootstrap assimilation requested | Evaluate controlled reuse conditions |
| RMP-T005 | Bootstrap used for normal activation | Reject |
| RMP-T006 | Failed assimilation | Preserve historical asset |
| RMP-T007 | Reasoning component extracted | Preserve origin |
| RMP-T008 | Component dependencies unresolved | Defer partial reuse |
| RMP-T009 | Derived asset inherits original certificate | Reject |
| RMP-T010 | Decomposition bypasses critical restriction | Reject |
| RMP-T011 | Operational metadata corrected | Require authorized event |
| RMP-T012 | Finalized reasoning conclusion changed | Require new version |
| RMP-T013 | Repaired version inherits active status | Reject |
| RMP-T014 | Historical observation transferred to repaired version | Reject |
| RMP-T015 | Review deadline reached | Block affected normal reuse |
| RMP-T016 | Deadline reached before maintenance scan | Block at reuse boundary |
| RMP-T017 | Three-year inactivity threshold reached | Archival review candidate |
| RMP-T018 | Inactivity automatically creates obsolete status | Reject |
| RMP-T019 | Unknown usage history treated as no usage | Reject interpretation |
| RMP-T020 | Compatibility changes from 1.0 to 0.7 | Delta C equals -0.3 |
| RMP-T021 | VQS 0.842 and C 0.7 | CVS equals 0.5894 |
| RMP-T022 | Low CVS for one context | Evaluate scoped restriction |
| RMP-T023 | Confirmed critical falsification with high VQS | Block affected reuse |
| RMP-T024 | Critical finding with exhausted evaluation budget | Enforce required protection |
| RMP-T025 | Critical finding registered without restriction | Reject transaction |
| RMP-T026 | Invalidated mandatory dependency | Restrict affected reuse |
| RMP-T027 | Dependency traversal budget exhausted | Preserve unresolved restriction |
| RMP-T028 | New dependency version substituted silently | Reject |
| RMP-T029 | CVS equals 0.75 | Activation or maintenance candidate |
| RMP-T030 | CVS equals 0.60 | Reevaluation required |
| RMP-T031 | CVS below 0.60 | Deprecation candidate |
| RMP-T032 | CVS unknown | Defer normal reuse |
| RMP-T033 | MPI reference example | Return 0.74 |
| RMP-T034 | MPI factor exceeds one | Reject |
| RMP-T035 | MPI factor below zero | Reject |
| RMP-T036 | MPI factor unknown | Return null and require triage |
| RMP-T037 | Boolean priority factor | Reject |
| RMP-T038 | Non-finite priority factor | Reject |
| RMP-T039 | P2 task ranked above required P0 protection | Reject scheduling behavior |
| RMP-T040 | Unknown priority hides high-risk asset | Reject handling |
| RMP-T041 | MEP with positive comparable cost | Calculate |
| RMP-T042 | MEP with zero cost | Return null |
| RMP-T043 | MEP with negative cost | Reject |
| RMP-T044 | MEP with unknown cost | Return null |
| RMP-T045 | Incompatible resource units combined | Reject allocation |
| RMP-T046 | Allocation exceeds authorized budget | Reject |
| RMP-T047 | Actual evaluation exhausts budget | Stop or defer |
| RMP-T048 | Negative NRB produces scientific invalidation | Reject |
| RMP-T049 | Missing maintenance cost | Complete NRB remains unknown |
| RMP-T050 | Maintenance cost counted twice | Reject aggregation |
| RMP-T051 | MCR denominator zero | Return null |
| RMP-T052 | MCR numerator exceeds denominator | Reject |
| RMP-T053 | ERD reported without population disclosure | Reject unsupported reporting |
| RMP-T054 | Deferred assets hidden to improve ERD | Reject reporting |
| RMP-T055 | Archived asset directly activated | Reject |
| RMP-T056 | Deprecated asset directly activated | Reject |
| RMP-T057 | Obsolete asset directly activated | Reject |
| RMP-T058 | Authorized exceptional obsolete reevaluation | Evaluate lifecycle guards |
| RMP-T059 | Valid staged reactivation | Accept |
| RMP-T060 | Successful reevaluation releases unrelated restriction | Reject |
| RMP-T061 | New restriction without status change | Advance revision |
| RMP-T062 | Ordinary no-op maintenance scan | Do not advance revision |
| RMP-T063 | Duplicate committed event retry | Deduplicate |
| RMP-T064 | Conflicting duplicate event identifier | Reject |
| RMP-T065 | Concurrent maintenance conflict | Reevaluate or defer |
| RMP-T066 | Operational update without event | Reject |
| RMP-T067 | Failed transition transaction | Roll back |
| RMP-T068 | Unknown policy | Block unsupported activation |
| RMP-T069 | Simulated observation used for empirical activation | Reject |
| RMP-T070 | Resource budget exhausted with unresolved work | Preserve pending work |
| RMP-T071 | Maintenance execution boundary reached | Terminate cycle |
| RMP-T072 | Unauthorized recursive maintenance expansion | Reject |
| RMP-T073 | Stored reasoning attempts policy modification | Reject |
| RMP-T074 | Maintenance engine increases its own authority | Reject |
| RMP-T075 | Historical certificate overwritten | Reject |
| RMP-T076 | Automatically delete inactive reasoning | Reject |
| RMP-T077 | Maintenance queue task no longer applicable | Skip with reason |
| RMP-T078 | Duplicate maintenance request | Deduplicate if equivalent |
| RMP-T079 | High-cost mandatory task repeatedly postponed | Preserve mandatory restriction and escalate review |
| RMP-T080 | Scope unresolved for critical restriction | Fail closed for potentially affected reuse |

These cases define expected implementation
behavior.

They do not represent completed
software or empirical tests.

---

## 53. Enforcement Architecture

| Requirement | Enforcement Layer |
|---|---|
| Asset identity | PostgreSQL / validator |
| Version integrity | PostgreSQL / validator |
| Event identity | PostgreSQL |
| Finalized content protection | Database triggers |
| Metabolic transition validity | Lifecycle validator |
| Verification requirements | VGS |
| Numerical validity | Formula evaluator |
| Context applicability | Declared evaluation procedure |
| Priority calculation | Optional priority evaluator |
| Resource allocation | RRG or local controller |
| Resource accounting | RRAP or local accounting |
| Restriction integrity | Lifecycle transaction |
| Event immutability | Database triggers / authorized roles |
| Concurrent update detection | Transactional implementation |
| Maintenance termination | Execution controller |
| Queue deduplication | Application layer |
| Actor authorization | Authorized application layer |

Application-level requirements MUST NOT
be represented as database-level guarantees.

Numerical calculation MUST NOT be
represented as scientific truth determination.

---

## 54. Reference Implementation Files

```text
reasoning-asset-store/
├── specs/
│   ├── metabolism-protocol.md
│   ├── lifecycle-protocol.md
│   ├── verification-gate-v0.1.md
│   ├── verification-certificate.md
│   └── validity-model.md
│
├── schemas/
│   ├── reasoning-object.schema.json
│   ├── validation-event.schema.json
│   ├── metabolism-event.schema.json
│   └── verification-certificate.schema.json
│
├── registry/
│   ├── verification-policies.json
│   ├── formula-profiles.json
│   └── evidence-profiles.json
│
├── examples/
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
│   ├── validate.py
│   ├── evaluate_gate.py
│   ├── evaluate_validity.py
│   └── evaluate_metabolism.py
│
├── sql/
│   ├── schema.sql
│   ├── constraints.sql
│   ├── indexes.sql
│   ├── views.sql
│   ├── queries.sql
│   └── seed.sql
│
└── tests/
    ├── test_schema.py
    ├── test_database.py
    ├── test_reuse.py
    ├── test_verification_gate.py
    ├── test_validity.py
    └── test_metabolism.py
```

These files represent the planned
reference implementation.

Their listing does not establish
successful implementation.

---

## 55. MVP Implementation Boundary

The mandatory v0.1 metabolism implementation
SHOULD focus on a minimal reference system.

Required capabilities include:

- Read current reasoning state.
- Inspect applicable review conditions.
- Inspect current validity results.
- Recognize mandatory restrictions.
- Produce rule-based maintenance recommendations.
- Validate authorized state transitions.
- Preserve metabolism events.
- Enforce bounded execution.
- Preserve historical reasoning.

The following features remain optional:

- MPI-based scheduling.
- Cost-aware MEP scheduling.
- MCR reporting.
- Automated decomposition.
- Autonomous repair.
- Durable distributed maintenance queues.
- Autonomous environmental monitoring.

Optional features MUST NOT be represented
as implemented merely because they
are described in this specification.

---

## 56. Conformance Requirements

A conforming metabolism implementation MUST:

- Preserve historical reasoning.
- Maintain dual-state lifecycle separation.
- Recognize mandatory reevaluation conditions.
- Enforce applicable critical restrictions.
- Preserve exact asset-version identity.
- Maintain context-specific restriction boundaries.
- Separate maintenance priority from validity.
- Respect authorized resource budgets.
- Preserve unknown conditions.
- Support controlled repair.
- Support staged reactivation.
- Preserve event traceability.
- Maintain transactional state integrity.
- Detect conflicting state revisions.
- Enforce termination boundaries.
- Prevent autonomous authority expansion.
- Prevent automatic irreversible deletion.
- Document incomplete resource accounting.
- Document implementation limitations.

Conformance applies only to implemented
and tested requirements.

It does not independently establish
scientific correctness or sustainable
repository performance.

---

## 57. Research Limitations

Reasoning metabolism remains
an experimental engineering model.

Open research questions include:

- Appropriate review intervals.
- Optimal maintenance allocation.
- Risk and drift assessment.
- Maintenance priority calibration.
- Dependency propagation scalability.
- Maintenance queue stability.
- Long-term archival requirements.
- Reasoning repair effectiveness.
- Reactivation effectiveness.
- Resource accounting completeness.
- Repository health interpretation.
- Resistance to maintenance manipulation.
- Conditions under which reuse reduces
  total lifecycle resource expenditure.

The specification does not establish
that reasoning metabolism necessarily
improves intelligence or reduces cost.

These remain empirical research questions.

---

## 58. Future Extensions

Potential extensions include:

- Domain-specific metabolism policies.
- Risk-adjusted review intervals.
- Formal environment drift models.
- Resource-aware maintenance optimization.
- Independent component metabolism.
- Distributed observation registries.
- Dependency impact estimation.
- Adaptive archival strategies.
- Independent reactivation experiments.
- Cross-repository reasoning inheritance.
- Verification resource markets.
- Reasoning ecosystem simulation.
- Long-term maintenance cost research.
- SIE-scale reasoning circulation.

Future extensions MUST preserve
the invariant core of RAS.

---

## 59. Design Declaration

Reasoning should not remain active forever
merely because it has been stored.

Reasoning should not disappear
merely because it is no longer active.

Generation introduces new reasoning.

Assimilation evaluates its suitability.

Decomposition discovers reusable structures.

Repair creates improved reasoning versions.

Selection regulates operational participation.

Reactivation restores justified usefulness.

Verification preserves the grounds
for operational trust.

Metabolism preserves the sustainability
of reasoning across changing conditions.

The objective is not unlimited accumulation.

The objective is not permanent activation.

The objective is a reasoning ecosystem
that can preserve, evaluate, restrict,
revise, and reuse its intellectual structures
within finite resource boundaries.

A sustainable reasoning system must know
not only how to generate reasoning,
but also when to maintain it,
when to question it,
when to suspend it,
and when to activate it again.

---

## Kazene Research Institute

### Reasoning Metabolism Protocol v0.1

**Generate with Purpose.**

**Assimilate with Evidence.**

**Decompose with Integrity.**

**Repair through Versioning.**

**Select with Responsibility.**

**Reactivate with Verification.**

**Preserve the History.**

**Sustain the Intelligence.**

---

End of Specification.
