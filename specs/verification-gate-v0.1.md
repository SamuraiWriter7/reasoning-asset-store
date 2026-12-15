
# Verification Gate Specification

## VGS v0.1 — Verification and Operational Eligibility

### The Verification and Metabolic Control Architecture of RAS

---

## 0. Specification Metadata

| Field | Value |
|---|---|
| Specification | Verification Gate Specification |
| Abbreviation | VGS |
| Version | 0.1.0 |
| Status | Experimental Draft |
| Date | 2026-12-15 |
| Parent Specification | RAS v0.1 |
| Parent Framework | Reasoning Management System |
| Gate Layers | 3 |
| Verification Dimensions | 5 |
| Implementation | JSON / Python / PostgreSQL |
| Organization | Kazene Research Institute |

This specification inherits the normative terminology
and invariant core defined in:

- `ras-v0.1.md`
- `reasoning-object.md`
- `data-model.md`
- `reuse-protocol.md`
- `lifecycle-protocol.md`

---

## 1. Purpose

Verification Gate Specification (VGS) defines the
control architecture through which reasoning assets
are admitted, verified, activated, restricted,
reevaluated, and potentially reactivated.

VGS addresses the distinction between preserving
reasoning and authorizing its operational reuse.

A reasoning asset may be structurally complete
without being correct.

It may have been verified in the past
without remaining applicable today.

It may have high aggregate evaluation scores
while containing a critical defect.

VGS therefore defines an explicit evaluation
architecture that separates:

- Structural admission
- Verification quality
- Evidence sufficiency
- Context compatibility
- Operational eligibility
- Continuous maintenance

VGS does not permanently certify truth.

Its objective is to evaluate whether a reasoning
asset satisfies declared requirements for
a specific form of use.

---

## 2. Fundamental Principles

### VGS-01: Preservation Is Not Authorization

A stored reasoning asset MUST NOT automatically
become eligible for normal reuse.

### VGS-02: Verification Is Conditional

Verification MUST reference declared criteria,
evidence, assumptions, context, and evaluation time.

### VGS-03: Mandatory Gate Priority

A failed or unresolved mandatory requirement
MUST NOT be overridden by an aggregate score.

### VGS-04: Observation Traceability

Every verification decision MUST preserve
its supporting observation references.

### VGS-05: Unknown Preservation

Unknown evaluation results MUST remain unknown.

### VGS-06: Version Specificity

Verification MUST identify the exact reasoning
asset version evaluated.

### VGS-07: Context Specificity

Verification and reuse authorization MUST preserve
their declared applicability scope.

### VGS-08: Continuous Evaluation

Historical verification MUST NOT establish
permanent operational eligibility.

### VGS-09: Policy Transparency

Evaluation policies and formulas MUST be explicit,
versioned, and traceable.

### VGS-10: Resource Governance

Verification MUST respect authorized resource
and operational boundaries.

### VGS-11: Distributed Observation

Multiple evaluators MAY contribute observations.

Evaluator plurality MUST NOT automatically
establish evaluator independence.

### VGS-12: Historical Integrity

New verification decisions MUST NOT silently
rewrite historical evaluation records.

### VGS-13: Authority Separation

The gate engine MUST NOT grant itself authority
to redefine its evaluation requirements.

### VGS-14: Evaluation Failure Separation

A failure of the evaluation process MUST NOT
automatically establish that reasoning is false.

---

## 3. Scope

### 3.1 Included

VGS v0.1 defines:

- Admission requirements
- Verification dimensions
- Mandatory gate evaluation
- Numerical evaluation profiles
- Observation sufficiency
- Evidence assessment
- Reproduction assessment
- Falsification assessment
- Usage reliability assessment
- Context compatibility
- Bootstrap evaluation
- Verification decisions
- Activation decisions
- Verification certificates
- Continuous evaluation triggers
- Metabolism recommendations
- Evaluation resource boundaries
- Policy registry requirements

### 3.2 Excluded

VGS v0.1 does not require:

- Autonomous truth determination
- Autonomous scientific discovery
- Autonomous evidence generation
- Autonomous counterexample generation
- Hidden AI reasoning extraction
- Distributed consensus infrastructure
- Autonomous policy modification
- Autonomous environmental monitoring
- Universal scientific certification
- Automatic irreversible asset deletion

---

## 4. Architectural Position

VGS operates within Reasoning Asset Store.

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
    +-- Asset Graph
    +-- Search Engine
    +-- Reuse Engine
    |
    +-- VGS
        |
        +-- Admission Gate
        +-- Activation Gate
        +-- Metabolism Gate
```

VGS is an internal control specification.

It does not require a separate repository,
database, or autonomous agent.

The reference implementation uses the
eleven-table RAS persistence architecture.

---

## 5. Gate Architecture

VGS defines three logical gate layers.

| Gate Layer | Responsibility |
|---|---|
| Admission Gate | Structural registration |
| Activation Gate | Verification and operational eligibility |
| Metabolism Gate | Continued eligibility and maintenance |

The three gate layers have distinct
decision responsibilities.

Passing one gate MUST NOT automatically
establish compliance with another.

```mermaid
flowchart TD
    A[Reasoning Object] --> B[Admission Gate]
    B -->|Accepted| C[Candidate Asset]
    B -->|Invalid| D[Reject Admission]

    C --> E[Verification Evaluation]
    E --> F{Verification Satisfied?}

    F -->|Yes| G[Verified Asset]
    F -->|No| H[Rejected or Deferred]

    G --> I[Activation Gate]
    I -->|Eligible| J[Active Asset]
    I -->|Not Eligible| K[Inactive Asset]

    J --> L[Reuse Observations]
    L --> M[Metabolism Gate]
    K --> M

    M -->|Maintain| J
    M -->|Reevaluate| E
    M -->|Restrict| K
    M -->|Revise| A
```

---

## 6. Admission Gate

The Admission Gate evaluates whether a reasoning
object satisfies registration and structural
requirements.

### 6.1 Draft Registration

An incomplete reasoning object MAY be registered
as a draft when its identity, minimum metadata,
provenance, and registration permission are valid.

A draft MUST begin with:

```text
validation_status = draft
metabolic_status = dormant
```

Draft registration MUST NOT authorize normal reuse.

### 6.2 Candidate Admission

Candidate admission requires:

- Valid record identifier
- Valid logical asset identifier
- Positive version number
- Supported asset type
- Nonempty title
- Explicit problem statement
- Complete Structural DNA components
- At least one reasoning step
- Explicit conclusion
- Valid local references
- Declared applicability
- Declared invalidation conditions
- Required provenance
- Declared permissions
- Valid structural relationships

Candidate admission MUST reject prohibited
dependency and derivation cycles.

### 6.3 Admission and Evidence

A structurally complete candidate MAY contain
insufficient empirical evidence.

Candidate admission MUST NOT require that
the reasoning already satisfies normal
activation criteria.

This separation permits the preservation of:

- Research hypotheses
- Failed reasoning
- Thought experiments
- Unverified methods
- Historical counterexamples

### 6.4 Admission Results

Supported admission decision values are:

```text
accepted
rejected
deferred
```

An accepted result permits the requested
registration or candidate transition.

It does not establish scientific validity.

### 6.5 Content Finalization

The first successful candidate admission
MUST establish the reasoning content
finalization boundary.

Subsequent substantive reasoning changes
MUST create a new asset version.

---

## 7. Verification Dimensions

VGS defines five primary verification dimensions.

| Gate | Dimension | Output |
|---|---|---|
| G1 | Structural Integrity | pass / fail / unknown |
| G2 | Reproducibility | RS |
| G3 | Falsification Resistance | FR |
| G4 | Evidence Quality | EV |
| G5 | Usage Reliability | UR |

These dimensions provide different forms
of verification information.

They MUST NOT be treated as interchangeable.

A numerical evaluation result MUST preserve
its supporting observation population.

---

## 8. G1 — Structural Integrity

### 8.1 Purpose

G1 evaluates whether the reasoning asset
contains an inspectable and internally
consistent explicit structure.

### 8.2 Required Structural Components

G1 MUST evaluate:

- Input definition
- Process definition
- Output definition
- Assumption definition
- Failure condition definition
- Reasoning step representation
- Conclusion representation
- Applicability representation
- Invalidation condition representation
- Provenance representation

### 8.3 Structural Checks

Additional structural checks include:

- Missing mandatory fields
- Invalid identifiers
- Duplicate local identifiers
- Unresolved assumption references
- Unresolved evidence references
- Invalid source references
- Invalid dependency relationships
- Prohibited graph cycles
- Incompatible lifecycle states

### 8.4 Semantic Checks

Semantic evaluation MAY identify:

- Undefined concepts
- Contradictory assumptions
- Unsupported conclusions
- Unexplained reasoning gaps
- Invalid causal interpretations
- Incompatible reasoning conditions

Semantic checks require an explicit
evaluation method.

The absence of a detected semantic defect
MUST NOT be treated as proof that no defect exists.

### 8.5 Result Representation

```json
{
  "gate_id": "G1",
  "result": "pass",
  "checks": {
    "input_defined": true,
    "process_defined": true,
    "output_defined": true,
    "assumptions_defined": true,
    "failure_conditions_defined": true,
    "local_references_valid": true,
    "relationship_graph_valid": true
  }
}
```

This fragment represents an illustrative
structural evaluation.

### 8.6 G1 Requirement

G1 MUST pass before normal activation.

A G1 result of fail or unknown
MUST block normal reuse.

Passing G1 does not establish
the truth of the reasoning conclusion.

---

## 9. G2 — Reproducibility

### 9.1 Purpose

G2 evaluates whether a recorded reasoning
structure produces sufficiently consistent
results under declared conditions.

### 9.2 Reproduction Trials

A reproduction trial MUST identify:

- Evaluated asset record
- Trial identity
- Evaluator
- Input conditions
- Expected outcome criteria
- Evaluation method
- Observed outcome
- Trial validity
- Observation time

Where applicable, the observation SHOULD preserve:

- Model identity
- Model version
- Execution environment
- Relevant configuration
- Random seed
- Dependencies
- Evaluator independence information

### 9.3 Reproducibility Score

```math
RS = \frac{N_{reproduced}}{N_{valid\ trials}}
```

Where:

- N_reproduced is the number of valid trials
  satisfying the declared reproduction criteria.

- N_valid trials is the number of trials
  eligible under the applicable evaluation profile.

### 9.4 Score Constraints

```math
0 \leq RS \leq 1
```

When no valid trials exist:

```text
RS = null
```

### 9.5 Reproduction Example

```text
Valid trials: 100

Successful reproductions: 84

RS = 84 / 100

RS = 0.84
```

### 9.6 Trial Classification

Trials SHOULD distinguish:

```text
reproduced
not_reproduced
unknown
excluded
error
```

The applicable profile MUST define
which trial outcomes contribute
to the denominator.

Unknown, excluded, and erroneous trials
MUST NOT be silently counted as successful.

Trial exclusion criteria MUST be declared
and applied consistently.

### 9.7 Semantic Equivalence

Reproduction does not necessarily require
identical wording.

An evaluation profile MAY accept:

- Equivalent conclusions
- Equivalent mathematical results
- Equivalent procedural outcomes
- Results within a declared tolerance

The equivalence criteria MUST remain traceable.

### 9.8 Evaluator Independence

Agreement among multiple AI models
does not independently establish truth.

Shared training sources, common dependencies,
similar evaluation prompts, or correlated
failure modes may reduce observation independence.

Multiple evaluator identifiers MUST NOT
automatically be counted as independent evidence.

### 9.9 Default Threshold

The initial experimental empirical policy uses:

```text
minimum_rs = 0.70
```

The minimum valid trial count
MUST be independently specified.

A high RS based on insufficient trials
MUST NOT satisfy observation sufficiency.

---

## 10. G3 — Falsification Resistance

### 10.1 Purpose

G3 evaluates the resistance of reasoning
to relevant counterexamples, contradictory
observations, and boundary-condition tests.

The objective is not merely to reproduce
the original reasoning.

The objective is to investigate conditions
under which the reasoning fails.

### 10.2 Challenge Categories

Falsification challenges MAY include:

- Counterexamples
- Reversed assumptions
- Alternative causal explanations
- Boundary conditions
- Missing variables
- Dependency failures
- Environmental changes
- Conflicting observations
- Alternative reasoning structures

### 10.3 Falsification Resistance Score

```math
FR =
\frac{N_{survived}}
{N_{valid\ challenges}}
```

Where:

- N_survived is the number of valid challenges
  that do not invalidate the evaluated claim
  within the declared test scope.

- N_valid challenges is the number of challenges
  eligible under the applicable evaluation profile.

### 10.4 Score Constraints

```math
0 \leq FR \leq 1
```

When no valid challenges exist:

```text
FR = null
```

### 10.5 Falsification Example

```text
Valid challenges: 50

Survived challenges: 39

FR = 39 / 50

FR = 0.78
```

### 10.6 Challenge Quality

A challenge population MUST preserve
its selection criteria.

Weak, irrelevant, or duplicated challenges
MUST NOT be used to artificially inflate FR.

Surviving a challenge MUST NOT establish
that all possible counterexamples
have been investigated.

### 10.7 Boundary Confirmation

A challenge outside the declared applicability
scope MAY confirm an existing limitation.

It MUST NOT automatically be counted
as falsification of an in-scope claim.

Conversely, a counterexample MUST NOT be
excluded merely because it is inconvenient.

The scope determination MUST be justified.

### 10.8 Challenge Outcomes

The reference challenge classification is:

```text
survived
falsified
inconclusive
excluded
error
```

Only challenges with resolved outcomes
and valid evaluation conditions MAY
contribute to the reference FR calculation.

Inconclusive challenges MUST remain visible
in observation metadata.

---

## 11. Critical Falsification

Critical falsification is a mandatory
operational restriction mechanism.

It is distinct from the aggregate FR metric.

### 11.1 Definition

A critical falsification is a confirmed
counterexample or contradiction that invalidates
a material reasoning claim, assumption,
or required dependency within a declared scope.

### 11.2 Criticality Requirements

Criticality MUST be assessed according to:

- Relevance to the reasoning claim
- Reliability of supporting evidence
- Applicability scope
- Materiality of the affected component
- Consequences for the conclusion
- Applicable evaluation policy

### 11.3 Result Domain

```text
true  = critical falsification confirmed

false = no critical falsification identified
        within the evaluated scope

null  = unresolved or not evaluated
```

False MUST NOT be interpreted as proof
that undiscovered counterexamples do not exist.

### 11.4 Mandatory Override

If an applicable critical falsification
is confirmed, affected normal reuse
MUST be blocked.

This requirement applies regardless of:

- Reproducibility Score
- Falsification Resistance
- Evidence Quality
- Usage Reliability
- Verification Quality Score
- Current Validity Score
- Previous verification status
- Historical popularity

### 11.5 Critical Falsification Example

```json
{
  "gate_id": "G3",
  "falsification_resistance": 0.98,
  "critical_falsification": true,
  "affected_scope": {
    "context_id": "CTX-002"
  },
  "decision": "blocked"
}
```

A high FR does not compensate
for a material confirmed counterexample.

### 11.6 Scoped Restriction

Critical falsification MUST preserve
its affected applicability scope.

A narrow contextual counterexample
MUST NOT automatically establish
universal asset invalidity.

### 11.7 Provisional Critical Findings

An unresolved potentially critical finding
MAY justify a provisional blocking restriction.

The finding MUST NOT be represented
as confirmed falsification until evaluated.

### 11.8 Atomic Restriction

Registration of confirmed critical falsification
and its applicable restriction MUST occur
within an atomic operational transaction.

The transaction MUST conform to:

`lifecycle-protocol.md`

---

## 12. G4 — Evidence Quality

### 12.1 Purpose

G4 evaluates the quality, relevance,
traceability, and sufficiency of evidence
associated with reasoning.

### 12.2 Evidence Categories

RAS defines six initial empirical
evidence categories.

| Level | Description |
|---|---|
| E0 | Thought experiment |
| E1 | Single observation |
| E2 | Multiple observations |
| E3 | Statistical evaluation |
| E4 | Peer-reviewed research |
| E5 | Long-term independent reproduction |

These categories describe evidence
characteristics.

They do not represent a universally
valid ordinal ranking of evidence strength.

### 12.3 Evidence Assessment Factors

An evidence profile MAY evaluate:

- Relevance
- Source traceability
- Observation quality
- Methodological transparency
- Independence
- Reproducibility
- Applicability
- Recency
- Contradicting evidence
- Known limitations

### 12.4 Evidence Quality Score

Evidence Quality is represented by:

```math
0 \leq EV \leq 1
```

The calculation or assignment of EV
MUST follow an explicit evidence profile.

There is no universal EV calculation
mandated by VGS v0.1.

### 12.5 Evidence Category Separation

An implementation MUST NOT assume:

```text
EV = evidence_level / 5
```

Evidence classification alone
does not establish numerical quality.

For example, a rigorous formal proof
may be more appropriate for a mathematical
claim than a large collection of observations.

A peer-reviewed publication may still
contain methodological limitations.

### 12.6 Default Empirical Requirement

The initial empirical profile
requires evidence consistent with E2
or an explicitly justified equivalent.

This minimum does not eliminate
relevance and quality requirements.

### 12.7 Domain-Specific Profiles

Future or specialized profiles MAY include:

```text
empirical-default-v0.1
formal-reasoning-v0.1
engineering-method-v0.1
failure-analysis-v0.1
experience-principle-v0.1
```

Each profile MUST define its own
evidence sufficiency requirements.

Profile identifiers in this section
are proposed identifiers.

Their use requires corresponding
registry definitions.

### 12.8 Contradicting Evidence

Contradicting evidence MUST remain
inspectable.

It MUST NOT be silently removed
or excluded to improve EV.

### 12.9 Unknown Evidence Quality

If the required evidence evaluation
has not been completed:

```text
EV = null
```

Unknown evidence quality MUST NOT
be substituted with a favorable score.

---

## 13. G5 — Usage Reliability

### 13.1 Purpose

G5 evaluates observed reasoning reuse outcomes.

Usage reliability provides feedback
from actual or controlled application
of reasoning assets.

### 13.2 Usage Reliability Formula

```math
UR =
\frac{N_{success}}
{N_{success}+N_{failure}}
```

### 13.3 Score Constraints

```math
0 \leq UR \leq 1
```

When no eligible known outcomes exist:

```text
UR = null
```

### 13.4 Usage Example

```text
Successful reuse: 880

Failed reuse: 120

Unknown outcomes: 40

Rejected requests: 60

UR = 880 / (880 + 120)

UR = 0.88
```

Unknown outcomes and rejected requests
are excluded from the UR denominator.

They MUST remain visible as separate counts.

### 13.5 Observation Population

Usage observations MUST be evaluated
within compatible populations.

Population requirements include:

- Exact reasoning asset version
- Relevant context
- Reuse mode
- Reuse type
- Outcome criteria
- Observation period
- Outcome basis
- Duplicate handling
- Correction handling

### 13.6 Partial Reuse

Successful partial reuse MUST NOT
automatically establish reliability
of the entire reasoning asset.

A profile MUST define whether
partial reuse observations contribute
to asset-level UR.

### 13.7 Evaluation Reuse

Controlled evaluation observations
MAY contribute to UR when explicitly
permitted by the applicable profile.

Their inclusion MUST preserve the
distinction between controlled evaluation
and normal operational use.

### 13.8 Empirical Separation

Simulated outcomes MUST NOT contribute
to empirical UR calculations.

Unknown outcome provenance MUST NOT
be silently interpreted as empirical.

### 13.9 Bootstrap Boundary

A newly created asset may have no usage
observations.

The absence of usage history MUST NOT
be interpreted as a failed verification
or evidence of reasoning falsity.

Bootstrap evaluation provides a controlled
path for collecting initial observations.

---

## 14. Observation Sufficiency

Numerical scores alone are insufficient
for verification decisions.

A score MUST preserve the observation
population from which it was derived.

### 14.1 Minimum Counts

Every applicable evaluation profile
MUST declare relevant minimum counts.

The reference experimental empirical
profile proposes:

| Observation | Proposed Minimum |
|---|---:|
| Valid reproduction trials | 10 |
| Valid falsification challenges | 10 |
| Known eligible usage outcomes | 10 |

These values are initial implementation
parameters.

They are not scientifically calibrated
sample-size recommendations.

Domain-specific profiles MAY require
substantially different observation counts.

### 14.2 Insufficient Observations

An evaluation MAY produce a numerical
score while failing observation sufficiency.

Example:

```text
Successful reproductions: 1

Valid reproduction trials: 1

RS = 1.0

Minimum required trials: 10

Observation sufficiency = fail
```

The numerical result remains valid
as a descriptive observation.

It does not satisfy the verification policy.

### 14.3 Effective Observation Count

Raw observation counts MUST remain
distinguishable from any independence-adjusted
or weighted observation counts.

The reference MVP uses explicit
observation inclusion and exclusion rules.

Advanced statistical dependence adjustment
is outside mandatory v0.1 scope.

### 14.4 Duplicate Observations

Duplicate event identifiers MUST NOT
inflate observation counts.

The same logical observation delivered
under different event identifiers MUST NOT
be counted independently when duplication
can be established.

### 14.5 Exclusion Transparency

Observation exclusions MUST preserve:

- Excluded observation references
- Exclusion reason
- Applicable inclusion criteria
- Responsible evaluator

Exclusion rules MUST NOT be changed
after observing results merely to
improve a score.

---

## 15. Hard Gates and Soft Gates

VGS distinguishes mandatory conditions
from aggregate numerical evaluation.

### 15.1 Hard Gates

The reference hard gate set includes:

| Hard Gate | Required Result |
|---|---|
| Structural integrity | pass |
| Mandatory assumptions | pass |
| Required dependencies | pass |
| Reuse permission | pass |
| Required evidence | pass |
| Required observations | pass |
| Critical falsification | false |
| Mandatory review pending | false |

Any required unknown or failed condition
MUST block affected normal reuse.

### 15.2 Soft Gates

The reference soft evaluation dimensions are:

```text
RS
FR
EV
UR
C
```

These dimensions MAY contribute
to numerical scores and ranking.

### 15.3 Threshold Requirements

A numerical metric MAY also have
a mandatory minimum threshold.

For example:

```text
RS >= minimum_rs
```

A high composite VQS MUST NOT compensate
for failure of a mandatory RS threshold.

### 15.4 Mandatory Gate Priority

The following decision structure applies:

```text
Mandatory conditions satisfied
        AND
Observation sufficiency satisfied
        AND
Required individual thresholds satisfied
        AND
Composite score requirements satisfied
        AND
Current context requirements satisfied
```

Every required condition MUST be satisfied.

### 15.5 Unknown Gate Results

A gate result MAY be:

```text
pass
fail
unknown
```

An evaluation process error MUST be
recorded separately from a substantive fail.

Unknown or erroneous mandatory evaluations
MUST NOT authorize normal reuse.

---

## 16. Verification Quality Score

VGS introduces the experimental
Verification Quality Score (VQS).

### 16.1 Standard Formula

```math
VQS =
0.3RS +
0.3FR +
0.2EV +
0.2UR
```

### 16.2 Reference Weights

| Dimension | Weight |
|---|---:|
| Reproducibility | 0.30 |
| Falsification resistance | 0.30 |
| Evidence quality | 0.20 |
| Usage reliability | 0.20 |

The weights sum to 1.0.

The reference formula identifier is:

```text
vqs-weighted-v0.1
```

### 16.3 Score Range

```math
0 \leq VQS \leq 1
```

### 16.4 Calculation Example

```text
RS = 0.84
FR = 0.78
EV = 0.90
UR = 0.88

VQS =
    0.3 × 0.84
  + 0.3 × 0.78
  + 0.2 × 0.90
  + 0.2 × 0.88

VQS =
    0.252
  + 0.234
  + 0.180
  + 0.176

VQS = 0.842
```

### 16.5 Missing Metrics

If a required standard metric is unknown:

```text
VQS = null
```

The standard formula MUST NOT silently
redistribute missing metric weights.

### 16.6 Formula Versioning

Every calculated VQS MUST identify
its formula profile.

Changing the weights or calculation
semantics requires a new formula version.

### 16.7 Interpretation Boundary

VQS is a composite experimental
evaluation score.

It MUST NOT be interpreted as:

- Probability of truth
- Statistical confidence level
- Universal reasoning quality
- Probability of future task success
- Independent proof of scientific validity

---

## 17. Bootstrap Verification

### 17.1 Purpose

Bootstrap verification addresses the absence
of initial usage observations.

Without a bootstrap mechanism, an asset
could require usage history before activation
while requiring activation before usage.

### 17.2 Bootstrap Formula

```math
VQS_{bootstrap} =
\frac{
0.3RS + 0.3FR + 0.2EV
}{0.8}
```

The reference formula identifier is:

```text
vqs-bootstrap-v0.1
```

### 17.3 Bootstrap Preconditions

Bootstrap evaluation requires:

- Finalized reasoning content
- Structural integrity
- Required reproduction observations
- Required falsification observations
- Required evidence
- Declared context
- Appropriate evaluation permission
- Authorized evaluation policy

Bootstrap evaluation is available
when standard UR is unknown because
initial eligible usage observations
are unavailable.

It MUST NOT be selected merely to exclude
an unfavorable known UR.

### 17.4 Calculation Example

```text
RS = 0.84
FR = 0.78
EV = 0.90
UR = null

Standard VQS = null

Bootstrap VQS =
(0.252 + 0.234 + 0.180) / 0.8

Bootstrap VQS = 0.8325
```

### 17.5 Bootstrap Context Compatibility

A bootstrap context-adjusted score
MAY be calculated as:

```math
CVS_{bootstrap}(t,c)
=
VQS_{bootstrap}(t)\times C(t,c)
```

It MUST remain distinguishable
from standard CVS.

### 17.6 Bootstrap Threshold

The reference experimental profile
proposes:

```text
bootstrap_minimum_cvs = 0.75
```

This threshold requires an explicit
bootstrap policy definition.

### 17.7 Bootstrap Verification Status

A reasoning asset MAY achieve verified
validation status under a declared
bootstrap verification policy.

The certificate MUST explicitly identify
the bootstrap verification basis.

Such an asset MUST remain in a compatible
non-active metabolic state until normal
activation requirements are satisfied.

Bootstrap verification MUST NOT establish
unrestricted normal reuse eligibility.

### 17.8 Controlled Evaluation Use

Bootstrap eligibility MAY authorize
controlled evaluation use.

Controlled evaluation use MUST preserve:

- Test boundaries
- Evaluation criteria
- Applicable permissions
- Resource budget
- Outcome provenance
- Appropriate safeguards

### 17.9 Transition to Standard Evaluation

Once sufficient eligible usage observations
exist, the asset MAY undergo
standard verification evaluation.

The standard evaluation MUST:

1. Calculate UR from eligible observations.
2. Resolve all required standard metrics.
3. Calculate standard VQS.
4. Calculate standard CVS.
5. Evaluate applicable mandatory gates.
6. Produce a new verification decision.
7. Issue a new certificate when applicable.

A bootstrap certificate MUST NOT be
silently converted into a standard certificate.

Normal activation remains a separate
lifecycle operation.

---

## 18. Current Validity Score

### 18.1 Purpose

Current Validity Score (CVS) evaluates
verification quality in relation to
a target context.

### 18.2 Formula

```math
CVS(t,c)=VQS(t)\times C(t,c)
```

Where:

| Symbol | Meaning |
|---|---|
| t | Evaluation time |
| c | Target context |
| VQS | Applicable verification quality |
| C | Context compatibility |

### 18.3 Context Compatibility Range

```math
0 \leq C(t,c) \leq 1
```

### 18.4 Calculation Example

```text
VQS = 0.842

Context compatibility = 0.70

CVS = 0.842 × 0.70

CVS = 0.5894
```

A reasoning asset may possess high
historical verification quality while
being unsuitable for the current context.

### 18.5 Context Assessment

Context compatibility MUST consider
the applicable evaluation profile.

Relevant factors MAY include:

- Assumption compatibility
- Domain compatibility
- Input compatibility
- Dependency compatibility
- Environmental compatibility
- Operational constraints
- Applicability boundaries

### 18.6 Mandatory Conditions

A favorable context compatibility score
MUST NOT override a violated mandatory
assumption or invalid required dependency.

### 18.7 Missing Context Information

When required context information
cannot be resolved:

```text
C = null
```

When standard VQS or C is unknown:

```text
CVS = null
```

### 18.8 Context Specificity

CVS MUST identify the evaluated context.

A CVS value calculated for one context
MUST NOT automatically authorize reuse
in a different context.

---

## 19. Evaluation Policy Registry

VGS evaluation requirements MUST be
defined through versioned policies.

The reference registry is:

`../registry/verification-policies.json`

### 19.1 Required Policy Information

A policy MUST define or resolve:

- Policy identifier
- Policy version
- Applicable asset types
- Evaluation profile
- Formula profile
- Evidence profile
- Mandatory gates
- Minimum observation counts
- Required numerical thresholds
- Permitted observation modes
- Outcome provenance requirements
- Review interval
- Inactivity policy
- Critical falsification handling
- Bootstrap conditions
- Resource boundaries

### 19.2 Reference Default Policy

The proposed initial reference policy is:

```json
{
  "policy_id": "VGS-DEFAULT-001",
  "policy_version": "0.1.0",
  "evaluation_profile": "empirical-default-v0.1",
  "formula_profile": "vqs-weighted-v0.1",
  "minimum_rs": 0.70,
  "activation_cvs": 0.75,
  "deprecation_cvs": 0.60,
  "minimum_observations": {
    "reproduction_trials": 10,
    "falsification_trials": 10,
    "known_usage_outcomes": 10
  },
  "review_interval_days": 365,
  "inactivity_archival_years": 3,
  "critical_falsification_override": true,
  "automatic_irreversible_deletion": false,
  "require_reactivation_review": true,
  "experimental": true
}
```

This example represents the proposed
reference policy parameters.

The complete policy registry MUST
resolve all required evidence,
formula, observation, and bootstrap rules.

### 19.3 Policy Immutability

An existing policy version MUST NOT
be silently redefined.

Policy revisions MUST preserve
historical policy definitions.

### 19.4 Unresolved Policies

An unknown or unresolved required policy
MUST block normal activation.

### 19.5 Policy Authority

Only authorized policy maintainers
MAY introduce or modify evaluation policies.

The gate engine MUST NOT lower
its own verification requirements
without authorized policy revision.

---

## 20. Formula Registry

Evaluation formulas are defined in:

`../registry/formula-profiles.json`

The reference profiles include:

```text
vqs-weighted-v0.1
vqs-bootstrap-v0.1
```

### 20.1 Formula Requirements

Every formula profile MUST define:

- Formula identifier
- Formula version
- Required metrics
- Metric weights
- Missing-value behavior
- Output range
- Calculation semantics

### 20.2 Calculation Precision

The reference implementation SHOULD use
decimal-compatible arithmetic.

Threshold comparisons MUST use
the declared calculation precision.

Display rounding MUST NOT silently
change eligibility decisions.

### 20.3 Recalculation

New formula profiles MAY be applied
to historical compatible observations
for research comparison.

Recalculation MUST NOT overwrite
historical certificate scores.

---

## 21. Evidence Profile Registry

Evidence evaluation profiles are defined in:

`../registry/evidence-profiles.json`

Each evidence profile MUST define:

- Profile identifier
- Profile version
- Applicable reasoning domains
- Accepted evidence characteristics
- Required evidence conditions
- Evidence quality evaluation method
- Evidence sufficiency requirements
- Contradicting evidence handling
- Known limitations

An evidence profile MUST NOT treat
all reasoning domains as requiring
identical evidence structures.

Unknown evidence profile references
MUST block decisions that depend
on those profiles.

---

## 22. Verification Decision Model

VGS separates verification decisions
from activation decisions.

### 22.1 Verification Results

Supported verification results are:

```text
pass
fail
unknown
error
```

| Result | Meaning |
|---|---|
| pass | Declared verification policy satisfied |
| fail | Required verification condition not satisfied |
| unknown | Evaluation remains unresolved |
| error | Evaluation process failed |

### 22.2 Activation Results

Supported activation decisions are:

```text
eligible
rejected
deferred
```

### 22.3 Decision Separation

The following combinations are possible:

| Verification | Activation | Interpretation |
|---|---|---|
| pass | eligible | Activation candidate |
| pass | deferred | Verified but additional conditions unresolved |
| pass | rejected | Verified but proposed use unsuitable |
| fail | rejected | Required verification failed |
| unknown | deferred | Verification incomplete |
| error | deferred | Evaluation process unsuccessful |

Verification success MUST NOT
automatically establish activation.

### 22.4 Lifecycle Authority

VGS produces evaluation and eligibility
decisions.

Committed lifecycle changes MUST occur
through the authorized transition
mechanism defined in:

`lifecycle-protocol.md`

VGS MUST NOT bypass transition guards.

---

## 23. Normal Activation Requirements

Normal activation requires:

```text
Structural integrity = pass

AND

Mandatory assumptions = pass

AND

Required dependencies = pass

AND

Reuse permission = pass

AND

Required evidence = pass

AND

Required observations = pass

AND

Critical falsification = false

AND

Mandatory review pending = false

AND

Standard RS >= required minimum

AND

Standard CVS >= activation threshold

AND

Applicable verification decision exists

AND

No applicable blocking restriction
```

Activation MUST additionally satisfy
the required lifecycle state conditions.

The reference activation transition is:

```text
verified / dormant
        |
        v
verified / active
```

The activation decision MUST preserve
the applicable policy and certificate.

---

## 24. Default Threshold Regions

The reference policy defines
three numerical regions.

| CVS Region | Recommendation |
|---|---|
| CVS >= 0.75 | Activation candidate |
| 0.60 <= CVS < 0.75 | Reevaluation required |
| CVS < 0.60 | Deprecation candidate |
| CVS = null | Normal authorization unavailable |

These recommendations apply only
after mandatory gate evaluation.

### 24.1 Activation Region

A qualifying CVS does not independently
authorize normal activation.

### 24.2 Reevaluation Region

An asset in the intermediate region
MUST NOT be treated as normally eligible
under the default policy.

### 24.3 Deprecation Region

A low CVS MAY justify a restriction
or deprecation recommendation.

Its scope MUST be preserved.

### 24.4 Threshold Separation

Activation and deprecation thresholds
are distinct.

The intermediate region provides
a separate reevaluation condition.

The thresholds MUST NOT be interpreted
as an authorization to maintain normal reuse
below the activation requirement.

---

## 25. Verification Certificate

A completed verification decision
MUST produce or reference an immutable
evaluation snapshot.

The verification certificate preserves
the evaluation basis and decision.

### 25.1 Certificate Structure

The logical certificate contains:

```text
Verification Certificate
├── Certificate Identity
├── Protocol Version
├── Asset Identity
│   ├── asset_id
│   ├── record_id
│   └── asset_version
├── Evaluation Profile
├── Formula Profile
├── Policy Reference
├── Context
├── Validation Status
├── Metabolic Status
├── Hard Gate Results
├── Numerical Scores
├── Observation Counts
├── Applicability
├── Review Metadata
├── Decision
├── Provenance
└── Evaluation Time
```

### 25.2 Snapshot Semantics

A verification certificate is
a historical evaluation snapshot.

It MUST NOT be interpreted as
a permanent truth certificate.

### 25.3 Certificate Identity

Each certificate MUST have
a unique certificate identifier.

### 25.4 Version Association

A certificate MUST reference
the exact evaluated reasoning record.

It MUST NOT be transferred
to another reasoning version.

### 25.5 Certificate Freshness

Current eligibility MUST consider:

- Subsequent validation observations
- Subsequent metabolism events
- Applicable restrictions
- Permission changes
- Review deadlines
- Dependency changes
- Context changes
- Policy compatibility

### 25.6 Detailed Representation

The complete certificate contract is
defined in:

`verification-certificate.md`

The machine-readable schema is:

`../schemas/verification-certificate.schema.json`

---

## 26. Validation Events

Verification observations are persisted in:

`sie_validation_event`

### 26.1 Supported Event Categories

```text
structural_validation
reproduction
falsification
evidence_review
applicability_review
verification_decision
```

### 26.2 Required Event Information

Every validation event MUST preserve:

- Unique event identifier
- Exact reasoning record
- Event category
- Evaluation context
- Responsible actor
- Evaluation profile
- Applied policy
- Evaluation result
- Observation provenance
- Observation time
- Recording time

Applicable event-specific fields
MUST preserve trial counts, evidence,
scores, or certificate information.

### 26.3 Observation Example

```json
{
  "event_id": "70000000-0000-4000-8000-000000000001",
  "record_id": "10000000-0000-4000-8000-000000000002",
  "event_type": "reproduction",
  "context_id": "CTX-001",
  "actor": "reproducer-001",
  "evaluation_profile": "empirical-default-v0.1",
  "policy_id": "VGS-DEFAULT-001",
  "policy_version": "0.1.0",
  "formula_profile": null,
  "result": "pass",
  "valid_trials": 100,
  "successful_trials": 84,
  "critical_falsification": null,
  "evidence_level": null,
  "evidence_quality": null,
  "context_compatibility": null,
  "resource_cost": null,
  "cost_unit": null,
  "measurement_type": null,
  "certificate_id": null,
  "certificate": null,
  "payload": {
    "trial_protocol": "reproduction-example-v0.1",
    "outcome_basis": "simulation",
    "excluded_trials": 0,
    "experimental": true
  },
  "provenance": {
    "evaluation_method": "illustrative simulation",
    "independence_established": false
  },
  "occurred_at": "2026-12-15T00:00:00Z",
  "recorded_at": "2026-12-15T00:00:01Z"
}
```

This event is synthetic.

It MUST NOT contribute to an empirical
verification population.

The example illustrates event representation,
not completed experimental validation.

### 26.4 Event Immutability

Committed validation events MUST NOT
be overwritten during ordinary operation.

Corrections MUST remain traceable.

---

## 27. Observation Aggregation

Verification scores MAY be derived
from multiple validation and usage events.

### 27.1 Aggregation Compatibility

Aggregated observations MUST preserve
compatible evaluation conditions.

Relevant dimensions include:

- Exact asset version
- Evaluation context
- Evaluation profile
- Policy compatibility
- Trial definitions
- Outcome criteria
- Observation period
- Outcome provenance
- Independence requirements

### 27.2 Weighted Populations

The reference RS and FR formulas
aggregate eligible trial counts.

An implementation MUST NOT calculate
a simple average of individual trial-batch
ratios when batch sizes differ.

Example:

```text
Batch A:
9 successful trials / 10 valid trials

Batch B:
50 successful trials / 100 valid trials

Combined RS:

(9 + 50) / (10 + 100)

RS = 59 / 110

RS = approximately 0.53636
```

The unweighted average of 0.9 and 0.5
would produce 0.7 and would not represent
the combined trial population.

### 27.3 Corrections and Supersession

Corrected observations MUST NOT
be counted independently from the
observations they replace.

An unresolved correction MUST trigger
reevaluation of the affected aggregate.

### 27.4 Observation Windows

The applicable policy MUST define
relevant observation windows.

Historical observations MAY remain
stored while becoming unsuitable
for current score calculation.

### 27.5 Simulation Separation

Simulated verification observations
MUST remain separate from empirical
verification populations.

This requirement applies to:

- Reproduction
- Falsification
- Evidence evaluation
- Usage reliability
- Context evaluation

A simulated certificate MUST NOT authorize
actual normal operational reuse.

---

## 28. Metabolism Gate

### 28.1 Purpose

The Metabolism Gate evaluates
whether previously admitted and verified
reasoning assets remain operationally suitable.

### 28.2 Reevaluation Triggers

Triggers include:

- Review deadline
- Environmental drift
- Assumption change
- Dependency invalidation
- New supporting evidence
- New contradicting evidence
- Critical falsification
- Repeated reuse failure
- Policy revision
- Extended inactivity
- Resource budget limitations

### 28.3 Supported Recommendations

The Metabolism Gate MAY recommend:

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

A recommendation is not a committed
lifecycle transition.

### 28.4 Aging

Time-based reevaluation requirements
MUST follow the applicable policy.

The initial default interval is 365 days.

Elapsed time alone MUST NOT establish
scientific invalidity.

### 28.5 Inactivity

The initial inactivity archival
review threshold is three calendar years.

Inactivity MAY justify operational
archival review.

It MUST NOT establish obsolescence.

### 28.6 Environmental Drift

Recorded drift observations MUST identify
affected assumptions, dependencies,
or applicability conditions.

Autonomous environmental monitoring
is outside mandatory v0.1 scope.

### 28.7 Critical Findings

Confirmed critical falsification
MUST establish the appropriate
blocking restriction.

A scheduled reevaluation process
MUST NOT delay required restriction
of confirmed critical findings.

### 28.8 Reactivation

Reactivation requires current evaluation
and applicable lifecycle authorization.

Restricted reasoning MUST NOT
return directly to active status.

Detailed maintenance procedures are defined in:

`metabolism-protocol.md`

---

## 29. Gate Evaluation Priority

Mandatory findings take precedence
over composite numerical evaluation.

The reference priority order is:

```text
Priority 1:
Confirmed applicable critical falsification

Priority 2:
Permission and operational boundary violations

Priority 3:
Mandatory structural, assumption,
dependency, or evidence failures

Priority 4:
Unresolved mandatory conditions

Priority 5:
Observation sufficiency

Priority 6:
Individual numerical thresholds

Priority 7:
Composite verification and validity scores

Priority 8:
Activation or maintenance recommendations
```

An implementation MAY evaluate these
conditions in a different computational order
for efficiency.

It MUST preserve their decision precedence.

A lower-priority favorable result MUST NOT
override a higher-priority blocking condition.

Known blocking findings MUST remain visible
even when other evaluation information
cannot be resolved.

---

## 30. Resource-Aware Verification

Verification consumes computational,
human, temporal, and operational resources.

VGS MUST NOT assume unlimited
evaluation capacity.

### 30.1 Evaluation Budget

A verification request SHOULD define:

- Maximum resource expenditure
- Resource unit
- Permitted evaluation methods
- Maximum evaluation duration
- Scope of investigation
- Authorized external operations

### 30.2 Budget Exhaustion

When an authorized resource budget
is exhausted, evaluation MUST stop
or defer the affected operation.

Budget exhaustion MUST NOT be recorded
as successful verification.

### 30.3 Verification Priority

Maintenance priority MAY consider:

| Factor | Meaning |
|---|---|
| Risk | Consequences of incorrect reasoning |
| Drift | Magnitude of environmental change |
| Dependency | Impact on related reasoning assets |
| Uncertainty | Evaluation information limitations |
| Demand | Expected reuse requirements |
| Cost | Expected verification expenditure |

The reference MVP does not mandate
a universal priority formula.

### 30.4 Resource Accounting

Verification resource observations
MAY be persisted in validation events.

Measured, estimated, and simulated costs
MUST remain distinguishable.

### 30.5 RRG Boundary

RRG MAY provide resource allocation policies.

Resource allocation MUST NOT override
mandatory VGS restrictions.

### 30.6 RRAP Boundary

RRAP MAY provide resource accounting
and consumption observations.

Resource expenditure does not independently
establish evaluation quality.

---

## 31. Distributed Verification Roles

VGS separates logical verification roles.

| Role | Responsibility |
|---|---|
| Creator | Produce reasoning assets |
| Validator | Evaluate structural and evidential requirements |
| Reproducer | Conduct reproduction trials |
| Challenger | Conduct falsification challenges |
| Evidence Reviewer | Evaluate evidence quality |
| Consumer | Record reasoning reuse outcomes |
| Policy Maintainer | Define authorized evaluation policies |
| Gate Engine | Evaluate declared decision rules |

### 31.1 Role Independence

An actor MAY perform multiple roles
when the applicable policy permits.

Role multiplicity MUST NOT automatically
establish evaluator independence.

### 31.2 Conflict of Interest

Relevant conflicts of interest
SHOULD remain identifiable.

Self-evaluation MAY provide observations
but MUST NOT be represented as
independent external verification.

### 31.3 Provenance

Every verification observation
MUST preserve evaluator provenance.

### 31.4 Accountability

Distributed observation does not
eliminate decision accountability.

Verification authority, policy authority,
and operational transition authority
MUST remain distinguishable.

### 31.5 Consensus Boundary

VGS v0.1 does not implement
distributed consensus or universal
cross-repository trust.

---

## 32. Reference Verification Algorithm

The following pseudocode illustrates
the reference verification logic.

```python
def evaluate_verification(asset, observations, policy, mode):

    if asset is None:
        return result("unknown", "ASSET_NOT_FOUND")

    if policy is None:
        return result("unknown", "POLICY_UNRESOLVED")

    if not asset.finalized:
        return result("fail", "ASSET_NOT_FINALIZED")

    structure = evaluate_structure(asset, observations)

    if structure == "fail":
        return result("fail", "STRUCTURE_INVALID")

    if structure != "pass":
        return result("unknown", "STRUCTURE_UNKNOWN")

    evidence = evaluate_evidence(
        asset,
        observations,
        policy
    )

    if evidence.result == "error":
        return result("error", "EVALUATION_ERROR")

    if evidence.result == "fail":
        return result("fail", "EVIDENCE_INSUFFICIENT")

    if evidence.result != "pass":
        return result("unknown", "EVIDENCE_UNKNOWN")

    metrics = derive_compatible_metrics(
        asset,
        observations,
        policy,
        mode
    )

    if metrics.critical_falsification is True:
        return result(
            "fail",
            "CRITICAL_FALSIFICATION"
        )

    if metrics.critical_falsification is None:
        return result(
            "unknown",
            "FALSIFICATION_UNKNOWN"
        )

    if not metrics.observations_sufficient:
        return result(
            "unknown",
            "OBSERVATIONS_INSUFFICIENT"
        )

    if metrics.rs is None:
        return result("unknown", "SCORE_UNKNOWN")

    if metrics.rs < policy.minimum_rs:
        return result("fail", "RS_BELOW_THRESHOLD")

    if mode == "bootstrap":

        if metrics.ur is not None:
            return result(
                "fail",
                "BOOTSTRAP_NOT_APPLICABLE"
            )

        score = calculate_bootstrap_vqs(metrics)

    elif mode == "standard":

        score = calculate_standard_vqs(metrics)

    else:
        return result(
            "error",
            "UNSUPPORTED_EVALUATION_MODE"
        )

    if score is None:
        return result("unknown", "SCORE_UNKNOWN")

    quality_check = evaluate_verification_policy(
        metrics,
        score,
        policy,
        mode
    )

    if quality_check != "pass":
        return result(
            quality_check,
            "VERIFICATION_REQUIREMENT_UNMET"
        )

    return result(
        "pass",
        "VERIFICATION_PASSED",
        metrics=metrics,
        score=score,
        mode=mode
    )
```

This pseudocode is illustrative.

The complete implementation MUST additionally
preserve evaluation provenance, observation
references, resource limits, and all policy
requirements.

Blocking findings MUST NOT be discarded
because an earlier evaluation stage
returns an unresolved result.

Confirmed critical findings MUST invoke
the required restriction transaction
independently of ordinary score calculation.

---

## 33. Reference Activation Algorithm

The following pseudocode illustrates
normal activation evaluation.

```python
def evaluate_activation(
    asset,
    verification,
    context,
    policy,
    runtime
):
    if asset is None:
        return defer("ASSET_NOT_FOUND")

    if runtime.critical_falsification is True:
        return reject("CRITICAL_FALSIFICATION")

    if runtime.permission == "fail":
        return reject("PERMISSION_DENIED")

    if policy is None:
        return defer("POLICY_UNRESOLVED")

    if verification is None:
        return defer("VERIFICATION_UNAVAILABLE")

    if verification.mode != "standard":
        return reject("STANDARD_VERIFICATION_REQUIRED")

    if verification.result != "pass":
        return reject_or_defer(
            verification.result
        )

    if asset.validation_status != "verified":
        return reject("NOT_VERIFIED")

    if asset.metabolic_status != "dormant":
        return reject("INVALID_ACTIVATION_STATE")

    hard_gates = evaluate_hard_gates(
        asset,
        context,
        policy,
        runtime
    )

    if hard_gates.has_failure:
        return reject(hard_gates.reason_codes)

    if hard_gates.has_unknown:
        return defer(hard_gates.reason_codes)

    if runtime.review_pending:
        return defer("REVIEW_REQUIRED")

    if runtime.applicable_restriction:
        return reject("ACTIVE_RESTRICTION")

    if not runtime.certificate_applicable:
        return defer("CERTIFICATE_INVALID")

    compatibility = evaluate_context(
        asset,
        context,
        policy
    )

    if compatibility is None:
        return defer("CONTEXT_UNKNOWN")

    if verification.standard_vqs is None:
        return defer("SCORE_UNKNOWN")

    cvs = calculate_cvs(
        verification.standard_vqs,
        compatibility
    )

    if cvs < policy.activation_cvs:
        return reject("CVS_BELOW_THRESHOLD")

    if not runtime.resource_budget_available:
        return defer("RESOURCE_BUDGET_EXHAUSTED")

    return eligible(
        record_id=asset.record_id,
        context_id=context.context_id,
        certificate_ref=verification.certificate_ref,
        state_revision=asset.state_revision,
        current_validity_score=cvs
    )
```

An eligible result authorizes consideration
of the activation transition.

It MUST NOT directly modify persisted
lifecycle states.

The resulting transition MUST be validated
and committed through the lifecycle protocol.

The runtime conditions MUST be evaluated
from current observations and permissions,
not merely supplied as untrusted Boolean claims.

---

## 34. Transaction Architecture

VGS-related database operations MUST
preserve transactional integrity.

### 34.1 Verification Decision Transaction

A committed verification transition
MUST preserve:

1. Applicable evaluation observations.
2. Verification decision.
3. Certificate snapshot.
4. Metabolism transition event.
5. Updated operational projection.
6. Advanced state revision.

### 34.2 Activation Transaction

An activation transaction MUST:

1. Resolve the exact reasoning record.
2. Lock or protect the current operational state.
3. Confirm the expected state revision.
4. Resolve the applicable verification certificate.
5. Evaluate current mandatory conditions.
6. Validate the lifecycle activation transition.
7. Record the activation event.
8. Update the operational projection.
9. Commit atomically.

### 34.3 Critical Restriction Transaction

A confirmed critical falsification
transaction MUST:

1. Register the validation observation.
2. Determine the applicable restriction scope.
3. Register the blocking restriction.
4. Update the operational projection if required.
5. Advance the state revision.
6. Commit atomically.

### 34.4 Failure Handling

A failed transaction MUST NOT leave
a partially committed verification
or lifecycle decision.

### 34.5 Observation History

Ordinary VGS operations MUST NOT
modify historical observation records.

---

## 35. Decision Reason Codes

The reference gate engine defines
machine-readable decision reasons.

| Code | Meaning |
|---|---|
| ADMISSION_PASSED | Structural admission successful |
| ADMISSION_FAILED | Structural admission unsuccessful |
| ASSET_NOT_FOUND | Referenced asset unavailable |
| ASSET_NOT_FINALIZED | Reasoning content not finalized |
| STRUCTURE_INVALID | Structural requirement failed |
| STRUCTURE_UNKNOWN | Required structural evaluation unresolved |
| EVIDENCE_INSUFFICIENT | Required evidence unavailable |
| EVIDENCE_UNKNOWN | Evidence assessment unresolved |
| OBSERVATIONS_INSUFFICIENT | Required observation counts insufficient |
| RS_BELOW_THRESHOLD | Reproducibility threshold not satisfied |
| FR_BELOW_THRESHOLD | Applicable falsification threshold not satisfied |
| CRITICAL_FALSIFICATION | Applicable critical counterexample confirmed |
| FALSIFICATION_UNKNOWN | Required critical assessment unresolved |
| ASSUMPTION_VIOLATED | Mandatory assumption violated |
| ASSUMPTION_UNKNOWN | Mandatory assumption unresolved |
| DEPENDENCY_INVALID | Required dependency invalid |
| DEPENDENCY_UNKNOWN | Required dependency unresolved |
| CONTEXT_MISMATCH | Target context unsuitable |
| CONTEXT_UNKNOWN | Required context information unavailable |
| PERMISSION_DENIED | Required permission not granted |
| SCORE_UNKNOWN | Required score unavailable |
| VQS_BELOW_THRESHOLD | Applicable quality threshold not satisfied |
| CVS_BELOW_THRESHOLD | Current validity threshold not satisfied |
| BOOTSTRAP_NOT_APPLICABLE | Bootstrap profile unsuitable |
| STANDARD_VERIFICATION_REQUIRED | Standard verification required |
| VERIFICATION_REQUIREMENT_UNMET | Verification policy not satisfied |
| VERIFICATION_PASSED | Verification policy satisfied |
| VERIFICATION_UNAVAILABLE | Required verification decision unavailable |
| NOT_VERIFIED | Required validation status unavailable |
| INVALID_ACTIVATION_STATE | Activation transition unavailable |
| ACTIVATION_ELIGIBLE | Activation requirements satisfied |
| ACTIVE_RESTRICTION | Applicable blocking restriction exists |
| REVIEW_REQUIRED | Mandatory reevaluation pending |
| CERTIFICATE_INVALID | Certificate unsuitable |
| CERTIFICATE_STALE | Certificate requires reevaluation |
| POLICY_UNRESOLVED | Required evaluation policy unavailable |
| PROFILE_UNRESOLVED | Required evaluation profile unavailable |
| RESOURCE_BUDGET_EXHAUSTED | Evaluation budget exhausted |
| EVALUATION_ERROR | Evaluation process unsuccessful |
| UNSUPPORTED_EVALUATION_MODE | Requested evaluation mode unsupported |
| STATE_CONFLICT | Operational state changed during evaluation |

Reason codes MUST preserve their
associated evaluation context.

Multiple reason codes MAY be returned
for one evaluation.

---

## 36. External Interoperability

VGS is designed to interoperate with
related Kazene research specifications.

| Framework | Intended Responsibility |
|---|---|
| Structural DNA | Reasoning structure representation |
| RTL | Structural and topology analysis |
| RRG | Verification resource allocation |
| RRAP | Verification resource accounting |
| RCV Ledger | Reuse and circulation observations |
| QRS | Question evaluation metadata |
| QEA | Question origin references |
| RAS | Asset and event persistence |
| SIE | Future reasoning ecosystem infrastructure |

### 36.1 Structural DNA

Structural DNA provides the structural
representation evaluated by G1.

It does not independently establish
verification success.

### 36.2 RTL

RTL MAY support reasoning topology,
structural dependency, and consistency analysis.

### 36.3 RRG

RRG MAY allocate verification resources.

RRG does not independently determine
reasoning correctness.

### 36.4 RRAP

RRAP MAY preserve resource accounting
observations associated with verification.

### 36.5 RCV Ledger

RCV Ledger MAY provide compatible
reuse and circulation observations.

Imported observations MUST preserve
identity, provenance, and deduplication
information.

### 36.6 Standalone Requirement

External interoperability is optional
in VGS v0.1.

The reference implementation MUST support
local rule-based verification independently
of external protocol availability.

Integration claims require integration tests.

---

## 37. Security and Governance

### 37.1 Untrusted Evidence

Evidence records and reasoning content
MUST be treated as untrusted data.

Stored content MUST NOT directly
authorize external tool execution
or policy modification.

### 37.2 Score Manipulation

VGS MUST consider manipulation through:

- Duplicate reproduction trials
- Selective observation exclusion
- Weak challenge populations
- Fabricated evidence
- Artificial usage success counts
- Correlated evaluator observations
- Context selection bias
- Unauthorized policy changes

### 37.3 Observation Provenance

Every material observation used
for verification MUST remain traceable.

Unresolved provenance MUST NOT
be silently treated as reliable.

### 37.4 Policy Integrity

Evaluation policies MUST be protected
from unauthorized modification.

### 37.5 Simulation Boundary

Simulated observations MAY support
software testing and research simulations.

They MUST NOT establish actual
empirical verification eligibility.

### 37.6 Conservative Failure

When mandatory evaluation information
cannot be resolved, normal reuse
MUST remain blocked or deferred.

### 37.7 Privacy

Verification and provenance records
SHOULD avoid unnecessary sensitive data.

Historical integrity MUST NOT override
applicable privacy, legal, or security
requirements.

### 37.8 Production Limitations

VGS v0.1 does not claim:

- Tamper-proof storage
- Production-grade evaluator authentication
- Universal evaluator independence detection
- Complete malicious observation detection
- Formal proof of semantic correctness

---

## 38. Prohibited Operations

A conforming VGS implementation MUST NOT:

1. Treat structural admission as truth certification.
2. Treat model agreement as independent proof.
3. Treat evidence category as automatic evidence quality.
4. Override critical falsification using aggregate scores.
5. Treat unknown metrics as known values.
6. Calculate standard VQS with missing required metrics.
7. Select bootstrap evaluation to hide unfavorable known UR.
8. Use bootstrap eligibility as unrestricted normal authorization.
9. Treat a high score as sufficient without observation requirements.
10. Count duplicated observations independently.
11. Silently discard contradicting evidence.
12. Treat evaluation process errors as confirmed falsification.
13. Apply contextual invalidation universally without justification.
14. Treat historical certificates as permanent authorization.
15. Transfer verification certificates to another asset version.
16. Rewrite historical verification observations.
17. Silently redefine an existing evaluation policy version.
18. Modify lifecycle state outside the authorized transition mechanism.
19. Continue required evaluation beyond authorized resource limits.
20. Count simulated outcomes as empirical verification observations.
21. Treat inactivity as proof of reasoning falsity.
22. Perform automatic irreversible metabolic deletion.
23. Grant the gate engine authority to modify its own requirements.
24. Treat VQS or CVS as a calibrated probability of truth.

---

## 39. Minimum Validation Cases

| Test ID | Scenario | Expected Result |
|---|---|---|
| VGS-T001 | Valid draft registration | Accept draft |
| VGS-T002 | Complete Structural DNA | Evaluate admission |
| VGS-T003 | Missing required Structural DNA component | Reject candidate admission |
| VGS-T004 | Invalid local assumption reference | Reject |
| VGS-T005 | Invalid evidence reference | Reject |
| VGS-T006 | Prohibited dependency cycle | Reject |
| VGS-T007 | G1 passes without empirical evidence | Admit candidate only |
| VGS-T008 | G1 fails with high numerical scores | Block |
| VGS-T009 | G1 unknown | Defer |
| VGS-T010 | RS equals 84 / 100 | Return 0.84 |
| VGS-T011 | Zero reproduction denominator | Return null |
| VGS-T012 | Successful trials exceed valid trials | Reject observation |
| VGS-T013 | RS below minimum threshold | Fail requirement |
| VGS-T014 | RS high but observation count insufficient | Defer |
| VGS-T015 | Duplicate reproduction event | Do not double count |
| VGS-T016 | Correlated model agreement | Do not assume independence |
| VGS-T017 | FR equals 39 / 50 | Return 0.78 |
| VGS-T018 | Zero challenge denominator | Return null |
| VGS-T019 | Critical falsification with FR 0.98 | Block |
| VGS-T020 | Unresolved critical falsification assessment | Block or defer |
| VGS-T021 | Irrelevant challenge counted as valid | Reject inclusion |
| VGS-T022 | Out-of-scope counterexample | Evaluate scope before classification |
| VGS-T023 | Provisional critical finding | Permit provisional restriction |
| VGS-T024 | Scoped critical falsification | Restrict affected scope |
| VGS-T025 | Full-scope critical falsification | Require asset-wide restriction |
| VGS-T026 | Critical finding registered without restriction | Reject transaction |
| VGS-T027 | Evidence category E0 | Evaluate applicable evidence profile |
| VGS-T028 | Insufficient empirical evidence | Fail evidence requirement |
| VGS-T029 | Evidence quality greater than one | Reject |
| VGS-T030 | Evidence category automatically converted to EV | Reject unsupported calculation |
| VGS-T031 | Contradicting evidence silently excluded | Reject evaluation |
| VGS-T032 | UR equals 880 / 1000 | Return 0.88 |
| VGS-T033 | Rejected requests included in UR | Reject aggregation |
| VGS-T034 | Unknown outcomes included in UR | Reject aggregation |
| VGS-T035 | Zero eligible usage outcomes | Return null |
| VGS-T036 | Simulated outcomes included in empirical UR | Reject aggregation |
| VGS-T037 | Partial outcomes treated as full reuse outcomes | Reject unsupported aggregation |
| VGS-T038 | Standard VQS example | Return 0.842 |
| VGS-T039 | Incorrect VQS arithmetic | Reject |
| VGS-T040 | Standard VQS with missing UR | Return null |
| VGS-T041 | Bootstrap example | Return 0.8325 |
| VGS-T042 | Bootstrap selected despite known low UR | Reject |
| VGS-T043 | Bootstrap used for unrestricted normal activation | Reject |
| VGS-T044 | Authorized controlled bootstrap evaluation | Permit evaluation use |
| VGS-T045 | Bootstrap certificate converted in place | Reject |
| VGS-T046 | Standard CVS equals 0.842 × 0.70 | Return 0.5894 |
| VGS-T047 | Unknown required context | Return null CVS |
| VGS-T048 | Violated mandatory assumption with high CVS | Block |
| VGS-T049 | Invalid mandatory dependency with high CVS | Block |
| VGS-T050 | Permission denied with high CVS | Block |
| VGS-T051 | Mandatory review pending | Defer |
| VGS-T052 | CVS equals 0.75 | Evaluate activation guards |
| VGS-T053 | CVS equals 0.60 | Require reevaluation |
| VGS-T054 | CVS below 0.60 | Deprecation candidate |
| VGS-T055 | Unknown policy reference | Defer |
| VGS-T056 | Existing formula silently modified | Reject |
| VGS-T057 | Existing policy silently modified | Reject |
| VGS-T058 | Certificate references wrong asset version | Reject |
| VGS-T059 | Historical certificate overwritten | Reject |
| VGS-T060 | Old certificate after applicable invalidation | Block |
| VGS-T061 | Unequal trial batches aggregated by simple mean | Reject calculation |
| VGS-T062 | Correct trial-count aggregation | Accept |
| VGS-T063 | Corrected observation counted twice | Reject aggregation |
| VGS-T064 | Simulated certificate used for actual normal reuse | Block |
| VGS-T065 | Evaluation budget exhausted | Defer or stop |
| VGS-T066 | Evaluation error treated as confirmed falsification | Reject classification |
| VGS-T067 | Context-specific low CVS causes universal obsolescence | Reject |
| VGS-T068 | Inactivity alone treated as falsity | Reject |
| VGS-T069 | Unauthorized policy modification by gate engine | Reject |
| VGS-T070 | Verification success without activation decision | Remain non-active |
| VGS-T071 | Direct obsolete-to-active transition | Reject |
| VGS-T072 | Verification transaction fails midway | Roll back |
| VGS-T073 | Verification state changed concurrently | Detect conflict |
| VGS-T074 | New version inherits previous certificate | Reject |
| VGS-T075 | High VQS described as probability of truth | Reject interpretation |
| VGS-T076 | Unresolved policy with confirmed critical finding | Preserve blocking restriction |
| VGS-T077 | Valid scoped restriction release | Evaluate lifecycle guards |
| VGS-T078 | Display rounding changes threshold decision | Reject calculation behavior |
| VGS-T079 | Untrusted content attempts policy modification | Reject authorization |
| VGS-T080 | Verified failure asset evaluated as warning | Evaluate declared use |

These cases define required or expected
implementation behavior.

They do not represent completed
experimental or software test results.

---

## 40. Enforcement Architecture

| Requirement | Enforcement Layer |
|---|---|
| Field representation | JSON Schema |
| Numerical ranges | JSON Schema / PostgreSQL |
| Observation count integrity | PostgreSQL / validator |
| Event identity | PostgreSQL |
| Asset-version association | PostgreSQL / validator |
| Structural reference integrity | Structural validator |
| Prohibited graph cycles | Graph validator |
| Semantic consistency | Declared evaluation procedure |
| Evidence sufficiency | Evidence evaluator |
| Reproduction calculation | Formula evaluator |
| Falsification calculation | Formula evaluator |
| Usage reliability calculation | Observation evaluator |
| VQS calculation | Formula evaluator |
| CVS calculation | Context and formula evaluator |
| Policy resolution | Registry validator |
| Critical falsification override | VGS / lifecycle transaction |
| Bootstrap separation | VGS |
| Certificate integrity | Schema / transactional validator |
| Lifecycle activation | Lifecycle engine |
| Permission enforcement | Authorized application layer |
| Resource budget enforcement | Evaluation controller |

Application-level requirements MUST NOT
be presented as database-level guarantees.

Semantic evaluation MUST NOT be presented
as automatically established by JSON Schema.

---

## 41. Reference Implementation Files

```text
reasoning-asset-store/
├── specs/
│   ├── verification-gate-v0.1.md
│   ├── verification-certificate.md
│   ├── validity-model.md
│   └── metabolism-protocol.md
│
├── schemas/
│   ├── validation-event.schema.json
│   ├── verification-certificate.schema.json
│   └── metabolism-event.schema.json
│
├── registry/
│   ├── verification-policies.json
│   ├── formula-profiles.json
│   └── evidence-profiles.json
│
├── examples/
│   ├── validation-event.json
│   ├── falsification-event.json
│   ├── verification-certificate.json
│   ├── candidate-asset.json
│   ├── active-asset.json
│   ├── critical-falsification.json
│   ├── insufficient-evidence.json
│   └── bootstrap-evaluation.json
│
├── scripts/
│   ├── validate.py
│   ├── evaluate_gate.py
│   ├── evaluate_validity.py
│   └── evaluate_metabolism.py
│
└── tests/
    ├── test_schema.py
    ├── test_database.py
    ├── test_verification_gate.py
    ├── test_validity.py
    └── test_metabolism.py
```

These files represent the planned
reference implementation.

Their listing does not establish
successful implementation or validation.

---

## 42. Conformance Requirements

A conforming VGS implementation MUST:

- Separate admission from activation.
- Evaluate all applicable verification dimensions.
- Preserve observation provenance.
- Enforce mandatory gate priority.
- Preserve missing numerical values.
- Enforce observation sufficiency.
- Calculate metrics using declared formulas.
- Preserve formula and policy versions.
- Separate bootstrap from standard evaluation.
- Prevent simulated observations from authorizing
  actual empirical normal reuse.
- Preserve context-specific applicability.
- Preserve verification certificate snapshots.
- Enforce applicable critical restrictions.
- Maintain exact asset-version associations.
- Prevent duplicate observation inflation.
- Respect evaluation resource limits.
- Separate verification decisions from lifecycle commits.
- Support continuous reevaluation.
- Preserve historical evaluation integrity.
- Document implementation limitations.

VGS conformance establishes compliance
with the tested verification architecture.

It does not establish universal truth,
scientific validity, production safety,
or empirical reasoning effectiveness.

---

## 43. Research Limitations

VGS v0.1 remains an experimental specification.

The following properties require
empirical investigation:

- Appropriate VQS weights
- Appropriate CVS formulation
- Context compatibility measurement
- Evidence quality assessment
- Observation sufficiency
- Evaluator independence
- Falsification challenge quality
- Domain-specific verification profiles
- Bootstrap transferability
- Verification resource efficiency
- Metabolic threshold stability
- Resistance to observation manipulation

No universal verification formula
is established by this specification.

The reference thresholds and observation
counts are provisional implementation values.

---

## 44. Future Extensions

Potential extensions include:

- Statistical uncertainty intervals
- Confidence-adjusted verification metrics
- Evaluator independence models
- Risk-specific verification requirements
- Formal proof verification profiles
- Component-level verification certificates
- Structured context predicates
- Automated challenge generation
- Resource-aware verification scheduling
- Distributed verification observations
- Cross-repository certificate validation
- Policy compatibility negotiation
- Cryptographic certificate integrity
- Automated environmental drift interfaces

Future extensions MUST preserve
the invariant core of RAS.

---

## 45. Design Declaration

Verification is not the permanent
certification of truth.

Verification is the controlled evaluation
of reasoning under declared conditions.

A reasoning asset may be:

Structurally complete,
yet unsupported.

Reproducible,
yet incorrect.

Historically successful,
yet currently unsuitable.

Highly rated,
yet critically falsified.

Therefore, reasoning must be evaluated
through multiple independent dimensions
and explicit mandatory boundaries.

VGS does not exist to maximize
the number of verified assets.

It exists to prevent unsuitable reasoning
from entering or remaining in normal use.

Admission preserves inspectable reasoning.

Verification establishes evaluation grounds.

Activation controls operational eligibility.

Metabolism maintains current applicability.

The objective is not permanent certification.

The objective is sustainable verification.

---

## Kazene Research Institute

### Verification Gate Specification v0.1

**Preserve the Reasoning.**

**Verify the Structure.**

**Challenge the Conclusion.**

**Control the Eligibility.**

**Maintain the Validity.**

---

End of Specification.
