
# RAS Data Model Specification

## PostgreSQL Persistence Architecture v0.1

### Reasoning Assets, Verification History, and Reasoning Metabolism

---

## 0. Specification Metadata

| Field | Value |
|---|---|
| Specification | RAS Data Model |
| Version | 0.1.0 |
| Status | Experimental Draft |
| Date | 2026-12-15 |
| Parent Specification | RAS v0.1 |
| Database | PostgreSQL |
| Reference Implementation | SQL / JSON / Python |
| Core Tables | 11 |
| Organization | Kazene Research Institute |

This specification inherits the normative terminology
and invariant core defined in:

- `ras-v0.1.md`
- `reasoning-object.md`

---

## 1. Purpose

This specification defines the persistence architecture
of Reasoning Asset Store (RAS).

The data model supports:

- Reasoning asset persistence
- Structural DNA representation
- Asset identity and versioning
- Evidence and provenance management
- Reasoning relationship graphs
- Asset classification and retrieval
- Verification observations
- Verification certificate preservation
- Context-dependent reuse
- Resource accounting
- Reasoning metabolism
- Historical integrity

The database is not intended to determine truth
independently.

It provides the structural foundation upon which
verification, reuse, and metabolic decisions
can be recorded and evaluated.

---

## 2. Design Principles

### 2.1 Entry-Centered Architecture

The reasoning entry is the central persistence unit.

Problem statements and conclusions are stored
within the reasoning entry.

Separate problem and conclusion tables
are not required for the initial MVP.

### 2.2 Selective Normalization

Independent tables are introduced when data requires:

- Independent identity
- Multiple records per asset
- Referential integrity
- Relationship traversal
- Historical preservation
- Event-level accounting

Flexible structured metadata MAY use JSONB.

JSONB MUST NOT be used to bypass required
identity or referential constraints.

### 2.3 Version-Specific Persistence

Every reasoning asset version is represented
by an independent entry record.

Historical observations MUST reference
the exact version evaluated or reused.

### 2.4 Content-State Separation

Finalized reasoning content MUST remain immutable.

Operational metadata MAY change through
authorized and traceable transactions.

### 2.5 Observation Preservation

Verification, reuse, and metabolism observations
MUST remain distinguishable from reasoning content.

### 2.6 Conservative Eligibility

Incomplete or inconsistent persistence data
MUST NOT authorize normal reasoning reuse.

### 2.7 Logical Metabolism

Metabolic selection MUST primarily operate
through state changes and reuse restrictions.

Automatic irreversible deletion is prohibited.

---

## 3. Persistence Layers

RAS defines three logical persistence layers.

| Layer | Function |
|---|---|
| L1 | Reasoning persistence |
| L2 | Classification and retrieval |
| L3 | Observation and metabolism |

### L1 — Reasoning Persistence

- sie_entry
- sie_assumption
- sie_reasoning_step
- sie_evidence
- sie_source
- sie_entry_link

### L2 — Classification and Retrieval

- sie_tag
- sie_entry_tag

### L3 — Observation and Metabolism

- sie_usage
- sie_validation_event
- sie_metabolism_event

These layers are logical responsibilities.

They do not require physically separate databases.

---

## 4. Database Conventions

### 4.1 Table Prefix

All core tables use the `sie_` prefix.

The prefix is retained for conceptual compatibility
with the future Super Intelligence Encyclopedia
(SIE) architecture.

### 4.2 Naming Convention

Database objects use lowercase snake_case names.

Examples:

```text
sie_entry
asset_id
created_at
validation_status
metabolic_status
```

### 4.3 Primary Keys

The reference implementation uses UUIDs
for primary entity and event identifiers.

UUID generation MAY be performed by PostgreSQL
or by the authorized application layer.

### 4.4 Local Identifiers

Assumption, evidence, and source identifiers
are scoped to individual entry records.

Examples:

```text
A1
E1
SRC1
```

These identifiers MUST NOT be interpreted
as globally unique identifiers.

### 4.5 Timestamps

Database timestamps use TIMESTAMPTZ.

Exported timestamps MUST use
RFC 3339-compatible representations.

UTC is recommended for interchange.

### 4.6 Numerical Values

Confidence, evaluation scores, and resource
measurements use NUMERIC in the reference model.

Unknown numerical values MUST remain NULL.

Non-finite numerical values MUST be rejected.

### 4.7 Structured Metadata

JSONB MAY be used for structured fields
without dedicated relational tables.

The application layer MUST validate their
structure and semantic requirements.

### 4.8 Deletion Policy

Core historical relationships use restrictive
foreign-key deletion behavior.

Automatic cascading deletion of reasoning assets,
verification history, or usage history
MUST NOT be enabled.

---

## 5. Enumerated Types

The reference implementation defines
the following enumerated domains.

### 5.1 Entry Type

```sql
CREATE TYPE entry_type AS ENUM (
    'fact',
    'method',
    'reasoning',
    'failure',
    'wisdom'
);
```

### 5.2 Validation Status

```sql
CREATE TYPE validation_status AS ENUM (
    'draft',
    'candidate',
    'review',
    'verified',
    'rejected'
);
```

### 5.3 Metabolic Status

```sql
CREATE TYPE metabolic_status AS ENUM (
    'dormant',
    'active',
    'stale',
    'deprecated',
    'archived',
    'obsolete'
);
```

### 5.4 Relation Type

```sql
CREATE TYPE relation_type AS ENUM (
    'supports',
    'contradicts',
    'extends',
    'depends_on',
    'derived_from'
);
```

### 5.5 Source Type

```sql
CREATE TYPE source_type AS ENUM (
    'human',
    'ai',
    'hybrid'
);
```

### 5.6 Evidence Level

```sql
CREATE TYPE evidence_level AS ENUM (
    'E0',
    'E1',
    'E2',
    'E3',
    'E4',
    'E5'
);
```

Evidence level ordering MUST NOT independently
determine evidence quality.

### 5.7 Evidence Relation

```sql
CREATE TYPE evidence_relation AS ENUM (
    'supports',
    'contradicts',
    'contextualizes'
);
```

### 5.8 Reuse Type

```sql
CREATE TYPE reuse_type AS ENUM (
    'full',
    'partial',
    'rejected'
);
```

### 5.9 Reuse Mode

```sql
CREATE TYPE reuse_mode AS ENUM (
    'normal',
    'evaluation'
);
```

### 5.10 Reuse Outcome

```sql
CREATE TYPE reuse_outcome AS ENUM (
    'success',
    'failure',
    'unknown'
);
```

### 5.11 Measurement Type

```sql
CREATE TYPE measurement_type AS ENUM (
    'measured',
    'estimated',
    'simulation'
);
```

### 5.12 Validation Event Type

```sql
CREATE TYPE validation_event_type AS ENUM (
    'structural_validation',
    'reproduction',
    'falsification',
    'evidence_review',
    'applicability_review',
    'verification_decision'
);
```

### 5.13 Metabolism Event Type

```sql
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
```

These enumerations define the initial reference domains.

Future modifications MUST be introduced through
explicit specification and database migrations.

---

## 6. Conceptual Entity Relationship Model

```mermaid
erDiagram
    SIE_ENTRY ||--o{ SIE_ASSUMPTION : declares
    SIE_ENTRY ||--o{ SIE_REASONING_STEP : contains
    SIE_ENTRY ||--o{ SIE_EVIDENCE : preserves
    SIE_ENTRY ||--o{ SIE_SOURCE : attributes

    SIE_ENTRY ||--o{ SIE_ENTRY_LINK : originates
    SIE_ENTRY ||--o{ SIE_ENTRY_LINK : targets

    SIE_ENTRY ||--o{ SIE_ENTRY_TAG : classified_by
    SIE_TAG ||--o{ SIE_ENTRY_TAG : identifies

    SIE_ENTRY ||--o{ SIE_USAGE : reused_as
    SIE_ENTRY ||--o{ SIE_VALIDATION_EVENT : evaluated_by
    SIE_ENTRY ||--o{ SIE_METABOLISM_EVENT : maintained_by

    SIE_SOURCE o|--o{ SIE_EVIDENCE : provides
```

The model contains eleven core tables.

Verification certificates are preserved within
validation events rather than in a separate table.

---

## 7. Table Overview

| Table | Primary Responsibility |
|---|---|
| sie_entry | Versioned reasoning asset |
| sie_assumption | Explicit reasoning assumptions |
| sie_reasoning_step | Ordered reasoning components |
| sie_evidence | Embedded evidence |
| sie_source | Embedded provenance |
| sie_entry_link | Structural relationships |
| sie_tag | Classification vocabulary |
| sie_entry_tag | Entry classification |
| sie_usage | Reuse and resource observations |
| sie_validation_event | Verification observations and decisions |
| sie_metabolism_event | Operational transitions and restrictions |

---

## 8. Table: sie_entry

### 8.1 Purpose

`sie_entry` is the central reasoning asset table.

Each row represents one version of
one logical reasoning asset.

### 8.2 Column Definition

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary key |
| asset_id | UUID | NOT NULL |
| version | INTEGER | NOT NULL, positive |
| type | entry_type | NOT NULL |
| title | TEXT | NOT NULL |
| summary | TEXT | Nullable |
| problem_statement | TEXT | Conditional |
| conclusion | TEXT | Conditional |
| structural_input | JSONB | Conditional |
| structural_process | JSONB | Conditional |
| structural_output | JSONB | Conditional |
| failure_conditions | JSONB | Conditional |
| invalidation_conditions | JSONB | Conditional |
| applicability | JSONB | Conditional |
| confidence | NUMERIC | Nullable, 0–1 |
| creator | TEXT | NOT NULL |
| source_type | source_type | NOT NULL |
| origin_created_at | TIMESTAMPTZ | NOT NULL |
| permissions | JSONB | NOT NULL |
| validation_status | validation_status | NOT NULL |
| metabolic_status | metabolic_status | NOT NULL |
| review_required | BOOLEAN | NOT NULL |
| last_verified_at | TIMESTAMPTZ | Nullable |
| review_due_at | TIMESTAMPTZ | Nullable |
| finalized_at | TIMESTAMPTZ | Nullable |
| state_revision | BIGINT | NOT NULL |
| search_vector | TSVECTOR | Derived |
| created_at | TIMESTAMPTZ | NOT NULL |
| updated_at | TIMESTAMPTZ | NOT NULL |

### 8.3 Identity Mapping

The database field:

```text
sie_entry.id
```

corresponds to the interchange field:

```text
record_id
```

The public record identifier MUST remain unchanged
during import and export.

### 8.4 Identity Constraints

```sql
UNIQUE (asset_id, version)

CHECK (version >= 1)

CHECK (state_revision >= 0)
```

### 8.5 Confidence Constraint

```sql
CHECK (
    confidence IS NULL
    OR confidence BETWEEN 0 AND 1
)
```

Unknown confidence MUST remain NULL.

### 8.6 State Compatibility

```sql
CHECK (
    metabolic_status <> 'active'
    OR validation_status = 'verified'
)
```

The constraint above is necessary
but not sufficient for activation.

Additional VGS and context checks are required.

### 8.7 Initial State

A newly registered reasoning record begins with:

```text
validation_status = draft
metabolic_status = dormant
state_revision = 0
finalized_at = NULL
last_verified_at = NULL
review_due_at = NULL
```

Permissions default to denying reuse unless
explicitly granted by an authorized actor.

### 8.8 Finalization

`finalized_at` records the first successful
transition into candidate status.

Once finalized, the reasoning content
MUST NOT be silently modified.

Returning to review or rejected status
MUST NOT remove the finalization boundary.

### 8.9 Finalized Content

The following entry fields are immutable
after finalization:

- id
- asset_id
- version
- type
- title
- summary
- problem_statement
- conclusion
- structural_input
- structural_process
- structural_output
- failure_conditions
- invalidation_conditions
- applicability
- confidence
- creator
- source_type
- origin_created_at
- created_at
- finalized_at

Substantive revisions require a new record.

### 8.10 Mutable Operational Fields

Authorized operational changes MAY affect:

- permissions
- validation_status
- metabolic_status
- review_required
- last_verified_at
- review_due_at
- state_revision
- updated_at

Changes affecting eligibility MUST be associated
with traceable operational events.

### 8.11 Derived Fields

`search_vector` is a derived search field.

It is not authoritative reasoning content.

It MAY be regenerated without creating
a new reasoning asset version.

---

## 9. Table: sie_assumption

### 9.1 Purpose

Stores explicit assumptions belonging
to a reasoning asset version.

### 9.2 Column Definition

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary key |
| entry_id | UUID | FK to sie_entry.id |
| assumption_id | TEXT | NOT NULL |
| statement | TEXT | NOT NULL |
| mandatory | BOOLEAN | NOT NULL |
| metadata | JSONB | Optional |
| created_at | TIMESTAMPTZ | NOT NULL |

All foreign-key fields are NOT NULL
unless explicitly declared nullable.

### 9.3 Constraints

```sql
UNIQUE (entry_id, assumption_id)
```

The assumption identifier and statement
MUST be nonempty.

### 9.4 Mandatory Assumptions

A mandatory assumption represents
a required condition for normal reuse.

Its current truth or applicability
MUST be evaluated for the target context.

The assumption row describes the condition itself.

It MUST NOT be overwritten merely because
an environmental observation has changed.

Current assumption evaluations belong
to validation events.

### 9.5 Content Protection

Assumptions belonging to finalized entries
MUST NOT be inserted, modified, or deleted
as a substantive content change.

Such changes require a new entry version.

---

## 10. Table: sie_reasoning_step

### 10.1 Purpose

Stores explicitly recorded reasoning components.

### 10.2 Column Definition

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary key |
| entry_id | UUID | FK to sie_entry.id |
| step_no | INTEGER | Positive |
| statement | TEXT | NOT NULL |
| basis | TEXT | Nullable |
| assumption_refs | JSONB | Array |
| evidence_refs | JSONB | Array |
| created_at | TIMESTAMPTZ | NOT NULL |

### 10.3 Constraints

```sql
UNIQUE (entry_id, step_no)

CHECK (step_no >= 1)
```

The step statement MUST be nonempty.

### 10.4 Reference Integrity

Every assumption reference MUST resolve
within the same entry.

Every evidence reference MUST resolve
within the same entry.

Because these references are stored as JSONB,
ordinary foreign keys do not enforce them.

The transactional validation layer
or database triggers MUST enforce
their referential integrity.

### 10.5 Partial Reuse

A reasoning component is identified by:

```text
entry_id + step_no
```

Its public representation is:

```text
record_id + step_no
```

Partial reuse MUST NOT depend on
step numbering alone for authorization.

### 10.6 Content Protection

Reasoning steps belonging to finalized entries
MUST remain immutable.

---

## 11. Table: sie_evidence

### 11.1 Purpose

Stores evidence embedded within
a reasoning asset version.

### 11.2 Column Definition

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary key |
| entry_id | UUID | FK to sie_entry.id |
| evidence_id | TEXT | NOT NULL |
| level | evidence_level | NOT NULL |
| relation | evidence_relation | NOT NULL |
| description | TEXT | NOT NULL |
| source_ref | TEXT | Nullable |
| locator | TEXT | Nullable |
| created_at | TIMESTAMPTZ | NOT NULL |

### 11.3 Local Identity

```sql
UNIQUE (entry_id, evidence_id)
```

### 11.4 Source Integrity

When source_ref is present, it MUST identify
a source belonging to the same entry.

The reference implementation uses:

```sql
FOREIGN KEY (entry_id, source_ref)
REFERENCES sie_source (entry_id, source_id)
ON DELETE RESTRICT
```

A nullable source reference does not eliminate
the evidence provenance requirements.

### 11.5 Evidence Classification

Evidence level describes evidence characteristics.

It MUST NOT automatically be converted
into Evidence Quality (EV).

EV is determined by the applicable
verification profile.

### 11.6 Contradicting Evidence

Contradicting evidence MUST remain distinguishable
from supporting evidence.

It MUST NOT be silently removed
to improve aggregate evaluation scores.

### 11.7 Embedded and External Evidence

Embedded evidence is part of versioned content.

Additional evidence observations MAY be recorded
through validation events.

If new evidence changes the substantive basis
of finalized reasoning, a new asset version
MUST be created.

---

## 12. Table: sie_source

### 12.1 Purpose

Preserves source and provenance records
associated with reasoning assets.

### 12.2 Column Definition

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary key |
| entry_id | UUID | FK to sie_entry.id |
| source_id | TEXT | NOT NULL |
| title | TEXT | NOT NULL |
| source_type | source_type | NOT NULL |
| uri | TEXT | Nullable |
| metadata | JSONB | Optional |
| created_at | TIMESTAMPTZ | NOT NULL |

### 12.3 Constraints

```sql
UNIQUE (entry_id, source_id)
```

### 12.4 Source Metadata

Optional metadata MAY include:

- Author
- Publisher
- Publication date
- Document version
- Dataset identifier
- Model identifier
- Model version
- Human contribution
- Retrieval date
- License declaration

Unknown metadata MUST NOT be fabricated.

### 12.5 Provenance Boundary

A source record does not establish
legal ownership or scientific reliability.

### 12.6 Content Protection

Embedded source records belonging to
finalized entries MUST remain protected.

Additional observation provenance MAY be
recorded within validation events.

---

## 13. Table: sie_entry_link

### 13.1 Purpose

Represents relationships between
specific reasoning asset versions.

### 13.2 Column Definition

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary key |
| source_entry_id | UUID | FK to sie_entry.id |
| target_entry_id | UUID | FK to sie_entry.id |
| relation | relation_type | NOT NULL |
| description | TEXT | Nullable |
| created_at | TIMESTAMPTZ | NOT NULL |

### 13.3 Relationship Constraints

```sql
CHECK (
    source_entry_id <> target_entry_id
)

UNIQUE (
    source_entry_id,
    target_entry_id,
    relation
)
```

### 13.4 Relationship Semantics

| Relation | Interpretation |
|---|---|
| supports | Provides support |
| contradicts | Provides counterargument |
| extends | Expands the target reasoning |
| depends_on | Requires target applicability |
| derived_from | Records structural origin |

### 13.5 Direction

A relationship is directed from
source_entry_id to target_entry_id.

For example:

```text
A depends_on B
```

means A requires B for its declared reasoning.

### 13.6 Graph Cycle Requirements

The combined graph containing:

- depends_on
- derived_from

MUST NOT contain prohibited cycles.

Cycle detection MUST consider both
existing edges and proposed new edges.

Support and contradiction relationships
MAY contain reciprocal references.

### 13.7 Concurrent Graph Updates

Cycle detection MUST remain correct
under concurrent relationship insertion.

An application MUST NOT rely solely
on an unlocked pre-insertion graph check.

The reference implementation MAY serialize
dependency graph writes using a transaction-level
advisory lock or an equivalent mechanism.

All authorized graph writers MUST participate
in the same concurrency control protocol.

### 13.8 Finalized Relationships

Outgoing relationships belonging to a finalized
entry are protected reasoning content.

New external support or contradiction observations
MAY be recorded through validation events.

Other assets MAY establish new incoming links
to finalized entries without modifying
the target's reasoning content.

### 13.9 Dependency Invalidation

An invalidated mandatory dependency MUST trigger
reevaluation of affected dependent entries.

Dependency traversal MUST use a bounded
or cycle-safe traversal strategy.

---

## 14. Table: sie_tag

### 14.1 Purpose

Provides reusable classification vocabulary.

### 14.2 Column Definition

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary key |
| name | TEXT | NOT NULL, UNIQUE |
| description | TEXT | Nullable |
| created_at | TIMESTAMPTZ | NOT NULL |

### 14.3 Tag Semantics

Tags MAY describe:

- Research domains
- Reasoning methods
- Technical concepts
- Application categories
- Research themes

Example:

```text
reasoning-metabolism
verification-gate
resource-accounting
structural-dna
distributed-ai
```

### 14.4 Normalization

Tag names SHOULD use a consistent
normalization policy.

The initial reference implementation SHOULD
trim surrounding whitespace and use lowercase
for applicable Latin-script tags.

Multilingual tag identifiers MUST remain
representable.

Tags MUST NOT determine verification status.

---

## 15. Table: sie_entry_tag

### 15.1 Purpose

Provides many-to-many relationships
between entries and tags.

### 15.2 Column Definition

| Column | Type | Constraint |
|---|---|---|
| entry_id | UUID | FK to sie_entry.id |
| tag_id | UUID | FK to sie_tag.id |
| created_at | TIMESTAMPTZ | NOT NULL |

### 15.3 Primary Key

```sql
PRIMARY KEY (
    entry_id,
    tag_id
)
```

Duplicate tag assignments are prohibited.

### 15.4 Operational Classification

Tag assignment is administrative metadata.

Authorized tag modifications MAY occur
without creating a new reasoning version.

Administrative classification MUST NOT
alter verification or reuse eligibility.

---

## 16. Table: sie_usage

### 16.1 Purpose

Preserves reuse decisions, observed outcomes,
and available resource measurements.

Each row represents one completed observation
of a reuse attempt.

### 16.2 Column Definition

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary key / event identifier |
| entry_id | UUID | FK to sie_entry.id |
| context_id | TEXT | NOT NULL |
| actor | TEXT | NOT NULL |
| reuse_mode | reuse_mode | NOT NULL |
| reuse_type | reuse_type | NOT NULL |
| outcome | reuse_outcome | NOT NULL |
| component_refs | JSONB | Array |
| decision_reason | TEXT | NOT NULL |
| certificate_ref | TEXT | Nullable |
| policy_id | TEXT | NOT NULL |
| policy_version | TEXT | NOT NULL |
| decision_state_revision | BIGINT | NOT NULL |
| baseline_cost | NUMERIC | Nullable |
| actual_cost | NUMERIC | Nullable |
| cost_unit | TEXT | Conditional |
| measurement_type | measurement_type | Conditional |
| accounting_context | JSONB | Conditional |
| metadata | JSONB | Optional |
| decided_at | TIMESTAMPTZ | NOT NULL |
| occurred_at | TIMESTAMPTZ | NOT NULL |
| recorded_at | TIMESTAMPTZ | NOT NULL |

### 16.3 Reuse Modes

| Mode | Meaning |
|---|---|
| normal | Reuse under normal activation policy |
| evaluation | Controlled experimental reuse |

Controlled evaluation observations MUST remain
distinguishable from normal reuse observations.

### 16.4 Reuse Types

| Type | Meaning |
|---|---|
| full | Entire declared reasoning structure reused |
| partial | Explicit components reused |
| rejected | Reuse not authorized or not performed |

### 16.5 Rejected Reuse

A rejected reuse observation MUST NOT
have a successful reuse outcome.

The reference representation uses:

```text
reuse_type = rejected
outcome = unknown
```

A rejection is a decision outcome.

It is not an observed failure of
the reasoning itself.

Rejected requests MUST be excluded
from Usage Reliability calculations.

### 16.6 Partial Reuse

Partial reuse MUST identify the reused components.

Example:

```json
[
  {
    "step_no": 1
  },
  {
    "step_no": 3
  }
]
```

The parent entry_id identifies the exact
reasoning version containing these steps.

Component references MUST resolve
within that entry.

### 16.7 Certificate Association

A completed normal reuse observation MUST
reference the certificate or verification
decision used to authorize the reuse.

The reference MUST resolve to a validation event
belonging to the same entry.

Its policy and context scope MUST be compatible
with the recorded reuse decision.

A later certificate MUST NOT be substituted
for the original decision reference.

### 16.8 Resource Constraints

```sql
CHECK (
    baseline_cost IS NULL
    OR baseline_cost >= 0
)

CHECK (
    actual_cost IS NULL
    OR actual_cost >= 0
)
```

Whenever either cost is present:

- cost_unit MUST be present.
- measurement_type MUST be present.
- accounting_context MUST be present.

The accounting context SHOULD identify:

- Measurement method
- Task boundary
- Baseline method
- Quality comparison conditions
- Included resource costs
- Observation period

A single measurement type applies to both
cost values in the initial reference model.

Incompatible measurements MUST NOT be paired.

### 16.9 Resource Difference

The resource difference is derived as:

```sql
CASE
    WHEN baseline_cost IS NOT NULL
     AND actual_cost IS NOT NULL
    THEN baseline_cost - actual_cost
    ELSE NULL
END
```

A negative resource difference is valid.

It represents additional resource expenditure.

### 16.10 Observation Integrity

Usage observations are historical events.

They MUST NOT be reassigned
to newer reasoning versions.

Retries MUST reuse the same event identifier
when they represent the same observation.

Distinct observations MUST receive
distinct event identifiers.

---

## 17. Table: sie_validation_event

### 17.1 Purpose

Preserves verification observations,
evaluation results, and certificate snapshots.

This table is the primary persistence
foundation of VGS.

### 17.2 Column Definition

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary key / event identifier |
| entry_id | UUID | FK to sie_entry.id |
| event_type | validation_event_type | NOT NULL |
| context_id | TEXT | NOT NULL |
| actor | TEXT | NOT NULL |
| evaluation_profile | TEXT | NOT NULL |
| policy_id | TEXT | NOT NULL |
| policy_version | TEXT | NOT NULL |
| formula_profile | TEXT | Nullable |
| result | TEXT | NOT NULL |
| valid_trials | BIGINT | Nullable |
| successful_trials | BIGINT | Nullable |
| critical_falsification | BOOLEAN | Nullable |
| evidence_level | evidence_level | Nullable |
| evidence_quality | NUMERIC | Nullable |
| context_compatibility | NUMERIC | Nullable |
| resource_cost | NUMERIC | Nullable |
| cost_unit | TEXT | Conditional |
| measurement_type | measurement_type | Conditional |
| certificate_id | TEXT | Nullable, UNIQUE |
| certificate | JSONB | Nullable |
| payload | JSONB | NOT NULL |
| provenance | JSONB | NOT NULL |
| occurred_at | TIMESTAMPTZ | NOT NULL |
| recorded_at | TIMESTAMPTZ | NOT NULL |

### 17.3 Event Categories

| Event | Responsibility |
|---|---|
| structural_validation | Structural integrity observation |
| reproduction | Reproduction trial observation |
| falsification | Counterexample or challenge observation |
| evidence_review | Evidence assessment |
| applicability_review | Context and assumption assessment |
| verification_decision | Evaluation decision and certificate |

### 17.4 Result Domain

The reference result domain is:

```text
pass
fail
unknown
error
```

Event-specific interpretation MUST follow
the applicable validation event specification.

An evaluation process error MUST NOT
automatically establish reasoning invalidity.

### 17.5 Trial Constraints

```sql
CHECK (
    valid_trials IS NULL
    OR valid_trials >= 0
)

CHECK (
    successful_trials IS NULL
    OR successful_trials >= 0
)

CHECK (
    (valid_trials IS NULL
     AND successful_trials IS NULL)
    OR
    (valid_trials IS NOT NULL
     AND successful_trials IS NOT NULL
     AND successful_trials <= valid_trials)
)
```

Trial counters MUST be interpreted
according to event_type.

For reproduction:

```text
successful_trials = successful reproductions
```

For falsification:

```text
successful_trials = survived valid challenges
```

Events MUST NOT aggregate unrelated
trial categories.

### 17.6 Score Constraints

Evidence quality and context compatibility
MUST remain between 0 and 1 when known.

Unknown values MUST remain NULL.

### 17.7 Critical Falsification

A confirmed critical falsification MUST
identify its affected applicability scope
within the event payload.

The initial interpretation is:

```text
true  = confirmed critical falsification
false = no critical falsification identified
        within the evaluated scope
NULL  = unknown or not evaluated
```

False MUST NOT be interpreted as proof
that undiscovered counterexamples do not exist.

### 17.8 Certificate Storage

Verification certificates are stored as JSONB
within verification_decision events.

A separate certificate table is not required.

When a certificate is present:

- certificate_id MUST be present.
- event_type MUST be verification_decision.
- The JSON certificate identifier MUST match certificate_id.
- The certificate MUST reference the same entry.
- The certificate asset version MUST match sie_entry.version.
- The certificate policy and context MUST match the event.
- The certificate MUST satisfy its applicable schema.

The certificate identifier MUST be unique.

### 17.9 Certificate Immutability

An issued certificate MUST NOT be overwritten.

A later verification produces a new event
and a new certificate identifier.

Historical certificates MAY become superseded,
restricted, or invalid for current reuse.

Their original contents MUST remain preserved.

### 17.10 Observation Payload

The event payload MAY include:

- Assumption assessment results
- Challenge conditions
- Trial identifiers
- Trial exclusion criteria
- Evaluation scope
- Evidence references
- Evidence observations
- Evaluator independence information
- Model and system versions
- Evaluation limitations
- Accounting context

Payload structure MUST be validated
according to the event type.

### 17.11 Resource Accounting

Verification resource observations
MUST use nonnegative values.

A resource cost requires a declared unit,
measurement type, and accounting boundary.

Verification cost observations MAY later
be exported to RRAP.

Such export MUST NOT imply verified
RRAP interoperability without integration tests.

---

## 18. Table: sie_metabolism_event

### 18.1 Purpose

Preserves operational state transitions,
reevaluation requirements, and scoped restrictions.

This table provides the historical foundation
of reasoning metabolism.

### 18.2 Column Definition

| Column | Type | Constraint |
|---|---|---|
| id | UUID | Primary key / event identifier |
| entry_id | UUID | FK to sie_entry.id |
| event_type | metabolism_event_type | NOT NULL |
| context_id | TEXT | Nullable |
| previous_validation_status | validation_status | NOT NULL |
| new_validation_status | validation_status | NOT NULL |
| previous_metabolic_status | metabolic_status | NOT NULL |
| new_metabolic_status | metabolic_status | NOT NULL |
| previous_state_revision | BIGINT | NOT NULL |
| new_state_revision | BIGINT | NOT NULL |
| trigger | TEXT | NOT NULL |
| reason | TEXT | NOT NULL |
| policy_id | TEXT | NOT NULL |
| policy_version | TEXT | NOT NULL |
| actor | TEXT | NOT NULL |
| validation_event_ref | UUID | Nullable |
| previous_metadata | JSONB | Optional |
| new_metadata | JSONB | Optional |
| payload | JSONB | NOT NULL |
| occurred_at | TIMESTAMPTZ | NOT NULL |
| recorded_at | TIMESTAMPTZ | NOT NULL |

### 18.3 State Transition History

Every operational transition MUST preserve:

- Previous validation status
- New validation status
- Previous metabolic status
- New metabolic status
- Previous state revision
- New state revision
- Transition reason
- Trigger
- Applied policy
- Responsible actor
- Event time

An event MAY change operational metadata
without changing either status.

### 18.4 State Revision

Operational events are ordered by state_revision.

For every committed operational event:

```sql
CHECK (
    new_state_revision = previous_state_revision + 1
)
```

The following uniqueness constraint applies:

```sql
UNIQUE (
    entry_id,
    new_state_revision
)
```

This prevents multiple committed transitions
from claiming the same operational revision.

### 18.5 Validation Event Reference

A referenced validation event MUST belong
to the same reasoning entry.

The database SHOULD enforce this through
a composite foreign key.

A transition MUST NOT reference verification
of an unrelated asset version.

### 18.6 Scope

A NULL context_id represents an asset-wide
operational event.

A non-null context_id identifies
a context-scoped event.

Broader applicability restrictions MAY be
expressed within the event payload.

Context-specific restrictions MUST NOT be
interpreted automatically as universal invalidation.

### 18.7 Restriction Payload

The reference restriction payload supports:

```json
{
  "restriction_action": "block",
  "restriction_id": "RST-0001",
  "scope": {
    "context_id": "CTX-001"
  },
  "component_refs": [],
  "reason": "Confirmed mandatory assumption mismatch"
}
```

Restriction actions MAY include:

```text
block
release
none
```

A release MUST explicitly identify
the restriction being resolved.

A later successful evaluation MUST NOT
silently remove unrelated restrictions.

A restriction release does not independently
authorize normal reuse.

### 18.8 Permission Changes

Permission changes MUST preserve the affected
previous and new permission declarations.

Withdrawal of permission MUST invalidate
affected future reuse authorization.

### 18.9 Review Changes

Changes to mandatory review requirements
MUST preserve relevant previous and new metadata.

Review scheduling changes MUST NOT erase
previous verification history.

### 18.10 Atomicity

The operational projection in sie_entry
and the corresponding metabolism event
MUST be committed atomically.

A failed transaction MUST leave neither
a partial state change nor an orphaned event.

---

## 19. JSON-to-Database Mapping

The JSON Reasoning Object is the logical
interchange representation.

The database stores its components across
multiple relational tables.

| JSON Path | Persistence Location |
|---|---|
| record_id | sie_entry.id |
| asset_id | sie_entry.asset_id |
| version | sie_entry.version |
| type | sie_entry.type |
| title | sie_entry.title |
| summary | sie_entry.summary |
| problem_statement | sie_entry.problem_statement |
| conclusion | sie_entry.conclusion |
| structural_dna.input | sie_entry.structural_input |
| structural_dna.process | sie_entry.structural_process |
| structural_dna.output | sie_entry.structural_output |
| structural_dna.assumptions | sie_assumption |
| structural_dna.failure_conditions | sie_entry.failure_conditions |
| reasoning_steps | sie_reasoning_step |
| evidence | sie_evidence |
| confidence | sie_entry.confidence |
| applicability | sie_entry.applicability |
| invalidation_conditions | sie_entry.invalidation_conditions |
| provenance.creator | sie_entry.creator |
| provenance.source_type | sie_entry.source_type |
| provenance.created_at | sie_entry.origin_created_at |
| provenance.sources | sie_source |
| relationships | sie_entry_link |
| tags | sie_tag / sie_entry_tag |
| permissions | sie_entry.permissions |
| validation_status | sie_entry.validation_status |
| metabolic_status | sie_entry.metabolic_status |
| review.review_required | sie_entry.review_required |
| review.last_verified_at | sie_entry.last_verified_at |
| review.review_due_at | sie_entry.review_due_at |
| verification_certificate_refs | sie_validation_event |
| created_at | sie_entry.created_at |
| updated_at | sie_entry.updated_at |

Internal database identifiers belonging to
child rows MUST NOT replace their public
local identifiers during export.

The exported object MUST preserve the
semantics of its original representation.

---

## 20. Asset Versioning

### 20.1 Logical Identity

Multiple entries MAY share one asset_id.

Example:

```text
asset_id: A

Entry R1
    version: 1

Entry R2
    version: 2

Entry R3
    version: 3
```

### 20.2 Version Uniqueness

```sql
UNIQUE (asset_id, version)
```

### 20.3 Version Allocation

A new version SHOULD receive the next
available positive version number.

Version allocation MUST remain safe
under concurrent creation.

The implementation MAY use:

- Transaction-level locking by asset identity
- Serializable transactions with retries
- Unique-constraint conflict detection and retries

Unprotected MAX(version) + 1 allocation
MUST NOT be assumed concurrency-safe.

### 20.4 Revision Transaction

Creating a new asset version requires:

1. Allocate a new record identifier.
2. Preserve the logical asset identifier.
3. Allocate a unique version number.
4. Insert the new draft entry.
5. Insert its structural components.
6. Record relevant derivation relationships.
7. Initialize operational status.
8. Validate the transaction.
9. Commit.

The original entry MUST remain unchanged.

### 20.5 Verification Independence

A new version MUST NOT inherit
verified or active status automatically.

Previous verification certificates remain
associated with their original entries.

### 20.6 Latest and Eligible Versions

The numerically latest version is not
necessarily the most useful version.

RAS MUST distinguish:

- Latest registered version
- Latest finalized version
- Latest verified version
- Currently eligible version

Version selection for reuse MUST consider
the requested context and applicable policy.

---

## 21. Content Finalization

### 21.1 Finalization Boundary

A reasoning entry becomes finalized upon
its first successful admission as a candidate.

Before finalization, draft content MAY
be edited through authorized transactions.

### 21.2 Candidate Requirements

Candidate admission MUST establish:

- Complete Structural DNA
- Nonempty problem statement
- Nonempty conclusion
- At least one reasoning step
- Valid local references
- Valid structural relationships
- Declared applicability
- Declared invalidation conditions
- Required provenance

An empty evidence collection MAY be
permitted for candidate admission.

It does not satisfy verification requirements.

### 21.3 Atomic Finalization

Candidate admission MUST atomically:

1. Validate the complete reasoning object.
2. Validate child records and graph references.
3. Set finalized_at.
4. Set validation_status to candidate.
5. Record the corresponding operational event.
6. Advance state_revision.

### 21.4 Parent and Child Protection

Content protection MUST cover both
the entry and its content-bearing child tables.

Protected child tables include:

```text
sie_assumption
sie_reasoning_step
sie_evidence
sie_source
sie_entry_link
```

For finalized entries, unauthorized INSERT,
UPDATE, and DELETE operations affecting
their protected content MUST be rejected.

Tag assignments and observation events
are not protected reasoning content.

### 21.5 Concurrent Finalization

Child-content modifications and finalization
MUST coordinate through the same parent-entry lock
or an equivalent transactional mechanism.

Otherwise, concurrent changes could bypass
the intended finalization boundary.

---

## 22. Verification Persistence

### 22.1 Structural Validation

Structural validity is evaluated against
the complete reasoning object.

Individual database constraints do not establish
complete structural validity.

### 22.2 Verification Requirements

A verified entry MUST have:

- A finalized reasoning structure
- Supporting verification observations
- Sufficient applicable evidence
- A successful verification decision
- A declared evaluation policy
- A traceable verification certificate

An empty evidence history MUST NOT
satisfy verification requirements.

External evidence observations MAY supplement
embedded evidence when permitted by the profile.

### 22.3 Dynamic Scores

The following metrics are derived values:

```text
RS
FR
EV
UR
VQS
CVS
```

They MUST NOT be treated as immutable
reasoning content.

### 22.4 Observation Aggregation

Only compatible observations MAY be aggregated.

Compatibility includes:

- Same asset version
- Relevant context
- Compatible evaluation profile
- Compatible trial definitions
- Compatible evaluation period
- Compatible observation mode
- Appropriate independence policy

Duplicate observations MUST NOT
inflate trial or success counts.

### 22.5 Certificate Snapshots

Certificates preserve evaluation results
at a recorded time.

Historical certificate scores MUST remain
unchanged even when new observations arrive.

Current scores MAY differ from
historical certificate scores.

### 22.6 Bootstrap Evaluation

Bootstrap scores MUST identify
their distinct formula profile.

They MUST NOT be stored or exposed
as standard VQS.

Bootstrap decisions MAY permit controlled
evaluation reuse under explicit policy.

They MUST NOT authorize unrestricted
normal reuse.

---

## 23. Context-Specific Validity

### 23.1 Operational Projection

The status fields in sie_entry represent
an asset-level operational summary.

An active status does not establish
eligibility for every context.

### 23.2 Context Evidence

Context-dependent evaluations are stored in:

```text
sie_validation_event.context_id
```

Their scope and assumptions are preserved
within the associated payload or certificate.

### 23.3 Context Restrictions

Context-specific restrictions are stored in:

```text
sie_metabolism_event
```

The initial MVP does not require
a separate context registry table.

Context identifiers are opaque identifiers
whose meaning and scope MUST be preserved
by the application and evaluation records.

An identifier MUST NOT silently acquire
a different meaning over time.

### 23.4 Effective Eligibility

Normal reuse requires all applicable conditions:

```text
Asset is verified
AND
Asset is active
AND
Current certificate is applicable
AND
Required assumptions hold
AND
Required dependencies remain applicable
AND
Reuse permission is granted
AND
Mandatory review is not pending
AND
No applicable restriction remains active
AND
Required numerical criteria are satisfied
```

The entry status alone is insufficient.

### 23.5 Restriction Resolution

Applicable restrictions MUST be evaluated
against the requested context and components.

An unresolved scope comparison MUST block
normal reuse when the restriction could apply.

The MVP MUST NOT claim automatic semantic
understanding of arbitrary context descriptions.

---

## 24. Lifecycle Persistence

### 24.1 Dual-State Model

The persistence layer MUST maintain:

```text
validation_status
metabolic_status
```

as separate operational fields.

### 24.2 Review Metadata

The following fields support review scheduling:

```text
review_required
last_verified_at
review_due_at
```

When both timestamps are present:

```sql
CHECK (
    review_due_at IS NULL
    OR (
        last_verified_at IS NOT NULL
        AND review_due_at >= last_verified_at
    )
)
```

A verified entry MUST have a corresponding
successful verification history.

### 24.3 Metabolic Selection

Metabolic selection MAY restrict,
archive, or invalidate an asset.

Selection MUST NOT erase the original
reasoning content.

### 24.4 Inactivity

Inactivity is a maintenance observation.

It does not independently establish
reasoning invalidity.

### 24.5 Reactivation

Restricted or archived assets MAY
undergo reactivation review.

Reactivation requires an applicable
new evaluation decision.

Direct obsolete-to-active transitions
are prohibited.

If reactivation requires substantive
reasoning changes, a new version MUST be created.

Detailed transition rules are defined in:

`lifecycle-protocol.md`

---

## 25. Transaction Architecture

### 25.1 Transaction Categories

The reference implementation defines
the following logical transactions.

| Transaction | Purpose |
|---|---|
| TX-01 | Draft registration |
| TX-02 | Candidate finalization |
| TX-03 | Asset version creation |
| TX-04 | Validation observation registration |
| TX-05 | Verification decision |
| TX-06 | Activation decision |
| TX-07 | Reuse decision and observation |
| TX-08 | Metabolic transition |
| TX-09 | Permission modification |
| TX-10 | Dependency invalidation |
| TX-11 | Reactivation |

### 25.2 Atomic State Update

An operational update MUST include:

1. Lock or otherwise protect the current entry.
2. Read the current state_revision.
3. Validate the requested operation.
4. Evaluate relevant restrictions.
5. Validate the state transition.
6. Insert the corresponding metabolism event.
7. Update the operational projection.
8. Increment state_revision.
9. Commit.

Any failure MUST roll back
the complete operation.

### 25.3 Optimistic Conflict Detection

The reference implementation MAY use:

```sql
UPDATE sie_entry
SET
    metabolic_status = :new_status,
    state_revision = state_revision + 1,
    updated_at = CURRENT_TIMESTAMP
WHERE id = :entry_id
  AND state_revision = :expected_revision;
```

The named parameters above represent
application-level bound parameters.

If the expected row is not updated,
the operation MUST treat the result as
a missing record or concurrency conflict.

A conflict MUST NOT be resolved by blindly
overwriting the newer operational state.

### 25.4 Verification Decision Transaction

A verification decision affecting
entry status MUST atomically preserve:

- Validation event
- Certificate snapshot
- Operational transition event
- Updated entry projection

A certificate record alone MUST NOT
silently activate the asset.

### 25.5 Critical Invalidation Transaction

Registration of a confirmed critical falsification
MUST atomically establish its applicable restriction.

The operation MUST ensure that subsequent
normal reuse checks observe the restriction.

Dependency propagation MAY be processed
separately, provided eligibility checks
continue to inspect required dependencies.

### 25.6 Reuse Decision Freshness

The implementation MUST check eligibility
at the reuse authorization boundary.

The decision MUST preserve the observed
state_revision and applicable certificate.

Long-running reuse operations SHOULD
recheck eligibility before consequential use
or result publication.

A decision snapshot does not guarantee
that future invalidation cannot occur.

External execution MUST NOT be described
as transactionally reversible merely because
its database record can be rolled back.

### 25.7 Event Idempotency

Event insertion MUST distinguish:

- A new observation
- A retry of the same observation
- A conflicting duplicate identifier

Identical retries MAY be deduplicated.

Conflicting duplicate event identifiers
MUST be rejected.

---

## 26. Index Architecture

The reference implementation defines
indexes for common access patterns.

### 26.1 Entry Indexes

Recommended indexed fields:

```text
asset_id, version
type
validation_status
metabolic_status
review_due_at
created_at
search_vector
```

The unique asset-version constraint already
provides an index for that identity pair.

Redundant indexes SHOULD be avoided.

### 26.2 Child Record Indexes

```text
sie_assumption.entry_id
sie_reasoning_step.entry_id
sie_evidence.entry_id
sie_source.entry_id
```

Existing composite unique indexes MAY
satisfy entry-based lookup requirements.

### 26.3 Relationship Indexes

```text
source_entry_id, relation
target_entry_id, relation
```

Reverse relationship traversal is required
for dependency invalidation analysis.

### 26.4 Usage Indexes

```text
entry_id, occurred_at
context_id, occurred_at
reuse_mode, reuse_type
```

### 26.5 Validation Indexes

```text
entry_id, occurred_at
entry_id, context_id, event_type
certificate_id
```

### 26.6 Metabolism Indexes

```text
entry_id, new_state_revision
entry_id, context_id
event_type, occurred_at
```

### 26.7 Review Queue Index

A partial index MAY prioritize assets
requiring review.

Conceptual SQL:

```sql
CREATE INDEX idx_entry_review_queue
ON sie_entry (review_due_at)
WHERE review_required = TRUE;
```

### 26.8 Search Vector Index

The reference full-text index uses GIN.

```sql
CREATE INDEX idx_entry_search_vector
ON sie_entry
USING GIN (search_vector);
```

Index definitions and optimization details
are implemented in:

`../sql/indexes.sql`

---

## 27. Search Vector Maintenance

### 27.1 Searchable Content

The initial search vector MAY include:

- Title
- Summary
- Problem statement
- Conclusion

### 27.2 Automatic Maintenance

Search vectors MUST be regenerated
when their source fields change.

The reference implementation MAY use
a stored generated column or a trigger.

Example expression:

```sql
to_tsvector(
    'simple',
    coalesce(title, '') || ' ' ||
    coalesce(summary, '') || ' ' ||
    coalesce(problem_statement, '') || ' ' ||
    coalesce(conclusion, '')
)
```

### 27.3 Multilingual Search

The MVP supports:

- Basic full-text search
- Title search
- Tag search
- Partial text matching

Japanese retrieval SHOULD combine
partial matching and tag-based classification.

The simple text-search configuration
does not provide complete Japanese
morphological analysis.

### 27.4 Optional Extensions

Future implementations MAY introduce:

- pg_trgm
- Language-specific tokenization
- Multilingual search indexes
- Semantic retrieval
- Vector representations

These extensions are not mandatory
for RAS v0.1.

### 27.5 Search Eligibility Boundary

Search results MUST NOT be interpreted
as authorization to reuse reasoning.

---

## 28. Reference Views

Views provide read-oriented projections
without introducing additional core tables.

### 28.1 v_latest_entry

Purpose:

Return the highest registered version
of each logical asset.

This view does not establish eligibility.

### 28.2 v_active_entry

Purpose:

Return entries whose operational projection
indicates verified and active status.

The view represents activation candidates.

Context-specific checks remain mandatory.

### 28.3 v_review_queue

Purpose:

Return entries requiring scheduled
or mandatory reevaluation.

### 28.4 v_usage_summary

Purpose:

Aggregate compatible reuse observations.

Recommended grouping dimensions:

- entry_id
- context_id
- reuse_mode
- observation period

Rejected requests and unknown outcomes
MUST remain separately identifiable.

### 28.5 v_resource_savings

Purpose:

Expose compatible resource differences.

Grouping MUST preserve:

- Resource unit
- Measurement type
- Accounting boundary
- Observation period

### 28.6 v_verification_history

Purpose:

Expose recorded verification decisions
and certificate snapshots.

### 28.7 v_metabolism_history

Purpose:

Expose operational event history
ordered by state_revision.

### 28.8 v_dependency_graph

Purpose:

Expose dependency and derivation edges
for graph validation and traversal.

### 28.9 View Authority

Views MUST NOT replace mandatory
VGS eligibility decisions.

The reference views are implemented in:

`../sql/views.sql`

---

## 29. Resource Accounting Model

### 29.1 Usage Reliability

Usage Reliability is derived from
valid observed outcomes.

```text
UR = successful_usage /
     (successful_usage + failed_usage)
```

The denominator MUST exclude:

- Rejected reuse requests
- Unknown outcomes
- Duplicate observations
- Incompatible observation populations

Evaluation reuse observations MUST NOT
be combined silently with normal reuse.

The applicable profile MUST declare which
observation modes contribute to UR.

This policy MAY include controlled evaluation
outcomes to support initial activation.

### 29.2 Resource Difference

```text
Resource Difference =
    baseline_cost - actual_cost
```

Unknown cost values produce
an unknown resource difference.

### 29.3 Net Resource Benefit

```text
NRB =
    Sum of comparable reuse savings
    - Registration cost
    - Maintenance cost
```

Verification costs MAY be obtained from
validation events.

Registration and other maintenance costs
not represented by the core tables require
an external accounting source or explicit
additional accounting records.

Incomplete accounting MUST NOT be presented
as complete net resource benefit.

### 29.4 Accounting Boundary

Resource comparisons MUST preserve:

- Unit compatibility
- Measurement compatibility
- Task comparability
- Quality comparison conditions
- Observation period
- Included and excluded costs

### 29.5 Measurement Separation

Measured, estimated, and simulated
observations MUST remain distinguishable.

Simulation outputs MUST NOT be presented
as empirical resource savings.

---

## 30. Policy Registry Integration

RAS uses external machine-readable registries
for evaluation policy definitions.

```text
registry/
├── verification-policies.json
├── formula-profiles.json
└── evidence-profiles.json
```

The initial MVP does not require
dedicated policy registry tables.

### 30.1 Policy Identity

Every policy-dependent decision MUST preserve:

- Policy identifier
- Policy version
- Evaluation profile
- Applicable formula profile

### 30.2 Registry Immutability

An existing policy version MUST NOT
be silently redefined.

Historical policy definitions MUST remain
available through versioned registry files
or equivalent immutable snapshots.

### 30.3 Reference Validation

Policy references MUST be checked
by the validated application layer.

Ordinary database foreign keys do not
validate external JSON registry references.

Unknown or unresolved mandatory policy references
MUST block normal activation.

### 30.4 Formula Preservation

Historical certificates MUST identify
the formula used to derive their scores.

Formula changes MUST produce
new formula profiles or versions.

---

## 31. Constraint Enforcement Architecture

RAS distinguishes multiple enforcement layers.

| Requirement | Enforcement Layer |
|---|---|
| Primary keys | PostgreSQL |
| Unique asset-version combination | PostgreSQL |
| Foreign keys | PostgreSQL |
| Numerical ranges | PostgreSQL |
| Nonempty mandatory text | PostgreSQL / validator |
| Unique local identifiers | PostgreSQL |
| Unique step numbers | PostgreSQL |
| Self-link prevention | PostgreSQL |
| Duplicate link prevention | PostgreSQL |
| Same-entry source reference | PostgreSQL |
| JSONB shape | PostgreSQL / JSON Schema |
| Local JSON reference integrity | Trigger / transactional validator |
| Candidate completeness | Transactional validator |
| Finalized content protection | Database triggers |
| Dependency cycle detection | Serialized graph validation |
| Verification sufficiency | VGS / transactional validator |
| Context compatibility | VGS |
| Certificate consistency | Trigger / transactional validator |
| Lifecycle transition validity | Transactional validator |
| Operational event consistency | Transactional enforcement |
| Permission enforcement | Authorized application layer |
| Policy registry integrity | Application validator |
| Resource comparability | Accounting validator |
| Semantic reasoning quality | Declared evaluation procedure |

Application-level requirements MUST NOT be
described as database-enforced guarantees.

---

## 32. Append-Only Observation Policy

The following tables are historical
observation tables:

```text
sie_usage
sie_validation_event
sie_metabolism_event
```

Ordinary application operations MUST NOT
modify or delete committed historical events.

### 32.1 Correction Records

Corrections SHOULD be represented
as new events identifying:

- The corrected event
- The correction reason
- The responsible actor
- The corrected observation
- The correction time

The reference metadata or payload
MAY preserve correction references.

A correction MUST NOT cause the original
and corrected observations to be counted
as independent results.

When correction semantics cannot be resolved,
affected aggregate scores MUST be treated
as requiring reevaluation.

### 32.2 Historical Integrity

Observation records MUST preserve
their original asset version references.

### 32.3 Administrative Exceptions

Privacy, legal, and security obligations
MAY require controlled administrative removal.

Such operations are not ordinary
reasoning metabolism.

They require separately authorized
procedures outside the standard MVP workflow.

---

## 33. Integrity and Security Boundaries

### 33.1 Database Roles

The reference deployment SHOULD separate:

- Schema administration
- Reasoning content registration
- Operational updates
- Observation registration
- Read-only research access

Unrestricted database write access
MUST NOT be treated as conformance with
authorized operational governance.

### 33.2 Direct Write Restrictions

Direct writes to protected operational fields
SHOULD be restricted to authorized transaction
interfaces or equivalent controlled roles.

Database owners and privileged administrators
may bypass ordinary database protections.

RAS v0.1 does not claim tamper-proof storage
against privileged administrators.

### 33.3 Parameterized Queries

Application queries containing external input
MUST use parameterized database operations.

### 33.4 External Content

Evidence descriptions, source references,
and reasoning content are stored data.

They MUST NOT automatically be executed
as SQL, Python, shell commands,
or agent instructions.

### 33.5 Data Sensitivity

Sensitive reasoning assets require
appropriate registration and access authorization.

Production-grade privacy, authentication,
and multi-tenant isolation are outside
the initial reference implementation scope.

---

## 34. Database Initialization

The planned SQL implementation consists of:

```text
sql/
├── schema.sql
├── constraints.sql
├── indexes.sql
├── views.sql
├── queries.sql
└── seed.sql
```

### 34.1 schema.sql

Defines:

- Required enumerated types
- Eleven core tables
- Primary keys
- Basic column types
- Basic foreign keys
- Basic uniqueness requirements

Table creation MUST respect dependency order.

In particular, sie_source MUST exist
before adding evidence-source foreign keys.

### 34.2 constraints.sql

Defines:

- Additional numerical constraints
- State compatibility constraints
- Cross-record integrity constraints
- Content protection triggers
- Observation protection triggers
- Supporting transactional integrity logic

### 34.3 indexes.sql

Defines retrieval, graph traversal,
and observation indexes.

### 34.4 views.sql

Defines read-oriented projections
and accounting summaries.

### 34.5 queries.sql

Provides parameterized reference
search and analysis queries.

This file is a query catalog.

It is not necessarily executed
as a database installation migration.

### 34.6 seed.sql

Provides synthetic reasoning assets
and example observation records.

Seed data MUST be clearly identifiable
as illustrative or simulated data.

### 34.7 Installation Order

The reference installation sequence is:

```text
1. schema.sql
2. constraints.sql
3. indexes.sql
4. views.sql
5. seed.sql (optional)
```

Synthetic seed data MUST NOT bypass
ordinary verification and transition rules.

---

## 35. Database Migration Policy

Schema changes MUST be introduced
through explicit migrations.

A migration MUST preserve:

- Asset identity
- Record identity
- Version history
- Structural relationships
- Evidence references
- Verification history
- Usage history
- Metabolism history

New fields SHOULD initially support
compatible migration where possible.

Destructive migrations MUST NOT
silently remove historical reasoning.

Changing score formulas does not require
rewriting historical certificate values.

The initial v0.1 MVP does not require
an automated migration framework.

---

## 36. Minimum Database Validation Cases

| Test ID | Scenario | Expected Result |
|---|---|---|
| DB-T001 | Install eleven core tables | Pass |
| DB-T002 | Valid draft registration | Accept |
| DB-T003 | Duplicate primary key | Reject |
| DB-T004 | Duplicate asset-version pair | Reject |
| DB-T005 | Version equals zero | Reject |
| DB-T006 | Confidence below zero | Reject |
| DB-T007 | Confidence above one | Reject |
| DB-T008 | Null confidence | Accept |
| DB-T009 | Duplicate assumption identifier | Reject |
| DB-T010 | Duplicate step number | Reject |
| DB-T011 | Nonpositive step number | Reject |
| DB-T012 | Unresolved assumption reference | Reject finalization |
| DB-T013 | Unresolved evidence reference | Reject finalization |
| DB-T014 | Invalid source reference | Reject |
| DB-T015 | Cross-entry evidence-source reference | Reject |
| DB-T016 | Self-referential relationship | Reject |
| DB-T017 | Duplicate relationship | Reject |
| DB-T018 | Dependency cycle | Reject |
| DB-T019 | Mixed dependency and derivation cycle | Reject |
| DB-T020 | Reciprocal contradiction relationship | Accept |
| DB-T021 | Concurrent graph insertion creating cycle | Reject conflicting insertion |
| DB-T022 | Valid tag assignment | Accept |
| DB-T023 | Duplicate tag assignment | Reject |
| DB-T024 | Candidate without complete structure | Reject |
| DB-T025 | Candidate without empirical evidence | Accept structurally |
| DB-T026 | Verified status without required evidence | Reject |
| DB-T027 | Active status without verification | Reject |
| DB-T028 | Finalized entry content modification | Reject |
| DB-T029 | Finalized assumption modification | Reject |
| DB-T030 | Finalized reasoning step insertion | Reject |
| DB-T031 | Finalized evidence deletion | Reject |
| DB-T032 | New asset version | Accept |
| DB-T033 | New version inherits old active status | Reject |
| DB-T034 | Negative usage cost | Reject |
| DB-T035 | Cost without measurement unit | Reject |
| DB-T036 | Negative resource difference | Accept |
| DB-T037 | Rejected reuse marked successful | Reject |
| DB-T038 | Partial reuse without valid step references | Reject |
| DB-T039 | Duplicate observation identifier | Reject or deduplicate |
| DB-T040 | Successful trials exceed valid trials | Reject |
| DB-T041 | Unknown observation count | Preserve NULL |
| DB-T042 | Duplicate certificate identifier | Reject |
| DB-T043 | Certificate references incorrect asset version | Reject |
| DB-T044 | Historical certificate overwritten | Reject |
| DB-T045 | Critical falsification without restriction | Reject transaction |
| DB-T046 | Scoped restriction on active entry | Block affected reuse |
| DB-T047 | Operational update without event | Reject |
| DB-T048 | Invalid state revision increment | Reject |
| DB-T049 | Concurrent conflicting state updates | Detect conflict |
| DB-T050 | Failed transition transaction | Roll back |
| DB-T051 | Direct obsolete-to-active transition | Reject |
| DB-T052 | Valid reactivation after review | Accept |
| DB-T053 | Historical usage record overwritten | Reject |
| DB-T054 | Incompatible resource aggregation | Reject |
| DB-T055 | Mandatory dependency becomes invalid | Restrict affected reuse |
| DB-T056 | Unknown mandatory policy reference | Block activation |
| DB-T057 | Search vector source updated in draft | Refresh index |
| DB-T058 | Imported untrusted verified declaration | Do not activate |
| DB-T059 | Previous certificate used after invalidation | Block reuse |
| DB-T060 | Duplicate logical observation after correction | Do not double count |

These cases describe required behavior.

They do not represent completed
database test results.

---

## 37. Conformance Requirements

A conforming RAS persistence implementation MUST:

1. Preserve logical asset and record identity.
2. Enforce asset-version uniqueness.
3. Preserve structural references.
4. Maintain evidence and provenance integrity.
5. Protect finalized reasoning content.
6. Maintain dual-state lifecycle metadata.
7. Preserve verification observations.
8. Preserve verification certificate snapshots.
9. Preserve reuse observations.
10. Preserve metabolic event history.
11. Prevent prohibited relationship cycles.
12. Preserve unknown measurement values.
13. Enforce atomic operational transitions.
14. Detect conflicting concurrent updates.
15. Maintain context-specific restrictions.
16. Prevent unauthorized normal activation.
17. Preserve historical asset-version associations.
18. Distinguish derived scores from recorded content.
19. Maintain explicit resource accounting boundaries.
20. Document all enforcement limitations.

Database conformance does not establish
scientific validity or full RAS conformance.

---

## 38. MVP Boundaries

The eleven-table reference model does not require:

- Separate logical asset master table
- Separate verification certificate table
- Separate context registry table
- Separate policy registry table
- Separate score history table
- Separate problem table
- Separate conclusion table
- Distributed graph database
- Vector database
- Blockchain ledger
- Monetary settlement database
- Autonomous environment monitoring

Additional tables MAY become necessary
in future versions.

They MUST be introduced through explicit
architectural requirements rather than
premature complexity.

---

## 39. Related Specifications

Parent specifications:

- `ras-v0.1.md`
- `reasoning-object.md`

Operational specifications:

- `reuse-protocol.md`
- `lifecycle-protocol.md`
- `verification-gate-v0.1.md`
- `verification-certificate.md`
- `validity-model.md`
- `metabolism-protocol.md`

Machine-readable schemas:

- `../schemas/reasoning-object.schema.json`
- `../schemas/reuse-event.schema.json`
- `../schemas/validation-event.schema.json`
- `../schemas/metabolism-event.schema.json`
- `../schemas/verification-certificate.schema.json`

Reference implementation:

- `../sql/schema.sql`
- `../sql/constraints.sql`
- `../sql/indexes.sql`
- `../sql/views.sql`
- `../sql/queries.sql`
- `../sql/seed.sql`

---

## 40. Research Limitations

The proposed data model remains experimental.

The following properties require
implementation and evaluation:

- Transactional enforcement completeness
- Concurrent graph update integrity
- Context restriction resolution
- Observation aggregation reliability
- Long-term event storage requirements
- Query performance
- Multilingual retrieval performance
- Verification maintenance costs
- Asset version growth
- Reasoning reuse efficiency

The model does not establish that reasoning
reuse necessarily reduces total computational costs.

Empirical evaluation remains necessary.

---

## 41. Design Declaration

A reasoning database must preserve
more than reasoning content.

It must preserve the conditions under which
reasoning was formed.

It must preserve the evidence through which
reasoning was evaluated.

It must preserve the history through which
reasoning became useful, restricted,
outdated, or reactivated.

Reasoning content is persistent.

Validity is contextual.

Verification is historical.

Eligibility is operational.

Metabolism is continuous.

The objective of the RAS data model
is not merely to accumulate reasoning.

The objective is to maintain a sustainable,
traceable, and reusable reasoning ecosystem.

---

## Kazene Research Institute

### RAS Data Model Specification v0.1

**Preserve the Structure.**

**Protect the History.**

**Maintain the Validity.**

**Circulate the Intelligence.**

---

End of Specification.
