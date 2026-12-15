
# Verification Certificate Specification

## VGS v0.1 — Machine-Readable Verification Evidence

### Immutable Verification Records and Context-Dependent Eligibility

---

## 0. Specification Metadata

| Field | Value |
|---|---|
| Specification | Verification Certificate |
| Abbreviation | VC |
| Version | 0.1.0 |
| Status | Experimental Draft |
| Date | 2026-12-15 |
| Parent Protocol | Verification Gate Specification (VGS) |
| Parent Architecture | Reasoning Asset Store (RAS) |
| Representation | JSON / JSONB |
| Persistence | PostgreSQL |
| Organization | Kazene Research Institute |

This specification inherits the normative terminology
and invariant core defined in:

- `ras-v0.1.md`
- `reasoning-object.md`
- `data-model.md`
- `reuse-protocol.md`
- `lifecycle-protocol.md`
- `verification-gate-v0.1.md`

---

## 1. Purpose

The Verification Certificate provides a machine-readable
representation of a reasoning asset evaluation.

A verification certificate preserves the basis upon
which a reasoning asset was evaluated, accepted,
restricted, or deferred.

The certificate records:

- The evaluated reasoning asset
- The exact asset version
- The applicable evaluation policy
- The supporting observations
- The evaluation formula
- The verification results
- The applicability scope
- The operational decision
- The evaluation provenance
- The evaluation time

A verification certificate does not establish
permanent truth or unconditional authorization.

Its purpose is to preserve an inspectable,
traceable, and reproducible evaluation snapshot.

---

## 2. Fundamental Principles

### VC-01: Snapshot Integrity

A verification certificate MUST represent
an immutable evaluation snapshot.

### VC-02: Version Specificity

A certificate MUST identify the exact reasoning
asset record and version evaluated.

### VC-03: Context Specificity

A certificate MUST declare its applicability
scope and evaluation context.

### VC-04: Policy Traceability

A certificate MUST identify the evaluation
policy and its version.

### VC-05: Formula Traceability

Numerical scores MUST reference the formula
profile used for their calculation.

### VC-06: Observation Traceability

Evaluation results MUST reference the observations
from which they were derived.

### VC-07: Mandatory Gate Priority

A numerical score MUST NOT override
a failed or unresolved mandatory gate.

### VC-08: Unknown Preservation

Unknown observations and scores MUST remain null
or explicitly unresolved.

### VC-09: Historical Preservation

Subsequent evaluation MUST NOT silently
overwrite an earlier certificate.

### VC-10: Dynamic Eligibility

Current reuse eligibility MUST be evaluated
against current operational conditions.

### VC-11: Simulation Separation

Simulated certificates MUST NOT authorize
actual empirical normal reuse.

### VC-12: Authority Separation

A certificate MUST NOT independently
grant operational permissions.

### VC-13: Reproducibility

The calculation basis of a certificate MUST
remain sufficiently traceable for recalculation.

### VC-14: Controlled Invalidation

Invalidation MUST preserve the original
certificate and its historical context.

---

## 3. Scope

### 3.1 Included

This specification defines:

- Certificate identity
- Certificate structure
- Asset-version association
- Evaluation mode
- Evaluation policy references
- Formula profile references
- Evidence profile references
- Hard gate results
- Numerical scores
- Observation counts
- Observation references
- Applicability scope
- Verification results
- Activation eligibility decisions
- Review metadata
- Certificate provenance
- Certificate persistence
- Certificate freshness
- Certificate invalidation
- Certificate supersession
- Certificate recalculation
- Certificate integrity validation

### 3.2 Excluded

VGS v0.1 does not require:

- Public key infrastructure
- Cryptographic certificate signatures
- Blockchain certificate registries
- Distributed certificate consensus
- Universal scientific certification
- Autonomous evidence authentication
- Automatic legal authorization
- Permanent trust certification

The term certificate in this specification
does not imply a cryptographic certificate
or a legally recognized certification.

---

## 4. Certificate Definition

A verification certificate represents
the recorded evaluation of one reasoning
asset version under declared conditions.

Conceptually:

```math
VC = (I,A,P,F,G,S,O,C,D,L,T)
```

Where:

| Symbol | Component |
|---|---|
| I | Certificate identity |
| A | Asset identity |
| P | Evaluation policy |
| F | Formula profile |
| G | Mandatory gate results |
| S | Numerical scores |
| O | Supporting observations |
| C | Context and applicability |
| D | Evaluation decision |
| L | Provenance and lineage |
| T | Temporal metadata |

The certificate is a historical record.

Its contents MUST NOT be modified merely
because the evaluated asset later changes
its operational state.

---

## 5. Certificate Architecture

```text
Verification Certificate
│
├── Certificate Identity
│   ├── certificate_id
│   ├── protocol
│   └── protocol_version
│
├── Asset Identity
│   ├── asset_id
│   ├── record_id
│   └── asset_version
│
├── Evaluation Configuration
│   ├── evaluation_mode
│   ├── evaluation_basis
│   ├── evaluation_profile
│   ├── formula_profile
│   ├── evidence_profile
│   ├── policy_id
│   └── policy_version
│
├── Operational Snapshot
│   ├── context_id
│   ├── validation_status
│   ├── metabolic_status
│   └── evaluated_state_revision
│
├── Hard Gates
├── Scores
├── Observations
├── Applicability
├── Review
├── Decision
├── Provenance
├── Temporal Metadata
└── Experimental Indicator
```

A certificate MUST distinguish recorded evaluation
results from the current operational projection
of the associated reasoning asset.

---

## 6. Certificate Identity

Every certificate MUST contain:

| Field | Type | Requirement |
|---|---|---|
| certificate_id | String | Required |
| protocol | String | Required |
| protocol_version | String | Required |

The protocol field MUST contain:

```text
VGS
```

The initial protocol version is:

```text
0.1.0
```

### 6.1 Certificate Identifier

The certificate identifier MUST be unique
within the reference persistence system.

Example:

```text
VGS-CERT-000001
```

The reference implementation permits opaque
nonempty string identifiers.

UUID-based certificate identifiers MAY
also be used.

### 6.2 Identifier Integrity

A certificate identifier MUST NOT be reassigned
to another evaluation snapshot.

The same identifier MUST NOT identify
different certificate contents.

A repeated delivery of an identical certificate
MAY be deduplicated.

A conflicting duplicate identifier MUST be rejected.

---

## 7. Asset Identity

Every certificate MUST identify:

| Field | Type |
|---|---|
| asset_id | UUID |
| record_id | UUID |
| asset_version | Positive integer |

Example:

```json
{
  "asset_id": "20000000-0000-4000-8000-000000000001",
  "record_id": "10000000-0000-4000-8000-000000000002",
  "asset_version": 2
}
```

### 7.1 Exact Version Association

The certificate MUST reference the exact
reasoning record evaluated.

The following fields MUST agree with sie_entry:

```text
record_id    = sie_entry.id
asset_id     = sie_entry.asset_id
asset_version = sie_entry.version
```

### 7.2 Version Independence

A certificate for version 1 MUST NOT
automatically authorize version 2.

A newer version MUST undergo its own
applicable verification.

Historical certificates MAY be referenced
as supporting research material.

They MUST NOT be transferred as valid
certificates for another reasoning version.

### 7.3 Finalized Content

An ordinary successful verification certificate
MUST reference finalized reasoning content.

A certificate MUST NOT authorize normal reuse
of an unfinalized draft.

---

## 8. Evaluation Mode

VGS defines two initial evaluation modes.

```text
standard
bootstrap
```

### 8.1 Standard

Standard evaluation uses the complete
standard VQS formula.

Required numerical components are:

- RS
- FR
- EV
- UR

Standard evaluation is required before
normal activation.

Passing standard evaluation alone does not
commit an activation transition.

### 8.2 Bootstrap

Bootstrap evaluation addresses assets
without initial eligible usage observations.

It uses:

- RS
- FR
- EV

Standard UR remains null.

Bootstrap evaluation MAY authorize controlled
evaluation reuse under an applicable policy.

It MUST NOT authorize unrestricted
normal reuse.

### 8.3 Mode Integrity

A bootstrap certificate MUST NOT be
converted into a standard certificate
by modifying its evaluation_mode.

Standard evaluation requires a new
evaluation snapshot and certificate identity.

### 8.4 Bootstrap Abuse Prevention

Bootstrap evaluation MUST NOT be selected
merely to exclude an unfavorable known UR.

Bootstrap applicability MUST be established
from the eligible observation population.

---

## 9. Evaluation Basis

The evaluation basis identifies the nature
of the supporting evaluation observations.

Supported values are:

```text
empirical
simulation
unknown
```

| Value | Meaning |
|---|---|
| empirical | Evaluation supported by actual observations under the applicable profile |
| simulation | Evaluation performed using simulated or synthetic observations |
| unknown | Evaluation basis cannot be established |

The evaluation basis is distinct from
the evaluation mode.

For example:

```text
standard / empirical
standard / simulation
bootstrap / empirical
bootstrap / simulation
```

### 9.1 Empirical Eligibility

Actual normal reuse MUST NOT be authorized
using a simulation certificate.

An unknown evaluation basis MUST NOT be
treated as empirical verification.

### 9.2 Experimental Indicator

The field `experimental` identifies
the experimental status of the specification
or evaluation profile.

A certificate MAY contain:

```text
evaluation_basis = empirical
experimental = true
```

This means that actual observations were
evaluated using an experimental profile.

Experimental status and simulation status
MUST NOT be treated as identical.

---

## 10. Evaluation Configuration

Every certificate MUST preserve the applicable
evaluation configuration.

| Field | Type |
|---|---|
| evaluation_mode | Enum |
| evaluation_basis | Enum |
| evaluation_profile | String |
| formula_profile | String |
| formula_version | String |
| evidence_profile | String |
| evidence_profile_version | String |
| policy_id | String |
| policy_version | String |

Example:

```json
{
  "evaluation_mode": "standard",
  "evaluation_basis": "empirical",
  "evaluation_profile": "empirical-default-v0.1",
  "formula_profile": "vqs-weighted-v0.1",
  "formula_version": "0.1.0",
  "evidence_profile": "empirical-default-v0.1",
  "evidence_profile_version": "0.1.0",
  "policy_id": "VGS-DEFAULT-001",
  "policy_version": "0.1.0"
}
```

### 10.1 Policy Resolution

The certificate MUST resolve its policy
through the applicable registry:

`../registry/verification-policies.json`

### 10.2 Formula Resolution

The certificate MUST resolve its formula profile
through:

`../registry/formula-profiles.json`

### 10.3 Evidence Profile Resolution

The certificate MUST resolve its evidence profile
through:

`../registry/evidence-profiles.json`

### 10.4 Historical Configuration

Historical policy, formula, and evidence
profile definitions MUST remain available.

An existing version MUST NOT be silently
redefined.

### 10.5 Unresolved Configuration

An unresolved mandatory configuration reference
MUST prevent current normal reuse authorization.

The historical certificate MAY remain stored.

---

## 11. Operational Snapshot

Every certificate MUST identify the evaluated
operational state.

Required fields:

```text
context_id
validation_status
metabolic_status
evaluated_state_revision
```

Example:

```json
{
  "context_id": "CTX-001",
  "validation_status": "review",
  "metabolic_status": "dormant",
  "evaluated_state_revision": 2
}
```

### 11.1 Snapshot Semantics

The validation_status and metabolic_status fields
describe the evaluated operational state
before the resulting lifecycle transition.

They do not independently represent
the current persisted state.

### 11.2 State Revision

The evaluated_state_revision MUST be
a nonnegative integer.

It identifies the operational projection
against which the evaluation was performed.

### 11.3 Proposed Resulting State

The certificate MAY describe a recommended
resulting state within its decision object.

The recommended state MUST NOT be treated
as committed state until the lifecycle
transaction succeeds.

### 11.4 State Revision Changes

A certificate may remain historically valid
after the associated state_revision changes.

A revision mismatch alone does not prove
scientific invalidity.

It requires evaluation of intervening
operational changes before reuse authorization.

### 11.5 Concurrent Changes

A certificate MUST NOT authorize activation
when relevant operational conditions have
changed without reevaluation.

---

## 12. Hard Gate Representation

The reference certificate contains:

```json
{
  "hard_gates": {
    "structural_integrity": "pass",
    "mandatory_assumptions": "pass",
    "required_dependencies": "pass",
    "reuse_permission": "pass",
    "required_evidence": "pass",
    "required_observations": "pass",
    "critical_falsification": false,
    "mandatory_review_pending": false
  }
}
```

### 12.1 Gate Result Domain

The following fields use:

```text
pass
fail
unknown
```

- structural_integrity
- mandatory_assumptions
- required_dependencies
- reuse_permission
- required_evidence
- required_observations

### 12.2 Critical Falsification

The field `critical_falsification` supports:

```text
true
false
null
```

Interpretation:

| Value | Meaning |
|---|---|
| true | Applicable critical falsification confirmed |
| false | No critical falsification identified within the evaluated scope |
| null | Critical falsification assessment unresolved |

False does not establish that no
undiscovered counterexample exists.

### 12.3 Mandatory Review

The field `mandatory_review_pending` supports:

```text
true
false
null
```

A value of true or null MUST block
normal activation under the reference policy.

### 12.4 Mandatory Failure

A failed mandatory gate MUST NOT
be compensated for by a high score.

### 12.5 Mode-Specific Gate Interpretation

The reuse_permission and required_observations
results MUST correspond to the requested
evaluation mode and decision purpose.

For bootstrap evaluation, observation sufficiency
MAY exclude the standard usage count requirement.

Such a result MUST NOT be interpreted as
satisfying standard activation requirements.

### 12.6 Error Representation

Evaluation process errors MUST be preserved
in the decision or provenance metadata.

An evaluation error MUST NOT automatically
be classified as a confirmed reasoning defect.

---

## 13. Numerical Score Representation

The reference scores object contains:

```json
{
  "reproducibility": 0.84,
  "falsification_resistance": 0.78,
  "evidence_quality": 0.90,
  "usage_reliability": 0.88,
  "verification_quality_score": 0.842,
  "context_compatibility": 1.0,
  "current_validity_score": 0.842,
  "bootstrap_verification_quality_score": null,
  "bootstrap_current_validity_score": null
}
```

### 13.1 Score Fields

| Field | Symbol |
|---|---|
| reproducibility | RS |
| falsification_resistance | FR |
| evidence_quality | EV |
| usage_reliability | UR |
| verification_quality_score | VQS |
| context_compatibility | C |
| current_validity_score | CVS |
| bootstrap_verification_quality_score | Bootstrap VQS |
| bootstrap_current_validity_score | Bootstrap CVS |

### 13.2 Score Range

Every non-null score MUST satisfy:

```math
0 \leq score \leq 1
```

Non-finite values MUST be rejected.

### 13.3 Unknown Values

Unknown scores MUST remain null.

The values zero and null represent
different evaluation conditions.

Zero represents a known numerical result.

Null represents an unavailable or unresolved result.

### 13.4 Derived Scores

VQS and CVS MUST be derived from
their declared component metrics.

An implementation MUST NOT accept
an arbitrary supplied aggregate score
without validating its calculation.

---

## 14. Standard Score Calculation

The reference standard formula is:

```math
VQS = 0.3RS + 0.3FR + 0.2EV + 0.2UR
```

The current validity formula is:

```math
CVS(t,c)=VQS(t)\times C(t,c)
```

### 14.1 Standard Calculation Example

```text
RS = 0.84
FR = 0.78
EV = 0.90
UR = 0.88

VQS =
    0.252
  + 0.234
  + 0.180
  + 0.176

VQS = 0.842

C = 1.0

CVS = 0.842
```

### 14.2 Missing Standard Metric

If any required standard component
is unknown:

```text
VQS = null
```

If VQS or C is unknown:

```text
CVS = null
```

### 14.3 Standard Mode Fields

For standard evaluation:

```text
bootstrap_verification_quality_score = null
bootstrap_current_validity_score = null
```

The certificate MUST NOT silently combine
standard and bootstrap aggregate scores.

---

## 15. Bootstrap Score Calculation

The reference bootstrap formula is:

```math
VQS_{bootstrap} =
\frac{0.3RS+0.3FR+0.2EV}{0.8}
```

Bootstrap current validity is:

```math
CVS_{bootstrap}(t,c)=
VQS_{bootstrap}(t)\times C(t,c)
```

### 15.1 Bootstrap Example

```json
{
  "reproducibility": 0.84,
  "falsification_resistance": 0.78,
  "evidence_quality": 0.90,
  "usage_reliability": null,
  "verification_quality_score": null,
  "context_compatibility": 0.95,
  "current_validity_score": null,
  "bootstrap_verification_quality_score": 0.8325,
  "bootstrap_current_validity_score": 0.790875
}
```

### 15.2 Bootstrap Field Integrity

A bootstrap certificate MUST preserve
standard VQS and standard CVS as null.

Bootstrap aggregates MUST remain in
their dedicated fields.

### 15.3 Bootstrap Eligibility

The reference bootstrap profile MAY
authorize controlled evaluation use
when all applicable conditions pass.

It MUST NOT produce unrestricted
normal reuse authorization.

---

## 16. Calculation Precision

Certificate score calculations MUST
follow the declared formula profile.

### 16.1 Reference Arithmetic

The reference implementation SHOULD use
decimal-compatible arithmetic.

Python Decimal and PostgreSQL NUMERIC
are appropriate reference representations.

### 16.2 Precision Policy

The proposed initial formula profile uses:

```text
stored_score_decimal_places = 12

rounding_mode = ROUND_HALF_EVEN
```

Intermediate ratio calculations SHOULD
retain sufficient precision.

Threshold decisions MUST be evaluated
using the unrounded value or an exact
equivalent comparison when available.

### 16.3 Display Rounding

Display rounding MUST NOT establish eligibility.

For example:

```text
Actual CVS: 0.74996

Displayed CVS: 0.7500
```

The actual score remains below
the activation threshold of 0.75.

### 16.4 Validation Tolerance

The reference implementation MUST declare
the numerical validation tolerance.

A tolerance MUST NOT be used to authorize
a score that fails an applicable threshold.

When the persisted precision is insufficient
to resolve a threshold comparison,
eligibility MUST be deferred until the
underlying calculation can be reconstructed.

---

## 17. Observation Counts

Every certificate MUST preserve the observation
counts underlying its numerical metrics.

The reference observations object contains:

```json
{
  "reproduction_trials": 100,
  "successful_reproductions": 84,
  "falsification_trials": 50,
  "survived_falsification_trials": 39,
  "successful_usage": 880,
  "failed_usage": 120,
  "unknown_usage": 0,
  "rejected_usage": 0
}
```

### 17.1 Count Definitions

| Field | Meaning |
|---|---|
| reproduction_trials | Eligible resolved reproduction trials |
| successful_reproductions | Trials satisfying reproduction criteria |
| falsification_trials | Eligible resolved falsification challenges |
| survived_falsification_trials | Challenges survived within declared scope |
| successful_usage | Eligible executed successful reuse outcomes |
| failed_usage | Eligible executed failed reuse outcomes |
| unknown_usage | Recorded unresolved usage outcomes |
| rejected_usage | Recorded rejected or deferred requests |

### 17.2 Count Constraints

All known counts MUST be nonnegative integers.

The following constraints apply:

```text
successful_reproductions
    <= reproduction_trials

survived_falsification_trials
    <= falsification_trials
```

Unknown counts MUST remain null.

A known empty observation population
MAY be represented as zero.

### 17.3 Paired Count Integrity

Reproduction numerator and denominator
MUST either both be known or both be null.

The same requirement applies to
falsification numerator and denominator.

Successful and failed usage counts
MUST both be known to calculate UR.

### 17.4 Zero Denominators

```text
reproduction_trials = 0
    implies RS = null

falsification_trials = 0
    implies FR = null

successful_usage + failed_usage = 0
    implies UR = null
```

### 17.5 Observation Sufficiency

The reference standard empirical policy
proposes the following minimum counts:

| Population | Minimum |
|---|---:|
| Reproduction trials | 10 |
| Falsification challenges | 10 |
| Known eligible usage outcomes | 10 |

These are provisional implementation parameters.

They are not established statistical
sample-size requirements.

### 17.6 Bootstrap Observation Counts

Bootstrap evaluation MAY contain:

```json
{
  "successful_usage": 0,
  "failed_usage": 0,
  "unknown_usage": 0,
  "rejected_usage": 0
}
```

UR MUST remain null.

Missing or inaccessible usage history
MUST NOT be represented as a known
empty observation population.

---

## 18. Observation Population Integrity

A certificate MUST identify the population
used to calculate each numerical metric.

Population selection MUST preserve:

- Exact asset version
- Relevant evaluation context
- Observation time window
- Evaluation profile
- Inclusion criteria
- Exclusion criteria
- Outcome basis
- Reuse mode
- Reuse type
- Duplicate handling
- Correction handling

### 18.1 Population Representation

The reference provenance object MAY contain:

```json
{
  "observation_population": {
    "population_id": "POP-001",
    "window_start": "2026-12-01T00:00:00Z",
    "window_end": "2026-12-15T00:00:00Z",
    "basis": "empirical",
    "included_reuse_modes": [
      "normal",
      "evaluation"
    ],
    "included_reuse_types": [
      "full"
    ],
    "independence_established": false,
    "exclusions": []
  }
}
```

### 18.2 Population Boundaries

Different observation populations MUST NOT
be combined merely because they reference
the same reasoning asset.

An applicable policy MUST justify
their compatibility.

### 18.3 Duplicate Observations

Repeated events MUST NOT inflate
observation counts.

Distinct event identifiers do not
automatically establish distinct trials.

### 18.4 Corrected Observations

Corrected observations MUST NOT be counted
independently from the observations
they supersede.

### 18.5 Correlated Observations

Multiple AI evaluators may share
training sources or failure modes.

Evaluator independence MUST NOT
be assumed without supporting information.

### 18.6 Temporal Cutoff

Observations used to issue a certificate
MUST have been available at its
evaluation cutoff time.

Later observations MUST NOT be inserted
retroactively into the original
certificate calculation basis.

---

## 19. Evidence References

The certificate MUST preserve references
to its supporting evidence.

The reference field is:

```text
provenance.evidence_refs
```

Example:

```json
{
  "evidence_refs": [
    "E1",
    "E2"
  ]
}
```

### 19.1 Local Evidence Resolution

Embedded evidence identifiers MUST resolve
within the certificate's record_id.

They MUST NOT be treated as globally
unique identifiers.

### 19.2 External Evidence Observations

Evidence registered after asset finalization
MAY be referenced through validation events.

### 19.3 Evidence Quality Reconstruction

Evidence Quality (EV) MUST be supported
by an identifiable evidence assessment
and applicable evidence profile.

EV MUST NOT be derived automatically
from evidence category alone.

### 19.4 Evidence Availability

If referenced evidence becomes inaccessible,
the original certificate remains historical.

Current eligibility MAY require reevaluation
when required evidence can no longer
be inspected or validated.

---

## 20. Validation and Usage Event References

Every certificate MUST preserve
the references supporting its decision.

### 20.1 Validation Event References

```json
{
  "validation_event_refs": [
    "70000000-0000-4000-8000-000000000001",
    "70000000-0000-4000-8000-000000000002"
  ]
}
```

Validation event references MUST resolve
to the corresponding records in:

`sie_validation_event`

### 20.2 Usage Event References

```json
{
  "usage_event_refs": [
    "40000000-0000-4000-8000-000000000001"
  ]
}
```

Usage event references MUST resolve
to the corresponding records in:

`sie_usage`

### 20.3 Complete Observation Association

For the reference MVP, all contributing
validation and usage event identifiers
MUST be retained directly in the certificate.

Large observation populations MAY use
a future immutable population manifest
profile instead.

A mutable query description alone
is insufficient to identify an immutable
historical observation population.

### 20.4 Reference Integrity

Every referenced observation MUST belong
to the evaluated asset version,
unless explicitly identified as external
supporting evidence under the applicable policy.

External supporting evidence MUST NOT
be counted as direct reproduction or reuse
of the evaluated asset without justification.

### 20.5 Duplicate References

Duplicate event references MUST NOT
inflate observation counts.

Reference arrays SHOULD contain
unique identifiers.

### 20.6 Circular Certificate Dependencies

The current certificate MUST NOT
depend on observations whose authorization
requires that same certificate to exist.

An issuing verification_decision event
MUST NOT reference itself as supporting
verification evidence.

Earlier controlled evaluation certificates
MAY support the authorization history
of initial usage observations.

---

## 21. Applicability Scope

A verification certificate MUST preserve
the conditions under which its evaluation
was performed.

The reference applicability object contains:

```json
{
  "domain": "distributed-ai-architecture",
  "scope": "Architectures containing shared critical infrastructure dependencies",
  "context_id": "CTX-001",
  "assumptions": [
    "Multiple services share a critical dependency.",
    "Independent fallback capacity is insufficient."
  ],
  "assumption_refs": [
    "A1",
    "A2"
  ],
  "component_refs": [],
  "invalidation_conditions": [
    "A mandatory assumption no longer holds.",
    "A required dependency becomes invalid.",
    "Critical counterevidence is confirmed."
  ]
}
```

### 21.1 Scope Restriction

A certificate MUST NOT authorize reuse
outside its evaluated applicability scope.

### 21.2 Context Association

The applicability context_id MUST agree
with the certificate-level context_id.

### 21.3 Component Scope

An empty component_refs array represents
evaluation of the complete declared asset
rather than a specifically selected component set.

Nonempty component_refs MUST resolve
to reasoning steps within the exact asset record.

### 21.4 Component Evaluation Boundary

A component-specific certificate MUST NOT
automatically establish full-asset eligibility.

Partial reuse MUST satisfy the applicable
component and dependency requirements.

### 21.5 Scope Expansion

Expanding a certificate's applicability
requires a new evaluation snapshot.

A certificate MUST NOT be modified
to expand its original scope.

Substantive changes to the asset's own
declared applicability require a new
reasoning content version.

---

## 22. Assumption and Dependency Snapshots

The certificate SHOULD preserve
the assessed mandatory assumptions
and required dependencies.

Example:

```json
{
  "assumption_results": [
    {
      "assumption_id": "A1",
      "result": "satisfied"
    },
    {
      "assumption_id": "A2",
      "result": "satisfied"
    }
  ],
  "dependency_results": []
}
```

A required dependency assessment MAY include:

```json
{
  "record_id": "30000000-0000-4000-8000-000000000001",
  "state_revision": 7,
  "certificate_ref": "VGS-CERT-000010",
  "result": "pass"
}
```

### 22.1 Snapshot Boundary

These assessments describe conditions
observed during certificate evaluation.

They MUST NOT be interpreted as permanent
assumption or dependency validity.

### 22.2 Current Dependency Evaluation

Current reuse eligibility MUST inspect
relevant changes to mandatory dependencies.

The selected asset's unchanged state_revision
does not prove that its dependencies
remain valid.

---

## 23. Review Metadata

The certificate preserves review conditions
associated with its evaluation.

Reference structure:

```json
{
  "review": {
    "last_verified_at": "2026-12-15T00:00:00Z",
    "review_due_at": "2027-12-15T00:00:00Z",
    "review_required": false
  }
}
```

### 23.1 Last Verified At

This field identifies the most recent
successful verification represented by
the certificate decision.

An unsuccessful evaluation MUST NOT
advance last_verified_at.

### 23.2 Review Due At

This field identifies the applicable
scheduled review deadline.

The initial reference policy uses:

```text
review_interval_days = 365
```

### 23.3 Failed or Unresolved Evaluation

A failed or unresolved certificate MAY
preserve an earlier successful
verification time.

If no successful verification exists,
last_verified_at MUST remain null.

### 23.4 Review Deadline

Reaching a mandatory review deadline
MUST block or defer normal reuse.

The original certificate remains
historically preserved.

### 23.5 Review Metadata Authority

Certificate review metadata is a snapshot.

The current asset and policy may introduce
an earlier review requirement.

The certificate MUST NOT override
a more recent mandatory review condition.

---

## 24. Temporal Metadata

Every certificate MUST preserve:

```text
evaluated_at
issued_at
```

### 24.1 Evaluated At

Identifies the evaluation cutoff time
for the recorded decision.

### 24.2 Issued At

Identifies the time at which the
certificate snapshot was issued.

### 24.3 Timestamp Format

All timestamps MUST use RFC 3339-compatible
date-time representation.

UTC is recommended.

### 24.4 Timestamp Ordering

```text
evaluated_at <= issued_at
```

Supporting observations MUST have been
available no later than evaluated_at.

A certificate MUST NOT be treated
as issued before its issued_at time.

### 24.5 Event Persistence Time

The associated validation event preserves
occurred_at and recorded_at.

For a certificate-issuing event:

```text
event.occurred_at = certificate.issued_at

event.recorded_at >= certificate.issued_at
```

---

## 25. Decision Representation

The certificate MUST distinguish
verification results from reuse eligibility.

Reference structure:

```json
{
  "decision": {
    "verification_result": "pass",
    "status": "eligible",
    "authorized_reuse_mode": "normal",
    "scope": "declared-applicability-only",
    "reason_codes": [
      "VERIFICATION_PASSED",
      "ACTIVATION_ELIGIBLE"
    ],
    "recommended_validation_status": "verified",
    "recommended_metabolic_status": "dormant"
  }
}
```

### 25.1 Verification Result

Supported values:

```text
pass
fail
unknown
error
```

### 25.2 Decision Status

Supported values:

```text
eligible
rejected
deferred
```

### 25.3 Authorized Reuse Mode

Supported values:

```text
normal
evaluation
none
```

This field identifies the reuse mode
for which the certificate establishes
an eligible evaluation result.

It does not independently commit
operational authorization.

### 25.4 Recommended States

Recommended validation and metabolic states
MUST satisfy the applicable lifecycle rules.

A recommendation MUST NOT bypass
required intermediate transitions.

### 25.5 Reason Codes

Decision reason codes SHOULD follow
the VGS reason code vocabulary.

They MUST remain traceable to the
underlying evaluation findings.

### 25.6 Decision Independence

A successful verification result
MAY coexist with rejected or deferred
reuse eligibility.

For example:

```json
{
  "verification_result": "pass",
  "status": "rejected",
  "authorized_reuse_mode": "none",
  "reason_codes": [
    "PERMISSION_DENIED"
  ]
}
```

Scientific or structural evaluation success
does not independently establish
permission to reuse an asset.

---

## 26. Certificate Decision Compatibility

The following decision combinations
define the reference compatibility rules.

| Verification Result | Decision Status | Reuse Mode |
|---|---|---|
| pass | eligible | normal or evaluation |
| pass | deferred | none |
| pass | rejected | none |
| fail | rejected | none |
| unknown | deferred | none |
| error | deferred | none |

If an independently established blocking
condition exists, an unknown or error
verification result MAY coexist with
a rejected reuse decision.

The known blocking condition MUST
remain visible in the reason codes.

### 26.1 Standard Normal Eligibility

A standard normal eligibility result requires:

- Standard evaluation mode
- Appropriate evaluation basis
- Successful verification
- Applicable mandatory gates passed
- Sufficient observations
- Required numerical thresholds satisfied
- Current context requirements satisfied
- No applicable critical falsification
- No unresolved mandatory review

### 26.2 Bootstrap Eligibility

A bootstrap eligible decision MUST use:

```text
authorized_reuse_mode = evaluation
```

### 26.3 Rejected and Deferred Decisions

A rejected or deferred decision MUST NOT
declare normal or evaluation reuse authorization.

### 26.4 Simulation Decisions

Simulation certificates MAY preserve
hypothetical eligibility results for testing.

Their hypothetical authorized_reuse_mode
MUST NOT be interpreted as actual
operational authorization.

---

## 27. Certificate Provenance

The provenance object identifies
the evaluation basis and responsible actors.

Reference structure:

```json
{
  "evaluation_method": "multi-stage-validation",
  "evaluators": [
    {
      "actor_id": "validator-001",
      "role": "validator",
      "source_type": "human"
    },
    {
      "actor_id": "reproducer-001",
      "role": "reproducer",
      "source_type": "ai"
    }
  ],
  "evidence_refs": [],
  "validation_event_refs": [],
  "usage_event_refs": [],
  "observation_population": {},
  "limitations": []
}
```

### 27.1 Evaluator Identity

Evaluator records SHOULD identify:

- Actor identifier
- Evaluation role
- Human, AI, or hybrid source type
- Relevant system or model version
- Evaluation method
- Applicable authorization
- Known conflicts of interest

### 27.2 Independence

Evaluator plurality MUST NOT
automatically establish independence.

### 27.3 Evaluation Limitations

Known limitations MUST remain
available for inspection.

Examples include:

- Small observation population
- Shared evaluator dependencies
- Incomplete context observations
- Limited evidence coverage
- Uncalibrated score weights
- Experimental evaluation thresholds

### 27.4 Provenance Boundary

Recorded evaluator identity does not
independently establish authenticated
identity or evaluation competence.

Production authentication remains
outside mandatory v0.1 scope.

---

## 28. Complete Certificate Example

The following certificate illustrates
a standard evaluation snapshot.

All identifiers, observations, and results
are synthetic.

The example is intended for representation
and calculation testing.

It does not authorize actual normal reuse.

```json
{
  "certificate_id": "VGS-CERT-000001",
  "protocol": "VGS",
  "protocol_version": "0.1.0",
  "asset_id": "20000000-0000-4000-8000-000000000001",
  "record_id": "10000000-0000-4000-8000-000000000002",
  "asset_version": 2,
  "evaluation_mode": "standard",
  "evaluation_basis": "simulation",
  "evaluation_profile": "empirical-default-v0.1",
  "formula_profile": "vqs-weighted-v0.1",
  "formula_version": "0.1.0",
  "evidence_profile": "empirical-default-v0.1",
  "evidence_profile_version": "0.1.0",
  "policy_id": "VGS-DEFAULT-001",
  "policy_version": "0.1.0",
  "context_id": "CTX-001",
  "validation_status": "review",
  "metabolic_status": "dormant",
  "evaluated_state_revision": 2,
  "hard_gates": {
    "structural_integrity": "pass",
    "mandatory_assumptions": "pass",
    "required_dependencies": "pass",
    "reuse_permission": "pass",
    "required_evidence": "pass",
    "required_observations": "pass",
    "critical_falsification": false,
    "mandatory_review_pending": false
  },
  "scores": {
    "reproducibility": 0.8,
    "falsification_resistance": 0.8,
    "evidence_quality": 0.9,
    "usage_reliability": 0.9,
    "verification_quality_score": 0.84,
    "context_compatibility": 0.95,
    "current_validity_score": 0.798,
    "bootstrap_verification_quality_score": null,
    "bootstrap_current_validity_score": null
  },
  "observations": {
    "reproduction_trials": 10,
    "successful_reproductions": 8,
    "falsification_trials": 10,
    "survived_falsification_trials": 8,
    "successful_usage": 9,
    "failed_usage": 1,
    "unknown_usage": 0,
    "rejected_usage": 0
  },
  "applicability": {
    "domain": "distributed-ai-architecture",
    "scope": "Architectures containing shared critical dependencies",
    "context_id": "CTX-001",
    "assumptions": [
      "Multiple services share a critical component.",
      "Independent fallback capacity is insufficient."
    ],
    "assumption_refs": [
      "A1",
      "A2"
    ],
    "component_refs": [],
    "invalidation_conditions": [
      "A mandatory assumption no longer holds.",
      "A required dependency becomes invalid.",
      "Critical counterevidence is confirmed."
    ]
  },
  "review": {
    "last_verified_at": "2026-12-15T00:00:00Z",
    "review_due_at": "2027-12-15T00:00:00Z",
    "review_required": false
  },
  "decision": {
    "verification_result": "pass",
    "status": "eligible",
    "authorized_reuse_mode": "normal",
    "scope": "declared-applicability-only",
    "reason_codes": [
      "VERIFICATION_PASSED",
      "ACTIVATION_ELIGIBLE"
    ],
    "recommended_validation_status": "verified",
    "recommended_metabolic_status": "dormant"
  },
  "provenance": {
    "evaluation_method": "synthetic multi-stage evaluation",
    "evaluators": [
      {
        "actor_id": "synthetic-validator-001",
        "role": "validator",
        "source_type": "hybrid"
      }
    ],
    "evidence_refs": [
      "E1",
      "E2"
    ],
    "validation_event_refs": [
      "70000000-0000-4000-8000-000000000001",
      "70000000-0000-4000-8000-000000000002",
      "70000000-0000-4000-8000-000000000003",
      "70000000-0000-4000-8000-000000000004",
      "70000000-0000-4000-8000-000000000005"
    ],
    "usage_event_refs": [
      "40000000-0000-4000-8000-000000000001",
      "40000000-0000-4000-8000-000000000002",
      "40000000-0000-4000-8000-000000000003",
      "40000000-0000-4000-8000-000000000004",
      "40000000-0000-4000-8000-000000000005",
      "40000000-0000-4000-8000-000000000006",
      "40000000-0000-4000-8000-000000000007",
      "40000000-0000-4000-8000-000000000008",
      "40000000-0000-4000-8000-000000000009",
      "40000000-0000-4000-8000-000000000010"
    ],
    "observation_population": {
      "population_id": "POP-SIM-001",
      "window_start": "2026-12-01T00:00:00Z",
      "window_end": "2026-12-15T00:00:00Z",
      "basis": "simulation",
      "included_reuse_modes": [
        "evaluation"
      ],
      "included_reuse_types": [
        "full"
      ],
      "independence_established": false,
      "exclusions": []
    },
    "limitations": [
      "All observations are synthetic.",
      "Evaluation thresholds are experimental.",
      "The example does not establish empirical validity."
    ]
  },
  "evaluated_at": "2026-12-15T00:00:00Z",
  "issued_at": "2026-12-15T00:00:01Z",
  "experimental": true
}
```

### 28.1 Example Calculation

```text
RS = 8 / 10 = 0.8

FR = 8 / 10 = 0.8

EV = 0.9

UR = 9 / 10 = 0.9

VQS =
    0.3 × 0.8
  + 0.3 × 0.8
  + 0.2 × 0.9
  + 0.2 × 0.9

VQS = 0.84

CVS = 0.84 × 0.95

CVS = 0.798
```

### 28.2 Example Authorization Boundary

The numerical result satisfies the
proposed reference activation threshold.

However:

```text
evaluation_basis = simulation
```

Therefore, actual normal reuse remains
unauthorized.

The recommended lifecycle state is
verified and dormant within the
hypothetical simulation.

### 28.3 Reference Availability

The referenced asset, evidence, and event
identifiers represent planned fixture records.

The example is structurally illustrative.

Full referential conformance requires
the associated fixture records to exist.

---

## 29. Bootstrap Certificate Example

The following fragment illustrates
bootstrap-specific certificate fields.

```json
{
  "evaluation_mode": "bootstrap",
  "evaluation_basis": "simulation",
  "formula_profile": "vqs-bootstrap-v0.1",
  "formula_version": "0.1.0",
  "scores": {
    "reproducibility": 0.84,
    "falsification_resistance": 0.78,
    "evidence_quality": 0.9,
    "usage_reliability": null,
    "verification_quality_score": null,
    "context_compatibility": 0.95,
    "current_validity_score": null,
    "bootstrap_verification_quality_score": 0.8325,
    "bootstrap_current_validity_score": 0.790875
  },
  "observations": {
    "reproduction_trials": 100,
    "successful_reproductions": 84,
    "falsification_trials": 50,
    "survived_falsification_trials": 39,
    "successful_usage": 0,
    "failed_usage": 0,
    "unknown_usage": 0,
    "rejected_usage": 0
  },
  "decision": {
    "verification_result": "pass",
    "status": "eligible",
    "authorized_reuse_mode": "evaluation",
    "scope": "controlled-evaluation-only",
    "reason_codes": [
      "VERIFICATION_PASSED"
    ],
    "recommended_validation_status": "verified",
    "recommended_metabolic_status": "dormant"
  }
}
```

This fragment is not a complete certificate.

It illustrates bootstrap-specific
score and decision semantics.

Normal activation remains prohibited.

---

## 30. Critical Falsification Certificate Example

The following fragment illustrates
a high-scoring evaluation with
a confirmed critical counterexample.

```json
{
  "hard_gates": {
    "structural_integrity": "pass",
    "mandatory_assumptions": "pass",
    "required_dependencies": "pass",
    "reuse_permission": "pass",
    "required_evidence": "pass",
    "required_observations": "pass",
    "critical_falsification": true,
    "mandatory_review_pending": false
  },
  "scores": {
    "reproducibility": 0.99,
    "falsification_resistance": 0.97,
    "evidence_quality": 0.95,
    "usage_reliability": 0.96,
    "verification_quality_score": 0.97,
    "context_compatibility": 1.0,
    "current_validity_score": 0.97,
    "bootstrap_verification_quality_score": null,
    "bootstrap_current_validity_score": null
  },
  "decision": {
    "verification_result": "fail",
    "status": "rejected",
    "authorized_reuse_mode": "none",
    "scope": "affected-applicability-only",
    "reason_codes": [
      "CRITICAL_FALSIFICATION"
    ],
    "recommended_validation_status": "rejected",
    "recommended_metabolic_status": "deprecated"
  }
}
```

This fragment assumes asset-wide
critical falsification for its proposed
resulting metabolic state.

A narrower contextual falsification
requires a scoped restriction instead.

Despite the high aggregate scores,
the affected reuse MUST be blocked.

---

## 31. Certificate Issuance

Certificate issuance MUST follow
an authorized evaluation procedure.

The reference issuance sequence is:

```mermaid
flowchart TD
    A[Resolve Asset Version] --> B[Resolve Evaluation Policy]
    B --> C[Collect Compatible Observations]
    C --> D[Evaluate Hard Gates]
    D --> E[Calculate Scores]
    E --> F[Evaluate Context]
    F --> G[Produce Decision]
    G --> H[Construct Certificate]
    H --> I[Validate Certificate Integrity]
    I --> J{Valid Representation?}
    J -->|No| X[Reject Issuance]
    J -->|Yes| K[Persist Immutable Snapshot]
    K --> L[Process Lifecycle Recommendation]
```

### 31.1 Issuance Requirements

Issuance requires:

1. Valid certificate identity.
2. Exact asset-version association.
3. Resolved evaluation configuration.
4. Traceable supporting observations.
5. Valid numerical calculations.
6. Consistent decision semantics.
7. Declared applicability scope.
8. Evaluation provenance.
9. Valid temporal metadata.

### 31.2 Failed Evaluation Certificates

A failed or unresolved evaluation
MAY produce a certificate snapshot
documenting its findings.

A certificate does not necessarily
represent successful verification.

### 31.3 Issuance Authority

Certificate issuance MUST occur through
an authorized evaluation process.

Stored reasoning content MUST NOT
authorize its own certificate issuance.

### 31.4 Transactional Issuance

When certificate issuance changes
validation or metabolic status,
the certificate and corresponding
operational transition MUST be
committed atomically.

---

## 32. PostgreSQL Persistence

Verification certificates are stored within:

`sie_validation_event`

A separate certificate table is not
required in the eleven-table MVP.

### 32.1 Relevant Database Fields

| Column | Type |
|---|---|
| id | UUID |
| entry_id | UUID |
| event_type | validation_event_type |
| context_id | TEXT |
| evaluation_profile | TEXT |
| formula_profile | TEXT |
| policy_id | TEXT |
| policy_version | TEXT |
| result | TEXT |
| certificate_id | TEXT |
| certificate | JSONB |
| provenance | JSONB |
| occurred_at | TIMESTAMPTZ |
| recorded_at | TIMESTAMPTZ |

### 32.2 Event Type Requirement

A certificate-bearing validation event MUST use:

```text
event_type = verification_decision
```

### 32.3 Certificate Identifier Constraint

```sql
UNIQUE (certificate_id)
```

### 32.4 Certificate Presence Constraint

The following illustrates the required
paired presence constraint.

```sql
CHECK (
    (
        certificate_id IS NULL
        AND certificate IS NULL
    )
    OR
    (
        certificate_id IS NOT NULL
        AND certificate IS NOT NULL
        AND event_type = 'verification_decision'
        AND jsonb_typeof(certificate) = 'object'
    )
)
```

The reference constraint set MUST additionally
verify required certificate fields.

### 32.5 Identifier Consistency

The following values MUST agree:

```text
sie_validation_event.certificate_id

certificate.certificate_id
```

### 32.6 Asset Consistency

```text
sie_validation_event.entry_id

certificate.record_id
```

The certificate asset_id and asset_version
MUST agree with the referenced sie_entry row.

### 32.7 Configuration Consistency

The certificate MUST agree with its
issuing validation event regarding:

- Context identifier
- Evaluation profile
- Formula profile
- Policy identifier
- Policy version
- Verification result

### 32.8 Immutability

Committed certificate-bearing events
MUST be protected from ordinary
UPDATE and DELETE operations.

---

## 33. Certificate Freshness

A stored certificate is a historical
evaluation snapshot.

Its current usability depends on
subsequent operational conditions.

The following factors MUST be considered:

- Current validation status
- Current metabolic status
- Current permissions
- Review deadline
- Applicable restrictions
- Current assumptions
- Current dependencies
- Current target context
- Subsequent verification observations
- Policy compatibility

### 33.1 Freshness Function

Conceptually:

```math
U(VC,t,c)=
I\land A\land P\land R\land D\land H
```

Where:

| Symbol | Meaning |
|---|---|
| I | Certificate and reference integrity |
| A | Current applicability |
| P | Current permission |
| R | Review requirements satisfied |
| D | Required dependencies remain applicable |
| H | Current mandatory conditions satisfied |

This is a conceptual eligibility condition,
not a calibrated numerical probability.

### 33.2 Additional Normal Reuse Requirements

Actual normal reuse additionally requires:

- Standard verification basis
- Empirical evaluation basis
- Applicable numerical thresholds
- Current verified validation status
- Current active metabolic status

### 33.3 Stale Certificate

A certificate is stale for a proposed use
when required current evaluation conditions
cannot be established.

Staleness does not mean that the
historical certificate is fabricated
or scientifically false.

### 33.4 Subsequent Observations

New observations do not necessarily
invalidate an earlier certificate.

Their relevance and effect MUST be
evaluated under the current policy.

### 33.5 Unknown Freshness

Unknown mandatory freshness conditions
MUST prevent normal reuse authorization.

---

## 34. Certificate Status Projection

Certificate status is derived from
current evaluation conditions.

It MUST NOT be implemented by
silently rewriting the original snapshot.

The reference status projection MAY use:

```text
current
stale
expired
superseded
restricted
invalidated
unresolved
```

| Status | Meaning |
|---|---|
| current | Applicable snapshot with resolved freshness requirements |
| stale | Reevaluation required |
| expired | Applicable review deadline reached |
| superseded | Replaced for a particular operational decision |
| restricted | Applicable reuse restriction exists |
| invalidated | Evaluation basis or authorization invalidated |
| unresolved | Required current information unavailable |

These values are derived operational
descriptions.

They are not additional PostgreSQL
metabolic status enumeration values.

### 34.1 Multiple Status Conditions

A certificate MAY satisfy more than
one projected condition.

For example, it MAY be expired
and restricted simultaneously.

Implementations SHOULD preserve all
applicable reasons.

### 34.2 Display Priority

If a single display label is required,
the proposed priority is:

```text
invalidated
restricted
unresolved
expired
stale
superseded
current
```

Display priority MUST NOT discard
other blocking conditions.

### 34.3 Current Does Not Mean Active

A current certificate MAY belong
to a dormant or otherwise inactive asset.

Current certificate status alone
does not authorize normal reuse.

---

## 35. Certificate Invalidation

Invalidation prevents an earlier certificate
from authorizing affected future reuse.

Possible invalidation causes include:

- Confirmed critical falsification
- Material observation correction
- Fabricated supporting evidence
- Invalid evaluation population
- Invalid required dependency
- Incorrect numerical calculation
- Unauthorized evaluation
- Material policy incompatibility
- Invalid certificate references

### 35.1 Historical Preservation

Certificate invalidation MUST NOT
erase the original certificate.

### 35.2 Invalidation Scope

Invalidation MUST preserve the affected:

- Certificate identity
- Reasoning asset version
- Context
- Components
- Evaluation conditions

### 35.3 Invalidation Event

Certificate invalidation MAY be represented
through existing validation and metabolism
event structures.

A reference payload MAY contain:

```json
{
  "restriction_action": "block",
  "restriction_id": "RST-VC-001",
  "certificate_refs": [
    "VGS-CERT-000001"
  ],
  "scope": {
    "context_id": "CTX-001"
  },
  "component_refs": [],
  "reason": "A material supporting observation was invalidated."
}
```

### 35.4 Critical Invalidation

Confirmed critical falsification MUST
establish an applicable blocking restriction
through the authorized lifecycle transaction.

### 35.5 Administrative Corrections

A certificate found to contain
an issuance or representation error
MUST remain historically identifiable.

A corrected certificate requires
a new certificate identity.

The original MUST NOT be silently replaced.

---

## 36. Certificate Supersession

A newer certificate MAY supersede
an earlier certificate for a declared
operational context.

The reference provenance object MAY contain:

```json
{
  "supersedes_certificate_refs": [
    "VGS-CERT-000001"
  ]
}
```

### 36.1 Supersession Rules

A superseding certificate MUST:

- Identify the superseded certificate.
- Reference the same asset record.
- Declare the affected applicability scope.
- Preserve its own evaluation configuration.
- Preserve its own supporting observations.
- Have a distinct certificate identifier.

### 36.2 Scope-Specific Supersession

A newer certificate for context X
MUST NOT automatically supersede
a valid certificate for context Y.

### 36.3 Supersession Is Not Falsification

Supersession does not establish
that an earlier evaluation was incorrect.

### 36.4 Supersession Graph

Certificate supersession relationships
MUST NOT contain self-references
or cycles.

### 36.5 Restriction Independence

Issuing a superseding certificate
MUST NOT silently release an applicable
blocking restriction.

Restrictions require explicit resolution
under the lifecycle protocol.

---

## 37. Certificate Recalculation

A certificate MUST preserve a sufficient
calculation basis for numerical inspection.

### 37.1 Recalculation Procedure

The reference procedure is:

1. Resolve the exact reasoning asset version.
2. Resolve historical evaluation profiles.
3. Resolve historical formula definitions.
4. Resolve contributing observations.
5. Validate observation population membership.
6. Reconstruct eligible observation counts.
7. Recalculate RS, FR, and UR.
8. Resolve or reconstruct EV and C assessments.
9. Recalculate the applicable aggregate scores.
10. Compare recalculated values with stored scores.
11. Report discrepancies and unresolved conditions.

### 37.2 Historical Recalculation

Historical recalculation MUST use
the original evaluation configuration.

It MUST NOT silently substitute
the newest formula version.

### 37.3 Contemporary Reevaluation

Current reevaluation MAY use
a newer authorized policy or formula.

It MUST produce a new evaluation
rather than modifying the earlier certificate.

### 37.4 Qualitative Assessment Boundary

Recalculation of VQS and CVS is distinct
from independent reproduction of
evidence or context assessments.

If EV or C was assigned through
an authorized qualitative evaluation,
its basis MUST remain inspectable.

Arithmetic reproducibility does not
establish scientific reproducibility.

### 37.5 Recalculation Results

Supported result descriptions include:

```text
consistent
inconsistent
unresolved
```

A consistent result establishes agreement
with the declared calculation basis.

It does not establish that the original
observations were scientifically correct.

---

## 38. Reference Calculation Algorithm

The following Python example illustrates
the numerical portion of certificate validation.

```python
from decimal import Decimal

ZERO = Decimal("0")
ONE = Decimal("1")


def decimal_score(value):
    if value is None:
        return None

    if isinstance(value, bool):
        raise ValueError("Boolean is not a score")

    result = Decimal(str(value))

    if not result.is_finite():
        raise ValueError("Non-finite score")

    if not ZERO <= result <= ONE:
        raise ValueError("Score outside allowed range")

    return result


def ratio(success, total):
    if success is None and total is None:
        return None

    if success is None or total is None:
        raise ValueError("Incomplete count pair")

    if type(success) is not int or type(total) is not int:
        raise ValueError("Counts must be integers")

    if success < 0 or total < 0:
        raise ValueError("Negative observation count")

    if success > total:
        raise ValueError("Invalid observation counts")

    if total == 0:
        return None

    return Decimal(success) / Decimal(total)


def calculate_standard_vqs(rs, fr, ev, ur):
    values = [
        decimal_score(rs),
        decimal_score(fr),
        decimal_score(ev),
        decimal_score(ur)
    ]

    if any(value is None for value in values):
        return None

    weights = [
        Decimal("0.3"),
        Decimal("0.3"),
        Decimal("0.2"),
        Decimal("0.2")
    ]

    return sum(
        (
            value * weight
            for value, weight in zip(values, weights)
        ),
        ZERO
    )


def calculate_bootstrap_vqs(rs, fr, ev):
    values = [
        decimal_score(rs),
        decimal_score(fr),
        decimal_score(ev)
    ]

    if any(value is None for value in values):
        return None

    return (
        Decimal("0.3") * values[0]
        + Decimal("0.3") * values[1]
        + Decimal("0.2") * values[2]
    ) / Decimal("0.8")


def calculate_cvs(vqs, compatibility):
    quality = decimal_score(vqs)
    context = decimal_score(compatibility)

    if quality is None or context is None:
        return None

    return quality * context
```

This example covers numerical calculation only.

It does not validate:

- Observation authenticity
- Population compatibility
- Evidence sufficiency
- Mandatory gates
- Certificate provenance
- Lifecycle authority
- Current operational eligibility

The complete implementation MUST
apply the declared precision policy,
including appropriate threshold comparison
and persisted-score validation.

---

## 39. Reference Certificate Validation Sequence

The reference validator MUST distinguish
historical certificate integrity from
current operational eligibility.

```text
Stage 1:
    Representation validation

Stage 2:
    Asset identity validation

Stage 3:
    Evaluation configuration resolution

Stage 4:
    Observation reference validation

Stage 5:
    Observation population validation

Stage 6:
    Numerical recalculation

Stage 7:
    Hard gate and decision consistency

Stage 8:
    Temporal consistency

Stage 9:
    Issuing event consistency

Stage 10:
    Current eligibility evaluation
```

Stages 1 through 9 evaluate the
historical certificate record.

Stage 10 evaluates whether the
certificate may support a current use.

Failure of current eligibility does
not necessarily invalidate historical
certificate integrity.

---

## 40. Reference Eligibility Algorithm

The following pseudocode illustrates
normal reuse certificate evaluation.

```python
def evaluate_certificate_for_normal_reuse(
    certificate,
    asset,
    context,
    policy,
    runtime
):
    if runtime.confirmed_critical_falsification is True:
        return reject("CRITICAL_FALSIFICATION")

    if runtime.applicable_restriction is True:
        return reject("ACTIVE_RESTRICTION")

    if certificate is None:
        return defer("CERTIFICATE_INVALID")

    if not validate_certificate_integrity(certificate):
        return reject("CERTIFICATE_INVALID")

    if not same_asset_version(certificate, asset):
        return reject("CERTIFICATE_INVALID")

    if certificate.evaluation_basis != "empirical":
        return reject("EMPIRICAL_VERIFICATION_REQUIRED")

    if certificate.evaluation_mode != "standard":
        return reject("STANDARD_VERIFICATION_REQUIRED")

    if certificate.decision.verification_result != "pass":
        return reject("VERIFICATION_REQUIREMENT_UNMET")

    if certificate.decision.status != "eligible":
        return reject("CERTIFICATE_INVALID")

    if certificate.decision.authorized_reuse_mode != "normal":
        return reject("CERTIFICATE_INVALID")

    if policy is None:
        return defer("POLICY_UNRESOLVED")

    if asset.validation_status != "verified":
        return reject("NOT_VERIFIED")

    if asset.metabolic_status != "active":
        return reject("NOT_ACTIVE")

    if not policy_compatible(certificate, policy):
        return defer("POLICY_UNRESOLVED")

    if not current_scope_matches(certificate, context):
        return reject("CONTEXT_MISMATCH")

    if not current_permission_granted(asset, context):
        return reject("PERMISSION_DENIED")

    if review_required_or_due(asset, certificate, policy):
        return defer("REVIEW_REQUIRED")

    gates = evaluate_current_hard_gates(
        asset,
        certificate,
        context,
        policy,
        runtime
    )

    if gates.has_failure:
        return reject(gates.reason_codes)

    if gates.has_unknown:
        return defer(gates.reason_codes)

    if not current_observations_sufficient(
        asset,
        context,
        policy
    ):
        return defer("OBSERVATIONS_INSUFFICIENT")

    if not current_numerical_requirements_satisfied(
        asset,
        certificate,
        context,
        policy
    ):
        return defer("VERIFICATION_REQUIREMENT_UNMET")

    if not certificate_decision_remains_applicable(
        certificate,
        asset,
        context,
        runtime
    ):
        return defer("CERTIFICATE_STALE")

    return eligible(
        certificate_ref=certificate.certificate_id,
        record_id=asset.record_id,
        state_revision=asset.state_revision,
        context_id=context.context_id
    )
```

This pseudocode is illustrative.

All helper functions MUST distinguish
failed, unknown, and successful conditions.

No unresolved mandatory condition
may be interpreted as successful.

The function evaluates a proposed
normal reuse of an already active asset.

Activation of a dormant asset requires
the separate VGS activation procedure.

---

## 41. Certificate and Lifecycle Transactions

### 41.1 Verification Transaction

A verification decision changing
validation status MUST atomically persist:

- Validation decision event
- Verification certificate
- Metabolism transition event
- Updated entry projection
- Advanced state revision

### 41.2 Activation Transaction

Activation MUST:

1. Resolve the applicable certificate.
2. Confirm current operational revision.
3. Evaluate current mandatory conditions.
4. Confirm current policy compatibility.
5. Validate the activation transition.
6. Persist the activation event.
7. Update the operational projection.
8. Commit atomically.

### 41.3 Critical Restriction Transaction

Confirmed critical findings MUST
atomically establish their applicable
reuse restriction.

### 41.4 Certificate Issuance Failure

A failed certificate issuance
MUST NOT leave an unauthorized
activation or partial lifecycle transition.

### 41.5 Historical Observation Boundary

Historical certificates MAY record
the evaluated state revision preceding
a successful operational transition.

The corresponding metabolism event
preserves the committed resulting revision.

---

## 42. Certificate Query Architecture

The reference implementation SHOULD
support certificate queries by:

- Certificate identifier
- Asset identifier
- Record identifier
- Asset version
- Evaluation context
- Evaluation mode
- Evaluation basis
- Evaluation policy
- Issuance time
- Verification result

### 42.1 Historical Certificate Query

Returns immutable certificate snapshots.

### 42.2 Current Certificate Query

Returns certificate candidates together
with separately evaluated freshness
and restriction information.

### 42.3 Latest Certificate Boundary

The latest certificate is not
necessarily the applicable certificate.

Certificate selection MUST consider:

- Exact asset version
- Applicability scope
- Evaluation mode
- Evaluation basis
- Policy compatibility
- Outstanding restrictions

### 42.4 Historical Views

The reference database MAY expose
certificate snapshots through:

```text
v_verification_history
```

A database view MUST NOT independently
authorize reasoning reuse.

---

## 43. Interoperability

Verification certificates are designed
to interoperate with the Kazene
research architecture.

| Framework | Intended Responsibility |
|---|---|
| Structural DNA | Evaluated reasoning structure |
| RTL | Structural and topology observations |
| RRG | Verification resource governance |
| RRAP | Verification resource accounting |
| RCV Ledger | Reuse and circulation observations |
| RAS | Asset and certificate persistence |
| VGS | Verification and eligibility evaluation |
| SIE | Future distributed reasoning infrastructure |

### 43.1 RRAP Integration

Certificates MAY reference verification
resource accounting observations.

Resource consumption does not independently
establish verification quality.

### 43.2 RCV Ledger Integration

Certificates MAY reference compatible
circulation and reuse observations.

Duplicate imported observations MUST NOT
inflate verification metrics.

### 43.3 Cross-Repository Verification

An imported certificate MUST undergo
local integrity and policy evaluation.

Foreign certificate identifiers
MUST NOT silently collide with
local certificate identities.

### 43.4 Integration Claims

Cross-repository certificate trust
is not established by v0.1.

External interoperability MUST NOT
be described as verified without
appropriate integration tests.

---

## 44. Security and Integrity

### 44.1 Certificate Authenticity Boundary

A structurally valid JSON certificate
does not independently establish
authenticity.

The reference implementation relies
on authorized evaluation procedures,
database integrity, and provenance records.

### 44.2 Untrusted Certificates

Imported certificates MUST be treated
as untrusted evaluation records
until their required references
and authority are evaluated.

### 44.3 Score Manipulation

Implementations MUST consider:

- Fabricated scores
- Fabricated observation counts
- Duplicate observation references
- Selective evidence exclusion
- Invalid context declarations
- Unauthorized policy substitution
- Incorrect formula selection

### 44.4 Replay Prevention

A previously valid certificate MUST NOT
authorize current reuse after an applicable
restriction or mandatory review condition.

### 44.5 Certificate Content Boundary

A certificate is evaluation data.

It MUST NOT automatically authorize:

- External tool execution
- File modification
- Financial transactions
- Policy changes
- Privilege escalation
- Unrestricted agent execution

### 44.6 Privacy

Certificate provenance SHOULD avoid
unnecessary sensitive information.

Historical preservation MUST NOT
override applicable privacy,
security, or deletion requirements.

### 44.7 Privileged Administrator Boundary

The reference implementation does not
claim tamper-proof protection against
privileged database administrators.

---

## 45. Future Cryptographic Extensions

Future certificate profiles MAY introduce:

- Canonical JSON serialization
- Content hashes
- Observation manifest hashes
- Digital signatures
- Issuer public keys
- Certificate trust chains
- Independent timestamping
- Distributed verification registries

These capabilities are not mandatory
in VGS v0.1.

A cryptographic signature MAY establish
integrity or signer authenticity
under an appropriate trust model.

It does not independently establish
the correctness of reasoning.

---

## 46. Prohibited Operations

A conforming certificate implementation MUST NOT:

1. Reassign a certificate identifier.
2. Modify an issued historical certificate.
3. Transfer a certificate to another asset version.
4. Treat a certificate as permanent truth.
5. Treat a certificate as unrestricted reuse authority.
6. Ignore applicable critical falsification.
7. Override mandatory gate failures using scores.
8. Convert unknown scores into favorable values.
9. Convert unknown observation counts into zero.
10. Count duplicate observations independently.
11. Calculate standard VQS with missing required metrics.
12. Store bootstrap scores as standard aggregate scores.
13. Convert a bootstrap certificate into a standard certificate in place.
14. Authorize normal reuse through bootstrap eligibility.
15. Authorize actual normal reuse using simulated certificates.
16. Silently redefine historical formula profiles.
17. Expand certificate scope without reevaluation.
18. Treat latest issuance time as automatic applicability.
19. Ignore subsequent restrictions.
20. Treat expired certificates as automatically usable.
21. Release unrelated restrictions through supersession.
22. Include future observations in historical calculations.
23. Create circular certificate authorization dependencies.
24. Treat arithmetic consistency as scientific proof.
25. Treat certificate possession as legal reuse permission.
26. Claim cryptographic authenticity without its implementation.
27. Automatically execute instructions embedded in certificate data.

---

## 47. Minimum Validation Cases

| Test ID | Scenario | Expected Result |
|---|---|---|
| VC-T001 | Valid certificate representation | Accept structurally |
| VC-T002 | Missing certificate identifier | Reject |
| VC-T003 | Duplicate certificate identity with different contents | Reject |
| VC-T004 | Identical certificate retry | Deduplicate |
| VC-T005 | Invalid protocol identifier | Reject |
| VC-T006 | Invalid asset UUID | Reject |
| VC-T007 | Nonpositive asset version | Reject |
| VC-T008 | Certificate record_id mismatches entry_id | Reject |
| VC-T009 | Certificate asset version mismatches entry | Reject |
| VC-T010 | Unknown evaluation mode | Reject |
| VC-T011 | Unknown evaluation basis | Preserve unresolved authorization |
| VC-T012 | Simulation certificate used for actual normal reuse | Block |
| VC-T013 | Bootstrap certificate used for normal reuse | Block |
| VC-T014 | Missing policy reference | Reject representation |
| VC-T015 | Unresolved policy version | Defer authorization |
| VC-T016 | Unresolved formula profile | Defer authorization |
| VC-T017 | Unresolved evidence profile | Defer authorization |
| VC-T018 | Negative state revision | Reject |
| VC-T019 | Incompatible snapshot state combination | Reject |
| VC-T020 | Score greater than one | Reject |
| VC-T021 | Score less than zero | Reject |
| VC-T022 | Non-finite score | Reject |
| VC-T023 | Null score | Preserve unknown |
| VC-T024 | Correct RS calculation | Accept |
| VC-T025 | Incorrect RS calculation | Reject |
| VC-T026 | Successful trials exceed valid trials | Reject |
| VC-T027 | Zero reproduction denominator | Require null RS |
| VC-T028 | Zero falsification denominator | Require null FR |
| VC-T029 | Zero eligible known usage outcomes | Require null UR |
| VC-T030 | Correct standard VQS | Accept |
| VC-T031 | Incorrect standard VQS | Reject |
| VC-T032 | Standard VQS with unknown UR | Reject non-null VQS |
| VC-T033 | Correct bootstrap VQS | Accept |
| VC-T034 | Bootstrap VQS stored as standard VQS | Reject |
| VC-T035 | Bootstrap selected despite known unfavorable UR | Reject |
| VC-T036 | Correct CVS calculation | Accept |
| VC-T037 | Incorrect CVS calculation | Reject |
| VC-T038 | Display rounding changes threshold result | Reject decision |
| VC-T039 | Negative observation count | Reject |
| VC-T040 | Incomplete numerator-denominator pair | Reject |
| VC-T041 | Duplicate observation reference | Reject or deduplicate |
| VC-T042 | Observation references wrong asset version | Reject unsupported inclusion |
| VC-T043 | Unknown evidence reference | Reject or defer |
| VC-T044 | Usage observation counted twice after correction | Reject aggregation |
| VC-T045 | Simulated observation included in empirical population | Reject aggregation |
| VC-T046 | Observation recorded after evaluation cutoff | Reject inclusion |
| VC-T047 | Certificate depends on its own future usage | Reject |
| VC-T048 | Critical falsification with high VQS | Block |
| VC-T049 | Unknown critical falsification assessment | Block or defer |
| VC-T050 | Mandatory assumption violation | Block |
| VC-T051 | Denied permission with successful verification | Reject reuse |
| VC-T052 | Mandatory review unresolved | Defer |
| VC-T053 | Certificate evaluated outside declared scope | Block |
| VC-T054 | Component certificate used for unsupported full reuse | Block |
| VC-T055 | Review deadline reached | Block or defer |
| VC-T056 | Issuance before evaluation time | Reject |
| VC-T057 | Certificate event type is not verification_decision | Reject |
| VC-T058 | Certificate identifier mismatches issuing event | Reject |
| VC-T059 | Certificate policy mismatches issuing event | Reject |
| VC-T060 | Certificate verification result mismatches event | Reject |
| VC-T061 | Issued certificate overwritten | Reject |
| VC-T062 | Historical certificate remains after restriction | Accept |
| VC-T063 | Current reuse attempted after critical restriction | Block |
| VC-T064 | New certificate explicitly supersedes old certificate | Accept if valid |
| VC-T065 | Certificate supersedes itself | Reject |
| VC-T066 | Certificate supersession cycle | Reject |
| VC-T067 | Supersession silently releases restriction | Reject |
| VC-T068 | Old certificate recalculated with original profile | Evaluate consistency |
| VC-T069 | Historical score overwritten by new formula | Reject |
| VC-T070 | Historical certificate integrity passes but current eligibility fails | Preserve history and block reuse |
| VC-T071 | Current certificate belongs to dormant asset | Block normal reuse |
| VC-T072 | Mandatory dependency changes after issuance | Reevaluate |
| VC-T073 | Unchanged asset revision but changed context | Reevaluate |
| VC-T074 | Concurrent state change during activation | Detect conflict |
| VC-T075 | Certificate issuance transaction fails | Roll back |
| VC-T076 | Imported certificate lacks supporting observations | Do not activate |
| VC-T077 | Failed evaluation produces historical certificate | Accept if consistent |
| VC-T078 | Evaluation error treated as confirmed falsification | Reject classification |
| VC-T079 | Unauthorized certificate issuance | Reject |
| VC-T080 | Structurally valid certificate claimed as cryptographically authenticated | Reject unsupported claim |

These cases describe expected implementation
behavior.

They do not represent completed software
or empirical test results.

---

## 48. Enforcement Architecture

| Requirement | Enforcement Layer |
|---|---|
| Certificate field types | JSON Schema |
| Required fields | JSON Schema |
| Score ranges | JSON Schema / validator |
| Observation count constraints | JSON Schema / validator |
| Certificate identity uniqueness | PostgreSQL |
| Exact asset-version association | PostgreSQL / validator |
| Event association | PostgreSQL / validator |
| Formula resolution | Registry validator |
| Evidence profile resolution | Registry validator |
| Numerical recalculation | Formula evaluator |
| Observation population integrity | Evaluation validator |
| Reference completeness | Transactional validator |
| Decision consistency | VGS |
| Historical immutability | Database triggers / authorized roles |
| Certificate freshness | Reuse evaluator |
| Restriction enforcement | VGS / lifecycle engine |
| Supersession integrity | Application validator |
| Issuance atomicity | Transactional implementation |
| Actor authorization | Authorized application layer |

JSON Schema alone cannot establish
observation authenticity, arithmetic
consistency, or scientific validity.

Application-level requirements MUST NOT
be presented as database-enforced guarantees.

---

## 49. Reference Implementation Files

```text
reasoning-asset-store/
├── specs/
│   ├── verification-certificate.md
│   ├── verification-gate-v0.1.md
│   ├── validity-model.md
│   └── lifecycle-protocol.md
│
├── schemas/
│   ├── verification-certificate.schema.json
│   ├── validation-event.schema.json
│   └── reuse-event.schema.json
│
├── registry/
│   ├── verification-policies.json
│   ├── formula-profiles.json
│   └── evidence-profiles.json
│
├── examples/
│   ├── verification-certificate.json
│   ├── bootstrap-evaluation.json
│   ├── validation-event.json
│   ├── critical-falsification.json
│   └── insufficient-evidence.json
│
├── scripts/
│   ├── validate.py
│   ├── evaluate_gate.py
│   ├── evaluate_validity.py
│   └── evaluate_reuse.py
│
├── sql/
│   ├── schema.sql
│   ├── constraints.sql
│   └── views.sql
│
└── tests/
    ├── test_schema.py
    ├── test_database.py
    ├── test_verification_gate.py
    └── test_validity.py
```

Certificate validation requirements MAY
be implemented within the existing
reference test files.

A separate certificate test file
is optional.

These files represent the planned
reference implementation.

---

## 50. Conformance Requirements

A conforming certificate implementation MUST:

- Preserve immutable evaluation snapshots.
- Maintain unique certificate identities.
- Preserve exact asset-version associations.
- Preserve evaluation mode and basis.
- Resolve applicable configuration versions.
- Preserve mandatory gate results.
- Preserve observation counts and references.
- Validate numerical calculations.
- Preserve unknown values.
- Distinguish standard and bootstrap scores.
- Preserve evaluation context and scope.
- Preserve review conditions.
- Preserve verification and reuse decisions separately.
- Maintain temporal consistency.
- Preserve evaluator provenance.
- Reject unsupported normal reuse authorization.
- Evaluate current certificate freshness.
- Preserve invalidation and supersession history.
- Maintain transactional integrity.
- Document enforcement limitations.

Certificate conformance does not
independently establish scientific validity,
production security, or full RAS conformance.

---

## 51. Research Limitations

The verification certificate remains
an experimental representation model.

Open research questions include:

- Minimum sufficient evaluation provenance
- Observation population scalability
- Evidence quality reproducibility
- Context compatibility reproducibility
- Appropriate numerical precision
- Certificate lifetime management
- Evaluator independence
- Cross-domain policy compatibility
- Certificate storage overhead
- Distributed certificate trust
- Resistance to observation manipulation
- Long-term historical reconstruction

The specification does not establish
that a certificate can fully represent
every form of reasoning verification.

Empirical and implementation evaluation
remain necessary.

---

## 52. Design Declaration

Verification is an event.

A certificate is the preserved
record of that event.

Validity is contextual.

Eligibility is operational.

History must remain inspectable
even when current authorization changes.

A certificate should preserve not only
that a reasoning asset was accepted,
but also:

Why it was accepted.

Under which conditions it was accepted.

Which observations supported it.

Which policies evaluated it.

Which limitations remained unresolved.

And which circumstances may prevent
its future use.

The objective is not to create
permanent labels of trust.

The objective is to preserve
the grounds on which trust was evaluated.

---

## Kazene Research Institute

### Verification Certificate Specification v0.1

**Preserve the Evaluation.**

**Trace the Evidence.**

**Reconstruct the Decision.**

**Maintain the Validity.**

---

End of Specification.
