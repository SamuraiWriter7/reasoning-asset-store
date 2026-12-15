
# Reasoning Validity Model

## RAS / VGS v0.1 — Quantitative Reasoning Evaluation

### Verification Quality, Contextual Validity, and Ecosystem Metrics

---

## 0. Specification Metadata

| Field | Value |
|---|---|
| Specification | Reasoning Validity Model |
| Abbreviation | RVM |
| Version | 0.1.0 |
| Status | Experimental Draft |
| Date | 2026-12-15 |
| Parent Architecture | Reasoning Asset Store (RAS) |
| Parent Protocol | Verification Gate Specification (VGS) |
| Evaluation Model | Context-Dependent Validity |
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

---

## 1. Purpose

The Reasoning Validity Model defines the quantitative
evaluation architecture of Reasoning Asset Store.

A reasoning asset may be:

- Structurally complete but unsupported.
- Reproducible but incorrect.
- Historically reliable but currently unsuitable.
- Operationally useful but expensive to maintain.
- Inactive but scientifically valuable.

A single permanent score cannot adequately
represent all these conditions.

This specification separates:

1. Structural integrity.
2. Verification quality.
3. Context compatibility.
4. Current validity.
5. Operational eligibility.
6. Resource utility.
7. Repository-level evaluation.

The objective is not to assign permanent
intelligence scores.

The objective is to support traceable,
context-dependent reasoning evaluation.

---

## 2. Fundamental Principles

### RVM-01: Conditional Validity

Reasoning validity MUST be evaluated within
a declared applicability context.

### RVM-02: Temporal Specificity

Evaluation results MUST identify their
evaluation time and observation cutoff.

### RVM-03: Structural Priority

Numerical scores MUST NOT override
mandatory structural requirements.

### RVM-04: Critical Falsification Priority

Confirmed applicable critical falsification
MUST block affected normal reuse.

### RVM-05: Unknown Preservation

Unknown values MUST NOT be silently
converted into zero or one.

### RVM-06: Observation Traceability

Calculated scores MUST preserve
their contributing observations.

### RVM-07: Population Compatibility

Incompatible observation populations
MUST NOT be silently aggregated.

### RVM-08: Formula Versioning

Every derived score MUST reference
a versioned calculation profile.

### RVM-09: Eligibility Separation

Numerical validity MUST remain distinct
from operational authorization.

### RVM-10: Resource Separation

Resource efficiency MUST NOT independently
establish scientific validity.

### RVM-11: Historical Integrity

New calculations MUST NOT overwrite
historical certificate scores.

### RVM-12: Simulation Separation

Simulated observations MUST remain
distinguishable from empirical observations.

### RVM-13: Evaluation Coverage

Repository-level validity metrics MUST
disclose their evaluated populations.

### RVM-14: Interpretability

Scores MUST NOT be represented as calibrated
probabilities unless calibration has been established.

---

## 3. Scope

### 3.1 Included

The validity model defines:

- Reproducibility Score (RS)
- Falsification Resistance (FR)
- Evidence Quality (EV)
- Usage Reliability (UR)
- Verification Quality Score (VQS)
- Context Compatibility (C)
- Current Validity Score (CVS)
- Bootstrap evaluation
- Observation sufficiency
- Missing-value handling
- Mandatory gate interaction
- Numerical thresholds
- Temporal evaluation
- Context-dependent evaluation
- Resource utility separation
- Effective Reasoning Density (ERD)
- Evaluation Coverage (EC)
- Metric recalculation
- Formula profile requirements

### 3.2 Excluded

RAS v0.1 does not require:

- Universal truth measurement
- Universal intelligence measurement
- Autonomous semantic evaluation
- Universal evidence ranking
- Calibrated probability of correctness
- Automatic statistical independence detection
- Universal time-decay functions
- Autonomous environmental monitoring
- Distributed evaluation consensus
- Automatic scientific certification

---

## 4. Conceptual Evaluation Architecture

```text
Reasoning Asset
       |
       v
Structural Integrity
       |
       +-----------------------------+
       |             |       |       |
       RS            FR      EV      UR
       |             |       |       |
       +-------------+-------+-------+
                     |
                     v
                    VQS
                     |
                     x
                     C(t,c)
                     |
                     v
                    CVS
                     |
                     v
             Mandatory Gates
                     |
                     v
             Operational Eligibility
                     |
                     v
            Repository Evaluation
                 ERD / EC
```

The mathematical metrics provide evaluation inputs.

The Verification Gate determines eligibility.

The Lifecycle Protocol controls committed
operational state changes.

The Metabolism Protocol determines maintenance
and reevaluation recommendations.

---

## 5. Notation

| Symbol | Definition |
|---|---|
| a | Exact reasoning asset record |
| t | Evaluation time |
| c | Target context |
| p | Evaluation policy |
| RS | Reproducibility Score |
| FR | Falsification Resistance |
| EV | Evidence Quality |
| UR | Usage Reliability |
| VQS | Verification Quality Score |
| C | Context Compatibility |
| CVS | Current Validity Score |
| H | Mandatory gate condition |
| E | Operational eligibility |
| ERD | Effective Reasoning Density |
| EC | Evaluation Coverage |
| NRB | Net Resource Benefit |

A metric MUST be interpreted together with
its asset identity, context, policy,
observation population, and evaluation time.

For readability, these arguments MAY be omitted
from individual equations.

Their omission does not imply context independence.

---

## 6. Evaluation Domain

All non-null component and aggregate
validity scores MUST satisfy:

```math
0 \leq RS,FR,EV,UR,VQS,C,CVS \leq 1
```

Unknown scores are represented as:

```text
null
```

In PostgreSQL, unknown scores use SQL NULL.

In Python, unknown scores use None.

The following values have different meanings:

```text
0.0 = known minimum numerical result

1.0 = known maximum numerical result

null = unavailable or unresolved result
```

Non-finite values MUST be rejected.

Boolean values MUST NOT be accepted
as numerical scores.

---

## 7. Structural Integrity

Structural integrity is represented
as a categorical evaluation.

```text
pass
fail
unknown
```

It is not a weighted numerical dimension.

Structural integrity MUST evaluate:

- Required reasoning representation.
- Identity and version integrity.
- Required Structural DNA components.
- Local reference integrity.
- Reasoning step integrity.
- Relationship integrity.
- Prohibited graph cycles.
- Required structural dependencies.

Semantic consistency MAY require additional
evaluation procedures.

Passing structural integrity does not establish
the correctness of the reasoning conclusion.

A failed or unresolved structural gate
MUST block normal reuse.

---

## 8. Reproducibility Score

### 8.1 Definition

Reproducibility Score measures the observed
proportion of eligible reproduction trials
satisfying declared reproduction criteria.

```math
RS =
\frac{N_{reproduced}}
{N_{reproduction}}
```

Where:

- N_reproduced is the number of successful
  eligible reproduction trials.

- N_reproduction is the total number of
  eligible resolved reproduction trials.

### 8.2 Count Constraints

```math
0 \leq N_{reproduced}
\leq N_{reproduction}
```

Counts MUST be nonnegative integers.

### 8.3 Empty Population

If:

```math
N_{reproduction}=0
```

Then:

```text
RS = null
```

A missing observation population MUST NOT
be interpreted as a known empty population.

### 8.4 Example

```text
Successful reproductions: 84
Valid resolved trials: 100

RS = 84 / 100
RS = 0.84
```

### 8.5 Reproduction Criteria

Reproduction MAY evaluate:

- Equivalent conclusions.
- Equivalent mathematical results.
- Equivalent procedural outcomes.
- Results within declared tolerances.
- Consistent conditional reasoning.

The evaluation profile MUST define
the applicable equivalence criteria.

### 8.6 Interpretation Boundary

High reproducibility does not independently
establish truth.

An incorrect reasoning structure may
produce consistently incorrect results.

Correlated evaluators MUST NOT automatically
be treated as independent observations.

---

## 9. Falsification Resistance

### 9.1 Definition

Falsification Resistance measures the observed
proportion of eligible challenges survived
within a declared applicability scope.

```math
FR =
\frac{N_{survived}}
{N_{challenges}}
```

Where:

- N_survived is the number of valid resolved
  challenges not falsifying the evaluated claim.

- N_challenges is the total number of
  eligible resolved falsification challenges.

### 9.2 Count Constraints

```math
0 \leq N_{survived}
\leq N_{challenges}
```

### 9.3 Empty Population

If no eligible resolved challenges exist:

```text
FR = null
```

### 9.4 Example

```text
Valid challenges: 50
Survived challenges: 39

FR = 39 / 50
FR = 0.78
```

### 9.5 Challenge Quality

Challenge populations MUST preserve:

- Challenge selection criteria.
- Relevance to the evaluated claim.
- Applicability scope.
- Evaluation method.
- Expected falsification criteria.
- Excluded and inconclusive outcomes.

Weak or duplicated challenges MUST NOT
be used to artificially increase FR.

### 9.6 Interpretation Boundary

FR is not the probability that
a reasoning asset cannot be falsified.

It describes observed performance
against a declared challenge population.

---

## 10. Critical Falsification

Critical falsification is distinct
from the FR numerical metric.

Supported states are:

```text
true
false
null
```

Where:

- true indicates confirmed applicable
  critical falsification.

- false indicates that no critical
  falsification was identified within
  the evaluated scope.

- null indicates unresolved assessment.

For normal reuse, an applicable
critical falsification assessment
MUST be resolved as false.

### 10.1 Override Principle

```math
CF(a,t,c)=true
\Rightarrow E(a,t,c)=0
```

A confirmed applicable critical falsification
MUST block reuse regardless of aggregate scores.

The operational restriction MUST preserve
the affected applicability scope.

### 10.2 Example

```text
RS  = 0.99
FR  = 0.97
EV  = 0.95
UR  = 0.96
VQS = 0.970
C   = 1.00
CVS = 0.970

Critical falsification = true

Normal reuse = rejected
```

A high CVS MUST NOT override
a confirmed material counterexample.

### 10.3 Score Preservation

Critical falsification MUST NOT automatically
rewrite VQS or CVS to zero.

The numerical result and the operational
blocking condition MUST remain separate.

---

## 11. Evidence Quality

### 11.1 Definition

Evidence Quality represents a normalized
assessment of the evidence supporting
or challenging a reasoning asset.

```math
0 \leq EV \leq 1
```

EV MUST be evaluated through a declared
and versioned evidence profile.

### 11.2 Evidence Categories

| Level | Evidence Characteristic |
|---|---|
| E0 | Thought experiment |
| E1 | Single observation |
| E2 | Multiple observations |
| E3 | Statistical evaluation |
| E4 | Peer-reviewed research |
| E5 | Long-term independent reproduction |

Evidence categories describe evidence types
or characteristics.

They are not universal quality scores.

### 11.3 Prohibited Automatic Conversion

The following conversion is prohibited
unless explicitly justified by a separate
research profile:

```math
EV=\frac{EvidenceLevel}{5}
```

Evidence category alone does not establish
relevance, methodological quality,
independence, or correctness.

### 11.4 Proposed Evidence Assessment Profile

The reference implementation MAY support
a simple weighted rubric.

Let:

| Factor | Symbol |
|---|---|
| Relevance | ER |
| Traceability | ET |
| Methodological quality | EM |
| Independence | EI |
| Applicability | EA |

The proposed experimental formula is:

```math
EV =
0.25ER+
0.20ET+
0.25EM+
0.15EI+
0.15EA
```

Each component MUST be within 0 and 1.

This optional rubric is identified as:

```text
ev-rubric-v0.1
```

The rubric MUST NOT be used operationally
until its corresponding evidence profile
has been defined and authorized.

### 11.5 Example

```text
Relevance              = 0.90
Traceability           = 1.00
Methodological quality = 0.80
Independence           = 0.60
Applicability          = 0.90

EV =
    0.225
  + 0.200
  + 0.200
  + 0.090
  + 0.135

EV = 0.850
```

This is an illustrative rubric calculation.

It is not an empirically calibrated
measurement of evidence reliability.

### 11.6 Missing Evidence Factors

If a required evidence factor
cannot be evaluated, the result
MUST remain unresolved.

The implementation MUST NOT silently
redistribute its weight.

### 11.7 Evidence Sufficiency Separation

Evidence quality and evidence sufficiency
are distinct requirements.

High EV MUST NOT compensate for failure
of a mandatory evidence requirement.

---

## 12. Usage Reliability

### 12.1 Definition

Usage Reliability represents the proportion
of eligible executed reuse observations
satisfying their declared outcome criteria.

```math
UR =
\frac{N_{success}}
{N_{success}+N_{failure}}
```

### 12.2 Example

```text
Successful usage = 880
Failed usage     = 120
Unknown usage    = 40
Rejected usage   = 60

UR = 880 / 1000
UR = 0.88
```

Unknown outcomes and rejected requests
are excluded from the denominator.

They MUST remain separately identifiable.

### 12.3 Empty Population

If:

```math
N_{success}+N_{failure}=0
```

Then:

```text
UR = null
```

### 12.4 Population Requirements

Usage observations MUST preserve:

- Exact asset version.
- Target context.
- Reuse mode.
- Reuse type.
- Outcome criteria.
- Outcome basis.
- Observation period.

### 12.5 Full and Partial Reuse

Partial reuse observations MUST NOT
automatically establish reliability
of the complete reasoning asset.

A policy MUST explicitly declare
whether partial reuse contributes
to an asset-level UR calculation.

### 12.6 Controlled Evaluation

Compatible controlled evaluation outcomes
MAY contribute to UR when explicitly
permitted by the applicable policy.

### 12.7 Empirical Boundary

Simulated outcomes MUST NOT contribute
to an empirical UR calculation.

Unknown outcome provenance MUST NOT
be silently interpreted as empirical.

---

## 13. Observation Sufficiency

A numerical score and the sufficiency
of its supporting observations are
different evaluation properties.

The initial experimental policy uses:

| Observation Population | Minimum |
|---|---:|
| Eligible reproduction trials | 10 |
| Eligible falsification challenges | 10 |
| Eligible known usage outcomes | 10 |

These values are provisional.

They are not established statistical
sample-size recommendations.

### 13.1 Observation Sufficiency Function

For the standard profile:

```math
OS =
(N_R \geq m_R)
\land
(N_F \geq m_F)
\land
(N_U \geq m_U)
```

Where:

- N_R is the reproduction population.
- N_F is the falsification population.
- N_U is the known eligible usage population.
- m_R, m_F, and m_U are policy minimums.

### 13.2 Example

```text
Asset A:

RS = 1.00
Successful trials = 1
Valid trials = 1

Asset B:

RS = 0.95
Successful trials = 95
Valid trials = 100
```

Asset A has a higher observed ratio.

However, Asset A fails the proposed
minimum reproduction observation count.

The two scores MUST NOT be interpreted
as equally well-supported estimates.

### 13.3 Unknown Counts

Unknown required observation counts
MUST block standard activation.

### 13.4 Independence

Meeting raw observation minimums does
not establish statistical independence.

The applicable profile MUST preserve
relevant observation dependence information.

---

## 14. Observation Aggregation

### 14.1 Compatible Trial Aggregation

For compatible reproduction batches:

```math
RS =
\frac{\sum_{i=1}^{k}S_i}
{\sum_{i=1}^{k}N_i}
```

The same count-based aggregation principle
applies to FR and compatible UR populations.

### 14.2 Example

```text
Batch A = 9 / 10
Batch B = 50 / 100

Combined result:

(9 + 50) / (10 + 100)

59 / 110

0.536363636364
```

An unweighted average of batch ratios
would incorrectly represent the combined
trial-level proportion.

### 14.3 Compatibility

Aggregation requires compatible:

- Asset versions.
- Evaluation criteria.
- Contexts.
- Observation windows.
- Outcome bases.
- Evaluation profiles.
- Trial definitions.

### 14.4 Corrections

Superseded or corrected observations
MUST NOT be counted independently
from their valid replacements.

### 14.5 Duplicate Logical Observations

Distinct event identifiers do not
automatically establish distinct observations.

Known logical duplicates MUST be removed
from eligible calculation populations.

---

## 15. Verification Quality Score

### 15.1 Definition

Verification Quality Score combines
the four reference numerical dimensions.

```math
VQS =
w_R RS +
w_F FR +
w_E EV +
w_U UR
```

The weight constraints are:

```math
w_R,w_F,w_E,w_U \geq 0
```

```math
w_R+w_F+w_E+w_U=1
```

### 15.2 Reference Formula

The standard v0.1 formula is:

```math
VQS =
0.3RS+
0.3FR+
0.2EV+
0.2UR
```

Formula profile:

```text
vqs-weighted-v0.1
```

Formula version:

```text
0.1.0
```

### 15.3 Example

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
```

### 15.4 Missing Metrics

If any required metric is null:

```text
VQS = null
```

The standard formula MUST NOT
silently redistribute weights.

### 15.5 Interpretation

VQS is an experimental composite score.

It MUST NOT be interpreted as:

- Probability of truth.
- Probability of future task success.
- Statistical confidence level.
- Universal intelligence score.
- Scientific certification.

### 15.6 Weight Calibration

The reference weights are provisional.

Their suitability MUST be evaluated
through controlled research.

Changing weights requires a new
formula profile or formula version.

---

## 16. Alternative Formula Profiles

The standard reference profile
uses a weighted arithmetic model.

Future research MAY compare alternative
aggregation structures.

### 16.1 Multiplicative Research Model

An optional research expression is:

```math
T = RS \times FR \times EV \times UR
```

The multiplicative model is more sensitive
to low individual component scores.

Example:

```text
RS = 0.84
FR = 0.78
EV = 0.90
UR = 0.88

T = 0.5189184
```

### 16.2 Formula Separation

T is not standard VQS.

T and VQS MUST NOT share thresholds
without independent calibration.

### 16.3 Research Boundary

Alternative formulas MUST NOT become
operational decision rules merely
because they are mathematically defined.

Operational use requires:

- Registered formula identity.
- Defined missing-value behavior.
- Declared evaluation policy.
- Appropriate thresholds.
- Authorized deployment.
- Supporting evaluation.

The multiplicative expression is not
a mandatory v0.1 implementation feature.

---

## 17. Bootstrap Validity Model

### 17.1 Cold-Start Problem

New reasoning assets may lack
initial usage observations.

Requiring UR before all forms
of evaluation reuse creates
a circular authorization problem.

### 17.2 Bootstrap Formula

```math
VQS_{bootstrap}
=
\frac{0.3RS+0.3FR+0.2EV}{0.8}
```

Formula profile:

```text
vqs-bootstrap-v0.1
```

### 17.3 Applicability

Bootstrap evaluation requires:

- Finalized reasoning content.
- Required structural integrity.
- Required reproduction observations.
- Required falsification observations.
- Required evidence.
- Authorized evaluation permission.
- A known absence of eligible resolved
  usage observations.

Bootstrap MUST NOT be selected merely
because existing UR is unfavorable.

An inaccessible usage history is not
equivalent to a known absence of usage.

### 17.4 Example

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

### 17.5 Bootstrap Current Validity

```math
CVS_{bootstrap}(t,c)
=
VQS_{bootstrap}(t)\times C(t,c)
```

### 17.6 Reference Threshold

The initial proposed bootstrap policy uses:

```text
bootstrap_minimum_cvs = 0.75
```

The threshold is provisional.

### 17.7 Operational Boundary

Bootstrap validity MAY support controlled
evaluation reuse.

It MUST NOT authorize unrestricted
normal reuse.

Bootstrap and standard aggregate scores
MUST remain in separate certificate fields.

---

## 18. Context Compatibility

### 18.1 Definition

Context Compatibility represents
the evaluated suitability of a reasoning
asset for a declared target context.

```math
C(a,t,c,p)\in[0,1]
```

Context compatibility is not
textual similarity alone.

### 18.2 Evaluation Factors

Relevant factors MAY include:

- Assumption compatibility.
- Input compatibility.
- Domain compatibility.
- Environmental compatibility.
- Dependency compatibility.
- Applicability boundaries.
- Operational constraints.

### 18.3 Proposed Context Rubric

An optional reference research profile
defines four soft compatibility factors.

| Factor | Symbol |
|---|---|
| Input compatibility | CI |
| Domain compatibility | CD |
| Environmental compatibility | CE |
| Operational compatibility | CO |

```math
C =
0.25CI+
0.25CD+
0.25CE+
0.25CO
```

Proposed profile identifier:

```text
context-rubric-v0.1
```

The rubric is optional and experimental.

It MUST be explicitly defined within
an authorized evaluation policy
before operational use.

### 18.4 Example

```text
Input compatibility         = 0.90
Domain compatibility        = 1.00
Environmental compatibility = 0.60
Operational compatibility   = 0.70

C = 0.80
```

### 18.5 Hard Condition Separation

A mandatory assumption violation
MUST NOT be compensated for through
a high context compatibility score.

The soft compatibility calculation
and mandatory condition assessment
MUST remain separate.

### 18.6 Unknown Context

If required context information
cannot be resolved:

```text
C = null
```

Context compatibility MUST NOT
default to 1.0.

### 18.7 Evaluation Provenance

Every context score MUST identify:

- Evaluated context.
- Evaluation method.
- Supporting observations.
- Applicable policy.
- Known limitations.
- Evaluation time.

---

## 19. Current Validity Score

### 19.1 Definition

Current Validity Score combines
verification quality with compatibility
for a specified context.

```math
CVS(a,t,c,p)
=
VQS(a,t,c,p)\times C(a,t,c,p)
```

For readability:

```math
CVS(t,c)=VQS(t)\times C(t,c)
```

The abbreviated notation does not imply
that VQS is universally transferable
across contexts.

### 19.2 Range

```math
0 \leq CVS \leq 1
```

### 19.3 Upper Bound

Because both factors are bounded
between zero and one:

```math
CVS \leq VQS
```

and:

```math
CVS \leq C
```

Context compatibility cannot increase
CVS above the associated VQS.

### 19.4 Example

```text
VQS = 0.842

C = 0.70

CVS = 0.842 × 0.70

CVS = 0.5894
```

The reasoning asset retains its
recorded verification quality.

Its suitability for the current
context is lower.

### 19.5 Missing Values

If VQS or C is null:

```text
CVS = null
```

### 19.6 Interpretation

CVS is an experimental contextual
evaluation index.

It MUST NOT be interpreted as
a calibrated probability of validity.

---

## 20. Minimum Context Compatibility

Given a known positive VQS and
an activation threshold theta:

```math
CVS=VQS\times C
```

Normal numerical activation requires:

```math
VQS\times C\geq\theta
```

Therefore:

```math
C_{minimum}=\frac{\theta}{VQS}
```

### 20.1 Example

```text
VQS = 0.842

Activation threshold = 0.75

Minimum C =
0.75 / 0.842

Approximately 0.89073634
```

A context compatibility value of
approximately 0.891 or higher is
numerically required in this example.

All mandatory gates remain applicable.

### 20.2 Impossible Numerical Activation

If:

```math
VQS<\theta
```

Then no allowed context compatibility
value can satisfy the activation threshold.

Because:

```math
C\leq1
```

### 20.3 Zero Verification Quality

If VQS equals zero and the
activation threshold is positive,
numerical activation is impossible.

The implementation MUST NOT
divide by zero.

### 20.4 Unknown Verification Quality

If VQS is unknown, minimum required
context compatibility MUST remain unknown.

---

## 21. Mandatory Gate Model

Operational eligibility is not
determined by numerical scores alone.

Let the reference mandatory conditions be:

| Symbol | Condition |
|---|---|
| HS | Structural integrity |
| HA | Mandatory assumptions |
| HD | Required dependencies |
| HP | Reuse permission |
| HE | Required evidence |
| HO | Required observations |
| HF | No applicable critical falsification |
| HR | No unresolved mandatory review |
| HB | No applicable blocking restriction |

The conceptual mandatory gate is:

```math
H =
H_S\land H_A\land H_D\land H_P
\land H_E\land H_O\land H_F
\land H_R\land H_B
```

Each condition MUST be evaluated
using its declared result domain.

Unknown conditions MUST NOT
be silently converted to pass.

### 21.1 Three-Valued Gate Semantics

The reference conjunction uses:

```text
pass
fail
unknown
```

Rules:

1. Any known fail produces fail.
2. Otherwise, any unknown produces unknown.
3. Only all pass produces pass.

Evaluation errors remain identifiable
and MUST NOT authorize normal reuse.

### 21.2 Gate Priority

A failed mandatory gate takes
precedence over numerical eligibility.

A known blocking condition MUST remain
visible when other conditions are unknown.

---

## 22. Operational Eligibility Function

Let:

- V indicate required verification status.
- M indicate required metabolic status.
- H indicate mandatory gate satisfaction.
- Q indicate numerical criteria.
- F indicate current decision freshness.
- B indicate sufficient operational resources.

The conceptual eligibility condition is:

```math
E =
V\land M\land H\land Q\land F\land B
```

For the default normal reuse policy:

```math
Q =
(RS\geq0.70)
\land
(CVS\geq0.75)
```

Required evidence and observation
conditions remain mandatory.

### 22.1 Decision Classification

The reference decision results are:

```text
eligible
rejected
deferred
```

Eligible requires resolution of all
applicable mandatory conditions.

A known blocking failure produces rejection
or the applicable policy restriction.

Unresolved mandatory information
produces deferral unless an independently
established failure already blocks the request.

### 22.2 Activation Boundary

Eligibility evaluation does not
independently commit active status.

Operational transitions MUST follow:

`lifecycle-protocol.md`

### 22.3 Score and Eligibility Separation

The following state is valid:

```text
CVS = 0.95

Operational eligibility = rejected
```

For example, reuse permission
may have been withdrawn.

CVS MUST NOT be rewritten to zero
merely to represent denied permission.

---

## 23. Reference Threshold Regions

The initial experimental policy defines:

| CVS Region | Numerical Recommendation |
|---|---|
| CVS >= 0.75 | Activation candidate |
| 0.60 <= CVS < 0.75 | Reevaluation required |
| CVS < 0.60 | Deprecation candidate |
| CVS = null | Authorization unavailable |

### 23.1 Activation Region

A qualifying CVS permits continued
evaluation of activation requirements.

It does not independently authorize reuse.

### 23.2 Intermediate Region

The intermediate region does not
authorize normal reuse under
the default policy.

### 23.3 Deprecation Region

The low-score region MAY justify
an operational restriction recommendation.

Its scope MUST remain traceable.

### 23.4 Threshold Boundaries

The following comparisons apply:

```text
CVS = 0.75
    Activation candidate

CVS = 0.60
    Reevaluation required

CVS < 0.60
    Deprecation candidate
```

### 23.5 Policy Calibration

The thresholds are experimental.

They MUST NOT be represented as
universally established standards
of reasoning correctness.

---

## 24. Temporal Validity

Reasoning evaluation MAY change over time.

```math
VQS=VQS(a,t,c,p)
```

```math
CVS=CVS(a,t,c,p)
```

New observations MAY increase
or decrease the derived evaluation.

### 24.1 Historical Scores

A score contained in an issued
certificate MUST remain immutable.

### 24.2 Current Scores

Current scores MAY be recalculated
from eligible current observations.

New calculations MUST NOT overwrite
historical certificate scores.

### 24.3 Observation Windows

The applicable policy MUST define
the observation window used
for current score calculations.

Historical records outside that window
MAY remain useful for research.

### 24.4 Evaluation Cutoff

A historical certificate MUST NOT
include observations unavailable
at its recorded evaluation cutoff.

---

## 25. Environmental Drift

Environmental drift represents changes
that may affect reasoning applicability.

Let two evaluations refer to comparable
contexts at different times.

A descriptive change in compatibility is:

```math
\Delta C=C(t_2,c)-C(t_1,c)
```

### 25.1 Example

```text
Initial compatibility = 1.00
Current compatibility = 0.70

Delta C = -0.30
```

### 25.2 Validity Change

A corresponding descriptive change
in current validity is:

```math
\Delta CVS=CVS(t_2,c)-CVS(t_1,c)
```

### 25.3 Fixed Verification Quality Example

```text
VQS = 0.842

Initial C = 1.00
Initial CVS = 0.842

Current C = 0.70
Current CVS = 0.5894

Delta CVS = -0.2526
```

### 25.4 Interpretation Boundary

A compatibility score difference does
not independently establish the cause
of environmental drift.

Changes in evaluation methods or policies
may also affect observed scores.

### 25.5 Comparability

Drift comparisons MUST preserve:

- Asset version.
- Context definition.
- Formula version.
- Evaluation method.
- Policy compatibility.
- Observation time.

---

## 26. Validity Change Decomposition

When comparable numerical evaluations
are available at two times:

```math
CVS_1=VQS_1C_1
```

```math
CVS_2=VQS_2C_2
```

The exact change can be expressed as:

```math
\Delta CVS
=
C_1\Delta VQS
+
VQS_1\Delta C
+
\Delta VQS\Delta C
```

Where:

```math
\Delta VQS=VQS_2-VQS_1
```

```math
\Delta C=C_2-C_1
```

The terms describe:

1. Change associated with verification quality.
2. Change associated with context compatibility.
3. Interaction between the two changes.

This decomposition is descriptive.

It MUST NOT be interpreted as
a causal attribution model.

### 26.1 Example

```text
VQS1 = 0.80
C1   = 0.90

VQS2 = 0.85
C2   = 0.70

CVS1 = 0.72
CVS2 = 0.595

Delta CVS = -0.125
```

Decomposition:

```text
C1 × Delta VQS = 0.045

VQS1 × Delta C = -0.160

Delta VQS × Delta C = -0.010

Total = -0.125
```

Verification quality improved.

However, context compatibility declined
sufficiently to reduce current validity.

---

## 27. Validity and Aging

Time alone does not establish
reasoning falsity.

RAS does not mandate a universal
exponential validity decay function.

### 27.1 Review Interval

The reference policy uses:

```text
review_interval_days = 365
```

Reaching the applicable review deadline
MUST block or defer normal reuse.

### 27.2 Review Age

Review age MAY be calculated as:

```math
A_{review}=t-t_{last\ verified}
```

If the last verified time is unknown,
review age MUST remain unknown.

### 27.3 Normalized Review Age

An optional maintenance indicator is:

```math
RAI =
\frac{A_{review}}
{T_{review}}
```

Where T_review is a positive
policy-defined review interval.

RAI is not a reasoning validity score.

### 27.4 Interpretation

```text
RAI < 1
    Scheduled review interval not yet reached.

RAI >= 1
    Scheduled review interval reached or exceeded.
```

Other review triggers remain applicable.

### 27.5 Inactivity

The initial reference inactivity policy
uses three calendar years as an
archival review threshold.

Inactivity MUST NOT automatically
reduce RS, FR, EV, or UR.

---

## 28. Statistical Uncertainty

Observed ratios are dependent
on their observation populations.

A reported ratio SHOULD be accompanied
by its supporting count.

### 28.1 Minimum Representation

```json
{
  "score": 0.8,
  "successful_trials": 8,
  "valid_trials": 10
}
```

### 28.2 Optional Uncertainty Estimation

Future statistical profiles MAY support:

- Binomial confidence intervals.
- Wilson score intervals.
- Bayesian posterior estimates.
- Cluster-adjusted uncertainty.
- Independent evaluator weighting.
- Effective sample-size estimation.

### 28.3 Statistical Assumptions

Statistical uncertainty methods MUST
declare their assumptions.

A method requiring independent trials
MUST NOT be applied without considering
relevant observation dependence.

### 28.4 Composite Score Boundary

A statistical interval for RS, FR, or UR
MUST NOT automatically be interpreted
as a calibrated interval for VQS or CVS.

EV and C may contain qualitative
assessment components.

### 28.5 MVP Requirement

Advanced statistical uncertainty estimation
is optional in v0.1.

Preservation of observation counts
and limitations is mandatory.

---

## 29. Sensitivity Analysis

The reference VQS formula is linear
in its numerical components.

```math
VQS=0.3RS+0.3FR+0.2EV+0.2UR
```

Holding other components fixed:

```math
\frac{\partial VQS}{\partial RS}=0.3
```

```math
\frac{\partial VQS}{\partial FR}=0.3
```

```math
\frac{\partial VQS}{\partial EV}=0.2
```

```math
\frac{\partial VQS}{\partial UR}=0.2
```

For:

```math
CVS=VQS\times C
```

The local sensitivities are:

```math
\frac{\partial CVS}{\partial VQS}=C
```

```math
\frac{\partial CVS}{\partial C}=VQS
```

### 29.1 Interpretation

Sensitivity analysis describes
the numerical response of the formula.

It does not establish that changing
a measured metric causes real reasoning
quality to improve.

### 29.2 Resource Allocation Boundary

Sensitivity information MAY support
research prioritization.

It MUST NOT independently determine
verification budget allocation.

Risk, uncertainty, evidence quality,
and mandatory gate conditions
remain relevant.

---

## 30. Resource Utility Separation

Reasoning validity and resource utility
represent different properties.

### 30.1 Resource Difference

```math
\Delta R=R_{baseline}-R_{actual}
```

### 30.2 Resource Reduction Rate

```math
RRR=
\frac{R_{baseline}-R_{actual}}
{R_{baseline}}
```

RRR requires a positive known baseline
and comparable resource measurements.

### 30.3 Net Resource Benefit

```math
NRB =
\sum_{i=1}^{n}(B_i-A_i)
-C_{registration}
-C_{maintenance}
```

Complete NRB requires complete
relevant cost observations.

### 30.4 Validity and Utility

The following combinations are possible:

| Validity | Resource Benefit | Interpretation |
|---|---|---|
| High | Positive | Potentially useful reusable asset |
| High | Negative | Valid but costly to maintain or reuse |
| Low | Positive | Efficient but unsuitable reasoning |
| Low | Negative | Restricted and resource-inefficient |

Resource reduction MUST NOT override
mandatory validity requirements.

### 30.5 Maintenance Decisions

Low resource utility MAY justify:

- Dormancy review.
- Maintenance budget review.
- Archival review.
- Alternative method evaluation.

It MUST NOT independently establish
scientific invalidity.

---

## 31. Repository Evaluation Population

Repository-level metrics require
an explicitly defined asset population.

Let:

```math
\mathcal{A}(t,c,p)
```

represent the registered in-scope
asset population selected under
a declared evaluation policy.

### 31.1 Counting Unit

The reference counting unit is:

```text
one selected version per logical asset
```

Historical versions MUST NOT be
counted as additional current assets
unless explicitly intended by the metric.

### 31.2 Version Selection

The population definition MUST declare:

- Asset inclusion criteria.
- Version selection rule.
- Asset type inclusion.
- Context scope.
- Evaluation time.
- Evaluation policy.
- Archived asset treatment.
- Obsolete asset treatment.

### 31.3 Population Stability

Comparisons between repository evaluations
MUST account for changes in their populations.

A change in a repository metric
MAY result from:

- New assets.
- New versions.
- Changed evaluation coverage.
- Changed eligibility.
- Changed population selection.

It MUST NOT automatically be attributed
to improved reasoning quality.

---

## 32. Repository Evaluation Sets

Define the following sets.

### 32.1 Registered Population

```math
\mathcal{A}_{registered}
```

All registered asset units within
the declared evaluation population.

### 32.2 Evaluated Population

```math
\mathcal{A}_{evaluated}
\subseteq
\mathcal{A}_{registered}
```

Assets for which a current applicable
eligibility evaluation has been attempted
and recorded under the declared policy.

Evaluated outcomes include:

- Eligible.
- Rejected.
- Deferred.

Including deferred evaluations ensures
that unresolved evaluated assets are
not silently omitted from the denominator.

### 32.3 Eligible Population

```math
\mathcal{A}_{eligible}
\subseteq
\mathcal{A}_{evaluated}
```

Assets satisfying all applicable
normal reuse requirements at evaluation time.

### 32.4 Count Constraints

```math
0\leq N_{eligible}
\leq N_{evaluated}
\leq N_{registered}
```

All counts MUST refer to compatible populations.

---

## 33. Effective Reasoning Density

### 33.1 Definition

Effective Reasoning Density measures
the proportion of evaluated reasoning
assets currently eligible for normal reuse.

```math
ERD(t,c,p)=
\frac{N_{eligible}(t,c,p)}
{N_{evaluated}(t,c,p)}
```

### 33.2 Range

```math
0\leq ERD\leq1
```

### 33.3 Example

```text
Registered assets = 1000
Evaluated assets  = 800
Eligible assets   = 600

ERD = 600 / 800

ERD = 0.75
```

### 33.4 Empty Denominator

If no evaluated assets exist:

```text
ERD = null
```

### 33.5 Interpretation

ERD describes current operational
eligibility within the evaluated population.

It does not measure:

- Total intelligence.
- Scientific truth.
- Reasoning depth.
- Storage efficiency.
- Information-theoretic density.

The term density is a repository-level
operational metaphor.

---

## 34. Evaluation Coverage

### 34.1 Definition

Evaluation Coverage measures
the proportion of registered assets
included in the current evaluated population.

```math
EC(t,c,p)=
\frac{N_{evaluated}(t,c,p)}
{N_{registered}(t,c,p)}
```

### 34.2 Range

```math
0\leq EC\leq1
```

### 34.3 Example

```text
Registered assets = 1000
Evaluated assets = 800

EC = 800 / 1000

EC = 0.80
```

### 34.4 Empty Denominator

If no registered assets exist:

```text
EC = null
```

### 34.5 Interpretation

High ERD with low EC indicates
that a relatively small evaluated
population has high eligibility.

It does not establish that the
complete repository has high eligibility.

ERD SHOULD be reported together with EC.

---

## 35. Registered Eligibility Rate

### 35.1 Definition

Registered Eligibility Rate measures
the currently established eligible
proportion of the registered population.

```math
RER(t,c,p)=
\frac{N_{eligible}(t,c,p)}
{N_{registered}(t,c,p)}
```

### 35.2 Relationship to ERD and EC

When the denominators are nonzero
and the populations are compatible:

```math
RER=ERD\times EC
```

Because:

```math
\frac{N_{eligible}}{N_{evaluated}}
\times
\frac{N_{evaluated}}{N_{registered}}
=
\frac{N_{eligible}}{N_{registered}}
```

### 35.3 Example

```text
ERD = 0.75
EC  = 0.80

RER = 0.60
```

The same result is obtained directly:

```text
600 / 1000 = 0.60
```

### 35.4 Empty Evaluated Population

If registered assets exist
but no assets have been evaluated:

```text
ERD = null
EC  = 0
RER = 0
```

RER equals zero because no current
eligibility has been established.

It does not imply that every
registered asset is invalid.

The product ERD times EC MUST remain
unresolved when ERD is null.

The direct RER calculation remains
available when its denominator is positive.

### 35.5 Research Status

RER is an additional proposed
repository-level descriptive metric.

It is not a replacement for ERD and EC.

---

## 36. Resolved Evaluation Coverage

An evaluated asset may remain deferred.

To distinguish attempted evaluations
from resolved decisions, RAS MAY report
Resolved Evaluation Coverage.

Let:

```math
N_{resolved}=N_{eligible}+N_{rejected}
```

Then:

```math
REC=
\frac{N_{resolved}}
{N_{registered}}
```

### 36.1 Example

```text
Registered = 1000
Evaluated  = 800
Eligible   = 600
Rejected   = 100
Deferred   = 100

EC  = 0.80
REC = 0.70
```

### 36.2 Interpretation

EC represents evaluation coverage.

REC represents resolved decision coverage.

The metrics MUST NOT be conflated.

REC is an optional research metric
in the initial reference model.

---

## 37. Repository Comparison

Consider two synthetic repositories.

| Metric | Repository A | Repository B |
|---|---:|---:|
| Registered | 1000 | 1000 |
| Evaluated | 100 | 800 |
| Eligible | 90 | 600 |
| ERD | 0.90 | 0.75 |
| EC | 0.10 | 0.80 |
| RER | 0.09 | 0.60 |

Repository A has higher eligibility
within its evaluated population.

Repository B has substantially
greater evaluation coverage and a larger
established eligible population.

No general scientific quality ranking
can be inferred from ERD alone.

### 37.1 Metric Reporting Requirements

Repository reports SHOULD preserve:

- Registered count.
- Evaluated count.
- Eligible count.
- Rejected count.
- Deferred count.
- Unevaluated count.
- ERD.
- EC.
- RER.
- Evaluation policy.
- Evaluation context.
- Evaluation time.
- Resource accounting coverage.

---

## 38. Metabolic Evaluation Boundary

Validity metrics provide inputs
to the Metabolism Gate.

They do not directly mutate states.

| Observation | Possible Recommendation |
|---|---|
| High CVS and passed gates | Activation or maintenance |
| Intermediate CVS | Reevaluation |
| Low CVS | Restriction or deprecation |
| Unknown CVS | Defer normal reuse |
| Critical falsification | Immediate scoped restriction |
| Review deadline | Mandatory reevaluation |
| Extended inactivity | Dormancy or archival review |
| Negative NRB | Resource allocation review |

Every recommendation MUST preserve
the applicable context and policy.

The lifecycle transition mechanism
MUST validate resulting state changes.

---

## 39. Formula Registry Architecture

The reference formula registry is:

`../registry/formula-profiles.json`

Mandatory reference profiles:

```text
vqs-weighted-v0.1
vqs-bootstrap-v0.1
```

Optional research profiles proposed
by this specification include:

```text
ev-rubric-v0.1
context-rubric-v0.1
```

Optional profiles MUST NOT be treated
as implemented merely because they
are listed in this specification.

### 39.1 Registry Requirements

Each formula profile MUST define:

- Formula identifier.
- Formula version.
- Required input metrics.
- Input ranges.
- Calculation semantics.
- Missing-value behavior.
- Output range.
- Numerical precision.
- Rounding behavior.
- Known limitations.

### 39.2 Immutable Formula Definitions

An existing formula version MUST NOT
be silently redefined.

Changing weights, input meaning,
rounding, or missing-value handling
requires an explicit revision.

### 39.3 Formula Execution

Registry formula expressions MUST be
treated as declarative evaluation data.

Untrusted registry content MUST NOT
be directly executed through eval,
exec, shell execution, or equivalent
unrestricted mechanisms.

The reference implementation SHOULD
dispatch to explicitly supported
calculation functions.

---

## 40. Numerical Precision

The reference certificate specification
proposes:

```text
stored_score_decimal_places = 12
rounding_mode = ROUND_HALF_EVEN
```

### 40.1 Calculation Representation

The reference implementation SHOULD use:

- Python Decimal.
- Exact rational arithmetic where practical.
- PostgreSQL NUMERIC.

### 40.2 Threshold Comparisons

Threshold comparisons MUST use
the unrounded calculation result
or an exact equivalent comparison.

### 40.3 Storage Rounding

Stored scores MAY be rounded
according to the declared profile.

The calculation basis MUST remain
available for reconstruction.

### 40.4 Display Rounding

Displayed values MUST NOT determine
operational eligibility.

Example:

```text
Actual CVS = 0.74996

Displayed CVS = 0.7500

Activation threshold = 0.75

Numerical requirement = not satisfied
```

### 40.5 Unresolved Precision

If numerical precision is insufficient
to determine which side of a threshold
a value belongs to, eligibility MUST
remain deferred until resolved.

---

## 41. Machine-Readable Evaluation Result

The following structure illustrates
a synthetic validity evaluation.

It is not a separate mandatory
database entity or certificate schema.

```json
{
  "record_id": "10000000-0000-4000-8000-000000000002",
  "asset_id": "20000000-0000-4000-8000-000000000001",
  "asset_version": 2,
  "context_id": "CTX-001",
  "evaluation_mode": "standard",
  "evaluation_basis": "simulation",
  "evaluation_profile": "empirical-default-v0.1",
  "formula_profile": "vqs-weighted-v0.1",
  "formula_version": "0.1.0",
  "policy_id": "VGS-DEFAULT-001",
  "policy_version": "0.1.0",
  "scores": {
    "reproducibility": 0.84,
    "falsification_resistance": 0.78,
    "evidence_quality": 0.9,
    "usage_reliability": 0.88,
    "verification_quality_score": 0.842,
    "context_compatibility": 0.7,
    "current_validity_score": 0.5894,
    "bootstrap_verification_quality_score": null,
    "bootstrap_current_validity_score": null
  },
  "observations": {
    "reproduction_trials": 100,
    "successful_reproductions": 84,
    "falsification_trials": 50,
    "survived_falsification_trials": 39,
    "successful_usage": 880,
    "failed_usage": 120,
    "unknown_usage": 0,
    "rejected_usage": 0
  },
  "observation_sufficiency": "pass",
  "numerical_recommendation": "deprecation_candidate",
  "evaluated_at": "2026-12-15T01:00:00Z",
  "experimental": true
}
```

The example records numerical evaluation
rather than committed lifecycle authority.

Actual normal reuse remains unauthorized
because the evaluation basis is simulation.

A complete verification certificate
MUST satisfy the certificate specification.

---

## 42. Machine-Readable Repository Metrics

The following example represents
a synthetic repository evaluation.

```json
{
  "metric_profile": "repository-validity-v0.1",
  "context_id": "CTX-001",
  "policy_id": "VGS-DEFAULT-001",
  "policy_version": "0.1.0",
  "counting_unit": "selected-version-per-logical-asset",
  "population_definition": {
    "selection": "declared-in-scope-assets",
    "version_selection": "one-preselected-version-per-asset",
    "include_archived": true,
    "include_obsolete": true
  },
  "counts": {
    "registered": 1000,
    "evaluated": 800,
    "eligible": 600,
    "rejected": 100,
    "deferred": 100,
    "unevaluated": 200
  },
  "metrics": {
    "effective_reasoning_density": 0.75,
    "evaluation_coverage": 0.8,
    "registered_eligibility_rate": 0.6,
    "resolved_evaluation_coverage": 0.7
  },
  "evaluation_basis": "simulation",
  "evaluated_at": "2026-12-15T01:00:00Z",
  "experimental": true
}
```

The population selection MUST occur
before evaluating eligibility to avoid
selecting only favorable asset versions.

The example does not represent actual
repository statistics.

---

## 43. Reference Calculation Functions

The following Python reference illustrates
the mathematical calculation layer.

It uses exact rational arithmetic
for the defined weighted formulas
and threshold comparisons.

```python
from decimal import Decimal, localcontext, ROUND_HALF_EVEN
from fractions import Fraction


def score(value):
    if value is None:
        return None

    if isinstance(value, bool):
        raise ValueError("Boolean is not a score")

    if isinstance(value, Fraction):
        result = value
    else:
        parsed = Decimal(str(value))

        if not parsed.is_finite():
            raise ValueError("Non-finite score")

        result = Fraction(parsed)

    if result < 0 or result > 1:
        raise ValueError("Score outside allowed range")

    return result


def count(value):
    if value is None:
        return None

    if type(value) is not int or value < 0:
        raise ValueError("Invalid observation count")

    return value


def ratio(numerator, denominator):
    numerator = count(numerator)
    denominator = count(denominator)

    if numerator is None and denominator is None:
        return None

    if numerator is None or denominator is None:
        raise ValueError("Incomplete count pair")

    if numerator > denominator:
        raise ValueError("Numerator exceeds denominator")

    if denominator == 0:
        return None

    return Fraction(numerator, denominator)


def calculate_rs(successful, total):
    return ratio(successful, total)


def calculate_fr(survived, total):
    return ratio(survived, total)


def calculate_ur(successful, failed):
    successful = count(successful)
    failed = count(failed)

    if successful is None and failed is None:
        return None

    if successful is None or failed is None:
        raise ValueError("Incomplete usage counts")

    return ratio(successful, successful + failed)


def calculate_vqs(rs, fr, ev, ur):
    values = [score(x) for x in (rs, fr, ev, ur)]

    if any(x is None for x in values):
        return None

    weights = [
        Fraction(3, 10),
        Fraction(3, 10),
        Fraction(2, 10),
        Fraction(2, 10)
    ]

    return sum(
        (v * w for v, w in zip(values, weights)),
        Fraction(0)
    )


def calculate_bootstrap_vqs(rs, fr, ev):
    values = [score(x) for x in (rs, fr, ev)]

    if any(x is None for x in values):
        return None

    return (
        Fraction(3, 10) * values[0]
        + Fraction(3, 10) * values[1]
        + Fraction(2, 10) * values[2]
    ) / Fraction(8, 10)


def calculate_cvs(vqs, compatibility):
    vqs = score(vqs)
    compatibility = score(compatibility)

    if vqs is None or compatibility is None:
        return None

    return vqs * compatibility


def classify_numerical_region(
    cvs,
    activation_threshold="0.75",
    deprecation_threshold="0.60"
):
    cvs = score(cvs)
    activation = score(activation_threshold)
    deprecation = score(deprecation_threshold)

    if activation is None or deprecation is None:
        raise ValueError("Unresolved threshold")

    if deprecation >= activation:
        raise ValueError("Invalid threshold ordering")

    if cvs is None:
        return "unknown"

    if cvs >= activation:
        return "activation_candidate"

    if cvs >= deprecation:
        return "reevaluation_required"

    return "deprecation_candidate"


def calculate_repository_metrics(
    registered,
    evaluated,
    eligible
):
    registered = count(registered)
    evaluated = count(evaluated)
    eligible = count(eligible)

    if any(
        x is None
        for x in (registered, evaluated, eligible)
    ):
        raise ValueError("Incomplete population counts")

    if not eligible <= evaluated <= registered:
        raise ValueError("Invalid population counts")

    return {
        "effective_reasoning_density":
            ratio(eligible, evaluated),

        "evaluation_coverage":
            ratio(evaluated, registered),

        "registered_eligibility_rate":
            ratio(eligible, registered)
    }


def format_score(value, places=12):
    if value is None:
        return None

    value = score(value)

    # Exact half-even rounding to the requested
    # number of decimal places.
    scale = 10 ** places

    quotient, remainder = divmod(
        value.numerator * scale,
        value.denominator
    )

    doubled = remainder * 2

    if doubled > value.denominator:
        quotient += 1
    elif doubled == value.denominator:
        if quotient % 2:
            quotient += 1

    with localcontext() as ctx:
        ctx.prec = max(places + 4, 32)

        return Decimal(quotient).scaleb(-places)
```

The functions illustrate arithmetic
and numerical classification only.

They do not establish:

- Observation authenticity.
- Population compatibility.
- Evidence sufficiency.
- Context correctness.
- Bootstrap applicability.
- Mandatory gate satisfaction.
- Operational authorization.

The complete validity evaluator
MUST enforce these requirements
through the applicable RAS and VGS procedures.

---

## 44. Reference Evaluation Sequence

```text
1. Resolve exact asset identity.

2. Resolve evaluation policy.

3. Resolve applicable formula profiles.

4. Select compatible observations.

5. Resolve corrected and duplicate observations.

6. Validate observation counts.

7. Derive RS.

8. Derive FR.

9. Resolve EV.

10. Derive UR.

11. Evaluate observation sufficiency.

12. Determine standard or bootstrap applicability.

13. Calculate the applicable VQS.

14. Evaluate context compatibility.

15. Calculate the applicable CVS.

16. Evaluate mandatory gate results.

17. Classify numerical recommendations.

18. Produce the evaluation result.

19. Preserve provenance and supporting references.

20. Submit the result to VGS and lifecycle control.
```

Confirmed critical findings MUST invoke
the required restriction procedure
without waiting for completion of
ordinary numerical calculations.

---

## 45. Persistence Architecture

Validity metrics are derived from
the existing RAS persistence model.

| Data | Persistence Source |
|---|---|
| Reasoning identity | sie_entry |
| Mandatory assumptions | sie_assumption |
| Embedded evidence | sie_evidence |
| Structural dependencies | sie_entry_link |
| Reproduction observations | sie_validation_event |
| Falsification observations | sie_validation_event |
| Evidence assessments | sie_validation_event |
| Context assessments | sie_validation_event |
| Usage outcomes | sie_usage |
| Operational restrictions | sie_metabolism_event |
| Historical score snapshots | sie_validation_event.certificate |

A separate validity score table
is not required in the eleven-table MVP.

### 45.1 Current Evaluation Projection

Current scores MAY be calculated on demand.

Cached evaluation results MAY be exposed
through a separate operational projection.

Cached scores MUST NOT override current
mandatory restrictions.

### 45.2 Historical Snapshots

Issued certificate scores MUST remain
associated with the exact evaluation
configuration and observation population.

### 45.3 Repository Metrics

Repository metrics MAY be calculated
through application queries and
read-oriented database projections.

A database view MUST NOT treat
active status alone as established
context-specific eligibility.

---

## 46. Verification Certificate Integration

A verification certificate MUST preserve
the applicable validity model fields.

These include:

- Numerical component scores.
- Aggregate scores.
- Observation counts.
- Observation references.
- Formula profile.
- Evaluation policy.
- Context.
- Evaluation cutoff.
- Mandatory gate results.
- Evaluation basis.
- Decision provenance.

Standard and bootstrap scores
MUST remain distinguishable.

A certificate does not eliminate
the requirement for current eligibility
evaluation.

---

## 47. Resource-Aware Evaluation

Validity evaluation consumes resources.

The implementation MUST respect
declared verification budgets.

Evaluation priority MAY consider:

- Consequences of incorrect reuse.
- Unresolved assumptions.
- Observation uncertainty.
- Environmental drift.
- Dependency impact.
- Expected reuse demand.
- Evaluation expenditure.

A high expected resource benefit
MUST NOT override mandatory gates.

Budget exhaustion MUST NOT produce
a favorable evaluation by default.

---

## 48. External Interoperability

| Framework | Intended Responsibility |
|---|---|
| Structural DNA | Reasoning structure |
| RTL | Structural and topology evaluation |
| RRG | Evaluation resource allocation |
| RRAP | Resource accounting |
| VGS | Mandatory gates and eligibility |
| RAS | Reasoning persistence |
| RCV Ledger | Usage and circulation observations |
| SIE | Future repository-scale reasoning infrastructure |

External integration is optional.

RAS v0.1 MUST support standalone
validity calculation using local
compatible observation records.

Unverified interoperability MUST NOT
be presented as established.

---

## 49. Evaluation Integrity

Implementations MUST consider:

- Fabricated observation counts.
- Duplicate trial populations.
- Selective reporting of successes.
- Suppression of counterevidence.
- Artificial usage inflation.
- Unauthorized formula changes.
- Favorable context selection.
- Exclusion of deferred assets.
- Incorrect version selection.
- Simulation contamination.
- Display rounding manipulation.

### 49.1 Population Selection Bias

Repository evaluation MUST NOT
select only favorable assets
while claiming full repository coverage.

### 49.2 Policy Comparison

Scores derived under incompatible
policies MUST NOT be treated
as directly comparable.

### 49.3 Mathematical Consistency

Correct arithmetic does not establish
the authenticity or scientific validity
of its inputs.

---

## 50. Prohibited Operations

A conforming validity implementation MUST NOT:

1. Treat VQS as a calibrated probability of truth.
2. Treat CVS as universal context-independent validity.
3. Accept non-finite scores.
4. Convert unknown metrics into zero or one.
5. Divide by an empty observation denominator.
6. Count duplicated observations independently.
7. Aggregate incompatible observation populations.
8. Treat correlated evaluations as automatically independent.
9. Convert evidence category directly into evidence quality.
10. Override critical falsification using aggregate scores.
11. Override mandatory assumption failures using context scores.
12. Calculate standard VQS with missing required metrics.
13. Use bootstrap scores as standard VQS.
14. Select bootstrap evaluation to conceal unfavorable UR.
15. Authorize normal reuse from numerical scores alone.
16. Present simulated observations as empirical results.
17. Use displayed rounding for threshold authorization.
18. Silently redefine an existing formula profile.
19. Overwrite historical certificate scores.
20. Treat resource efficiency as proof of correctness.
21. Treat age alone as scientific invalidity.
22. Treat inactivity as failed reasoning.
23. Treat ERD as total repository intelligence.
24. Hide evaluation coverage when comparing ERD.
25. Exclude deferred evaluations merely to increase ERD.
26. Count historical versions as additional current assets without declaration.
27. Treat an optional research formula as an authorized operational policy.

---

## 51. Minimum Validation Cases

| Test ID | Scenario | Expected Result |
|---|---|---|
| RVM-T001 | RS equals 84 / 100 | 0.84 |
| RVM-T002 | FR equals 39 / 50 | 0.78 |
| RVM-T003 | UR equals 880 / 1000 | 0.88 |
| RVM-T004 | Reproduction denominator zero | null |
| RVM-T005 | Falsification denominator zero | null |
| RVM-T006 | Known usage denominator zero | null |
| RVM-T007 | Unknown observation population | Preserve unknown |
| RVM-T008 | Negative observation count | Reject |
| RVM-T009 | Success count exceeds denominator | Reject |
| RVM-T010 | Boolean observation count | Reject |
| RVM-T011 | Score below zero | Reject |
| RVM-T012 | Score above one | Reject |
| RVM-T013 | Non-finite score | Reject |
| RVM-T014 | Boolean score | Reject |
| RVM-T015 | Standard VQS example | 0.842 |
| RVM-T016 | Standard VQS with missing RS | null |
| RVM-T017 | Standard VQS with missing UR | null |
| RVM-T018 | Bootstrap VQS example | 0.8325 |
| RVM-T019 | Bootstrap VQS with missing EV | null |
| RVM-T020 | Bootstrap despite known adverse UR | Reject applicability |
| RVM-T021 | CVS equals 0.842 x 0.70 | 0.5894 |
| RVM-T022 | CVS with unknown C | null |
| RVM-T023 | CVS with unknown VQS | null |
| RVM-T024 | CVS with C equal to one | Equal VQS |
| RVM-T025 | CVS with C equal to zero | Zero |
| RVM-T026 | CVS exceeds VQS | Reject calculation |
| RVM-T027 | CVS equals 0.75 | Activation candidate |
| RVM-T028 | CVS equals 0.60 | Reevaluation required |
| RVM-T029 | CVS below 0.60 | Deprecation candidate |
| RVM-T030 | CVS equals 0.74996 | Not activation candidate |
| RVM-T031 | Invalid threshold ordering | Reject |
| RVM-T032 | High CVS with critical falsification | Block reuse |
| RVM-T033 | High CVS with denied permission | Block reuse |
| RVM-T034 | Unknown mandatory assumption | Defer |
| RVM-T035 | Invalid mandatory dependency | Block |
| RVM-T036 | High RS with insufficient observations | Block or defer |
| RVM-T037 | Duplicate trial population | Deduplicate |
| RVM-T038 | Incompatible context populations | Reject aggregation |
| RVM-T039 | Unequal batches aggregated by counts | 59 / 110 |
| RVM-T040 | Simulated trials included in empirical RS | Reject aggregation |
| RVM-T041 | Simulated usage included in empirical UR | Reject aggregation |
| RVM-T042 | Rejected requests included in UR | Reject aggregation |
| RVM-T043 | Unknown outcomes included in UR | Reject aggregation |
| RVM-T044 | Historical VQS overwritten | Reject |
| RVM-T045 | Formula weights changed under same version | Reject |
| RVM-T046 | Review deadline reached | Block or defer normal reuse |
| RVM-T047 | Age alone creates scientific invalidity | Reject |
| RVM-T048 | Negative NRB with high validity | Preserve distinction |
| RVM-T049 | Positive NRB with critical falsification | Block reuse |
| RVM-T050 | ERD equals 600 / 800 | 0.75 |
| RVM-T051 | EC equals 800 / 1000 | 0.80 |
| RVM-T052 | RER equals 600 / 1000 | 0.60 |
| RVM-T053 | Compatible RER equals ERD x EC | Accept |
| RVM-T054 | Zero evaluated population | Null ERD |
| RVM-T055 | Zero registered population | Null EC and RER |
| RVM-T056 | Registered but no evaluated assets | EC = 0, RER = 0 |
| RVM-T057 | Eligible exceeds evaluated | Reject |
| RVM-T058 | Evaluated exceeds registered | Reject |
| RVM-T059 | Historical versions inflate current population | Reject selection |
| RVM-T060 | Deferred evaluations removed to increase ERD | Reject reporting |
| RVM-T061 | Incompatible policies compared without disclosure | Reject comparison |
| RVM-T062 | Current score differs from historical score | Preserve both |
| RVM-T063 | Unknown evidence profile | Defer |
| RVM-T064 | Optional formula used without authorization | Reject |
| RVM-T065 | Bootstrap score stored in standard field | Reject |
| RVM-T066 | Minimum compatibility for VQS 0.842 | 0.75 / 0.842 |
| RVM-T067 | VQS below activation threshold | Numerical activation impossible |
| RVM-T068 | Zero VQS used in division | Prevent division |
| RVM-T069 | Validity change decomposition | Reconstruct total change |
| RVM-T070 | Correct rounding without threshold mutation | Accept |
| RVM-T071 | Untrusted formula text executed directly | Reject implementation |
| RVM-T072 | Unknown critical falsification assessment | Block or defer |
| RVM-T073 | Incomplete paired observation counts | Reject calculation |
| RVM-T074 | New observation after historical cutoff | Exclude from historical score |
| RVM-T075 | Current score used without exact asset version | Reject association |
| RVM-T076 | Empty UR population used as known zero reliability | Reject interpretation |
| RVM-T077 | Unknown usage history treated as bootstrap eligibility | Defer |
| RVM-T078 | Current high score releases unrelated restriction | Reject |
| RVM-T079 | Recalculation uses original formula version | Accept |
| RVM-T080 | Repository metric claimed as scientific truth | Reject interpretation |

These cases define expected behavior.

They do not represent completed
software or empirical tests.

---

## 52. Reference Implementation Files

```text
reasoning-asset-store/
├── specs/
│   ├── validity-model.md
│   ├── verification-gate-v0.1.md
│   ├── verification-certificate.md
│   ├── lifecycle-protocol.md
│   └── metabolism-protocol.md
│
├── registry/
│   ├── formula-profiles.json
│   ├── evidence-profiles.json
│   └── verification-policies.json
│
├── schemas/
│   ├── validation-event.schema.json
│   ├── reuse-event.schema.json
│   └── verification-certificate.schema.json
│
├── scripts/
│   ├── validate.py
│   ├── evaluate_validity.py
│   ├── evaluate_gate.py
│   └── evaluate_metabolism.py
│
├── examples/
│   ├── verification-certificate.json
│   ├── bootstrap-evaluation.json
│   ├── insufficient-evidence.json
│   └── critical-falsification.json
│
└── tests/
    ├── test_validity.py
    ├── test_verification_gate.py
    ├── test_reuse.py
    └── test_metabolism.py
```

These files represent the planned
reference implementation.

The listing does not establish
implementation completion.

---

## 53. Conformance Requirements

A conforming validity evaluator MUST:

- Preserve exact asset-version identity.
- Preserve evaluation context and time.
- Resolve versioned evaluation profiles.
- Validate numerical domains.
- Preserve missing values.
- Derive RS, FR, and UR from compatible counts.
- Preserve EV and C evaluation provenance.
- Calculate standard VQS correctly.
- Calculate standard CVS correctly.
- Separate bootstrap evaluation.
- Enforce observation sufficiency.
- Preserve mandatory gate priority.
- Prevent numerical authorization bypass.
- Preserve historical certificate scores.
- Prevent incompatible aggregation.
- Maintain simulation separation.
- Preserve repository population definitions.
- Report evaluation coverage.
- Separate resource utility from validity.
- Document implementation limitations.

Validity calculation conformance does not
independently establish scientific correctness,
empirical reliability, or full RAS conformance.

---

## 54. Research Limitations

The validity model remains experimental.

Open research questions include:

- Calibration of VQS weights.
- Validity of multiplicative context adjustment.
- Evidence rubric reliability.
- Context rubric reliability.
- Appropriate observation counts.
- Observation dependence.
- Falsification challenge quality.
- Domain-specific thresholds.
- Statistical uncertainty representation.
- Evaluation window selection.
- Maintenance cost optimization.
- Repository metric interpretation.
- Resistance to score manipulation.

The model does not establish
a universal measurement of reasoning truth.

Its mathematical definitions provide
explicit and testable research hypotheses.

---

## 55. Future Extensions

Potential extensions include:

- Domain-specific aggregation models.
- Statistical uncertainty intervals.
- Bayesian validity assessment.
- Independence-adjusted observations.
- Component-level validity scores.
- Risk-adjusted verification requirements.
- Context-specific validity surfaces.
- Structured environmental drift models.
- Resource-aware reevaluation scheduling.
- Formula calibration experiments.
- Cross-repository metric comparison.
- Distributed observation verification.
- Effective reasoning ecosystem analysis.

Future extensions MUST preserve
the invariant core of RAS.

---

## 56. Design Declaration

Reasoning validity is not a permanent
property of a stored conclusion.

It depends on:

- The reasoning structure.
- The supporting evidence.
- The observed reproducibility.
- The investigated counterexamples.
- The recorded reuse outcomes.
- The current environment.
- The applicable evaluation policy.

Verification quality describes
the recorded basis of evaluation.

Context compatibility describes
the relationship between reasoning
and the proposed environment.

Current validity combines these
dimensions under an explicit model.

Mandatory gates determine whether
the reasoning may be operationally reused.

Repository metrics describe the coverage
and distribution of established eligibility.

The objective is not to maximize
numerical verification scores.

The objective is to maintain
reasoning whose use remains justified,
traceable, and sustainable.

---

## Kazene Research Institute

### Reasoning Validity Model v0.1

**Measure the Observations.**

**Evaluate the Evidence.**

**Match the Environment.**

**Preserve the Uncertainty.**

**Maintain the Validity.**

---

End of Specification.
