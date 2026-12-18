#!/usr/bin/env python3

"""
Reasoning Asset Store (RAS)
Repository Validation Script

Version: 0.1.0
Organization: Kazene Research Institute

Validation layers:

    L0: Repository integrity
    L1: JSON and JSON Schema validation
    L2: Local structural integrity
    L3: Observation and score arithmetic
    L4: Lifecycle transition validation
    L5: Cross-file reference integrity
    L6: Certificate eligibility consistency

This script does not authorize operational reuse,
execute lifecycle transitions, or modify a database.

Synthetic fixtures must never be interpreted
as empirical verification records.
"""

from __future__ import annotations

import argparse
import json
import math
import sys

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path
from typing import Any

try:
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError:
    print("[ERROR] The jsonschema package is required.")
    print("Install dependencies: python -m pip install jsonschema")
    sys.exit(2)


# ============================================================
# Repository configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

SCHEMA_DIR = ROOT / "schemas"
EXAMPLE_DIR = ROOT / "examples"
REGISTRY_DIR = ROOT / "registry"

VERSION = "0.1.0"

SCORE_TOLERANCE = Decimal("0.000000000001")

MAX_DEPENDENCY_DEPTH = 32
MAX_DEPENDENCY_RECORDS = 1000


REQUIRED_FILES = (
    "README.md",

    "specs/ras-v0.1.md",
    "specs/reasoning-object.md",
    "specs/data-model.md",
    "specs/reuse-protocol.md",
    "specs/lifecycle-protocol.md",
    "specs/verification-gate-v0.1.md",
    "specs/verification-certificate.md",
    "specs/validity-model.md",
    "specs/metabolism-protocol.md",

    "schemas/reasoning-object.schema.json",
    "schemas/reuse-event.schema.json",
    "schemas/validation-event.schema.json",
    "schemas/metabolism-event.schema.json",
    "schemas/verification-certificate.schema.json",

    "registry/verification-policies.json",
    "registry/formula-profiles.json",
    "registry/evidence-profiles.json",

    "sql/schema.sql",
    "sql/constraints.sql",
    "sql/indexes.sql",
    "sql/views.sql",
    "sql/queries.sql",
    "sql/seed.sql",

    "scripts/validate.py",
)


EXAMPLE_SCHEMA_MAP = {
    # Basic reasoning objects
    "fact.json": "reasoning-object.schema.json",
    "method.json": "reasoning-object.schema.json",
    "reasoning.json": "reasoning-object.schema.json",
    "failure.json": "reasoning-object.schema.json",
    "wisdom.json": "reasoning-object.schema.json",

    # Reuse events
    "full-reuse.json": "reuse-event.schema.json",
    "partial-reuse.json": "reuse-event.schema.json",
    "rejected-reuse.json": "reuse-event.schema.json",

    # Negative reasoning object
    "invalid-entry.json": "reasoning-object.schema.json",

    # Lifecycle snapshots
    "candidate-asset.json": "reasoning-object.schema.json",
    "active-asset.json": "reasoning-object.schema.json",
    "dormant-asset.json": "reasoning-object.schema.json",
    "stale-asset.json": "reasoning-object.schema.json",
    "deprecated-asset.json": "reasoning-object.schema.json",
    "expired-asset.json": "reasoning-object.schema.json",
    "obsolete-asset.json": "reasoning-object.schema.json",
    "reactivated-asset.json": "reasoning-object.schema.json",

    # Validation and metabolism events
    "validation-event.json": "validation-event.schema.json",
    "falsification-event.json": "validation-event.schema.json",
    "metabolism-event.json": "metabolism-event.schema.json",

    # Verification certificates
    "verification-certificate.json":
        "verification-certificate.schema.json",

    "critical-falsification.json":
        "validation-event.schema.json",

    "insufficient-evidence.json":
        "verification-certificate.schema.json",

    "bootstrap-evaluation.json":
        "verification-certificate.schema.json",

    # Negative lifecycle event
    "invalid-transition.json":
        "metabolism-event.schema.json",
}


EXPECTED_SCHEMA_FAILURES = {
    "invalid-entry.json",
    "invalid-transition.json",
}

EXPECTED_LIFECYCLE_FAILURES = {
    "invalid-transition.json",
}


# ============================================================
# Validation result management
# ============================================================

@dataclass
class ValidationReport:

    passed: int = 0
    failed: int = 0
    warnings: int = 0

    findings: list[dict[str, Any]] = field(
        default_factory=list
    )

    def emit(
        self,
        level: str,
        code: str,
        message: str,
    ) -> None:

        self.findings.append({
            "level": level,
            "code": code,
            "message": message,
        })

        print(f"[{level}] {code}: {message}")

        if level == "PASS":
            self.passed += 1

        elif level == "FAIL":
            self.failed += 1

        elif level == "WARN":
            self.warnings += 1

    def success(
        self,
        code: str,
        message: str,
    ) -> None:
        self.emit("PASS", code, message)

    def failure(
        self,
        code: str,
        message: str,
    ) -> None:
        self.emit("FAIL", code, message)

    def warning(
        self,
        code: str,
        message: str,
    ) -> None:
        self.emit("WARN", code, message)

    def summary(self) -> None:

        print()
        print("=" * 64)
        print("RAS VALIDATION SUMMARY")
        print("=" * 64)
        print(f"Passed   : {self.passed}")
        print(f"Failed   : {self.failed}")
        print(f"Warnings : {self.warnings}")
        print()

        if self.failed:
            print("Result: FAIL")
        else:
            print("Result: PASS")

    def export(self, path: Path) -> None:

        payload = {
            "validator_version": VERSION,
            "passed": self.passed,
            "failed": self.failed,
            "warnings": self.warnings,
            "result": "fail" if self.failed else "pass",
            "findings": self.findings,
        }

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        path.write_text(
            json.dumps(
                payload,
                ensure_ascii=False,
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )


# ============================================================
# JSON utilities
# ============================================================

def reject_duplicate_keys(
    pairs: list[tuple[str, Any]],
) -> dict[str, Any]:

    result = {}

    for key, value in pairs:

        if key in result:
            raise ValueError(
                f"Duplicate JSON key: {key}"
            )

        result[key] = value

    return result


def reject_nonfinite(value: str) -> None:

    raise ValueError(
        f"Non-finite JSON number is prohibited: {value}"
    )


def load_json(path: Path) -> Any:

    with path.open(
        "r",
        encoding="utf-8",
    ) as file:

        return json.load(
            file,
            object_pairs_hook=reject_duplicate_keys,
            parse_constant=reject_nonfinite,
        )


def parse_datetime(value: Any) -> datetime:

    if not isinstance(value, str):
        raise ValueError("Timestamp must be a string")

    normalized = (
        value[:-1] + "+00:00"
        if value.endswith("Z")
        else value
    )

    result = datetime.fromisoformat(normalized)

    if result.tzinfo is None:
        raise ValueError(
            "Timezone-aware timestamp required"
        )

    return result


def as_decimal(value: Any) -> Decimal:

    if isinstance(value, bool):
        raise ValueError(
            "Boolean is not a numerical observation"
        )

    if not isinstance(
        value,
        (int, float, Decimal),
    ):
        raise ValueError(
            f"Invalid numeric value: {value!r}"
        )

    result = Decimal(str(value))

    if not result.is_finite():
        raise ValueError(
            "Non-finite number prohibited"
        )

    return result


def is_count(value: Any) -> bool:

    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and value >= 0
    )


def is_score(value: Any) -> bool:

    try:
        number = as_decimal(value)
        return Decimal("0") <= number <= Decimal("1")

    except (
        ValueError,
        InvalidOperation,
    ):
        return False


def find_duplicates(
    values: list[Any],
) -> list[Any]:

    counts = Counter(values)

    return [
        value
        for value, count in counts.items()
        if count > 1
    ]


# ============================================================
# Repository integrity
# ============================================================

def validate_repository(
    report: ValidationReport,
) -> None:

    print()
    print("L0 — REPOSITORY INTEGRITY")

    required = list(REQUIRED_FILES)

    required.extend(
        f"examples/{name}"
        for name in EXAMPLE_SCHEMA_MAP
    )

    for relative_path in required:

        path = ROOT / relative_path

        if not path.is_file():

            report.failure(
                "REQUIRED_FILE_MISSING",
                relative_path,
            )

        elif path.stat().st_size == 0:

            report.failure(
                "EMPTY_FILE",
                relative_path,
            )

        else:

            report.success(
                "FILE_EXISTS",
                relative_path,
            )


# ============================================================
# JSON Schema loading
# ============================================================

def load_validators(
    report: ValidationReport,
) -> dict[str, Draft202012Validator]:

    print()
    print("L1 — JSON SCHEMA DEFINITIONS")

    validators = {}

    schema_names = sorted(
        set(EXAMPLE_SCHEMA_MAP.values())
    )

    for name in schema_names:

        path = SCHEMA_DIR / name

        if not path.is_file():
            continue

        try:

            schema = load_json(path)

            Draft202012Validator.check_schema(
                schema
            )

            validators[name] = (
                Draft202012Validator(
                    schema,
                    format_checker=FormatChecker(),
                )
            )

            report.success(
                "SCHEMA_DEFINITION_VALID",
                name,
            )

        except Exception as exc:

            report.failure(
                "SCHEMA_DEFINITION_INVALID",
                f"{name}: {exc}",
            )

    return validators


def load_examples(
    validators: dict,
    report: ValidationReport,
) -> tuple[dict, dict]:

    print()
    print("L1 — REFERENCE EXAMPLES")

    all_examples = {}
    valid_examples = {}

    for name, schema_name in (
        EXAMPLE_SCHEMA_MAP.items()
    ):

        path = EXAMPLE_DIR / name

        if not path.is_file():
            continue

        try:

            data = load_json(path)

            if not isinstance(data, dict):
                raise ValueError(
                    "Root JSON value must be an object"
                )

            all_examples[name] = data

        except Exception as exc:

            report.failure(
                "JSON_PARSE_ERROR",
                f"{name}: {exc}",
            )

            continue

        validator = validators.get(schema_name)

        if validator is None:

            report.failure(
                "SCHEMA_UNAVAILABLE",
                f"{name}: {schema_name}",
            )

            continue

        try:

            errors = sorted(
                validator.iter_errors(data),
                key=lambda error: tuple(
                    str(part)
                    for part in error.absolute_path
                ),
            )

        except Exception as exc:

            report.failure(
                "SCHEMA_EXECUTION_ERROR",
                f"{name}: {exc}",
            )

            continue

        expected_failure = (
            name in EXPECTED_SCHEMA_FAILURES
        )

        if expected_failure:

            if errors:

                report.success(
                    "EXPECTED_SCHEMA_REJECTION",
                    f"{name}: {len(errors)} error(s)",
                )

                for error in errors:

                    location = ".".join(
                        str(part)
                        for part in error.absolute_path
                    ) or "$"

                    print(
                        f"       {location}: "
                        f"{error.message}"
                    )

            else:

                report.failure(
                    "NEGATIVE_FIXTURE_ACCEPTED",
                    name,
                )

            continue

        if errors:

            for error in errors:

                location = ".".join(
                    str(part)
                    for part in error.absolute_path
                ) or "$"

                report.failure(
                    "SCHEMA_VALIDATION_ERROR",
                    f"{name} | {location}: "
                    f"{error.message}",
                )

        else:

            valid_examples[name] = data

            report.success(
                "SCHEMA_VALIDATION_PASS",
                name,
            )

    return all_examples, valid_examples


# ============================================================
# Registry validation
# ============================================================

def registry_entries(
    data: dict,
    possible_keys: tuple[str, ...],
) -> list[dict]:

    for key in possible_keys:

        entries = data.get(key)

        if isinstance(entries, list):

            if not all(
                isinstance(entry, dict)
                for entry in entries
            ):
                raise ValueError(
                    f"Invalid registry entries: {key}"
                )

            return entries

        if isinstance(entries, dict):

            if not all(
                isinstance(entry, dict)
                for entry in entries.values()
            ):
                raise ValueError(
                    f"Invalid registry entries: {key}"
                )

            return list(entries.values())

    raise ValueError(
        "Registry entry collection not found"
    )


def load_registries(
    report: ValidationReport,
) -> dict[str, dict]:

    print()
    print("L2 — REGISTRY INTEGRITY")

    configurations = {
        "policies": (
            "verification-policies.json",
            ("policies",),
        ),
        "formulas": (
            "formula-profiles.json",
            ("profiles", "formula_profiles"),
        ),
        "evidence": (
            "evidence-profiles.json",
            ("profiles", "evidence_profiles"),
        ),
    }

    registries = {}

    for label, configuration in (
        configurations.items()
    ):

        filename, keys = configuration

        try:

            data = load_json(
                REGISTRY_DIR / filename
            )

            if not isinstance(data, dict):
                raise ValueError(
                    "Registry must be an object"
                )

            entries = registry_entries(
                data,
                keys,
            )

            if not entries:
                raise ValueError(
                    "Registry cannot be empty"
                )

            identities = []

            for entry in entries:

                identity = (
                    entry.get("policy_id")
                    or entry.get("profile_id")
                    or entry.get("formula_profile")
                    or entry.get("evidence_profile")
                    or entry.get("formula_profile_id")
                    or entry.get("evidence_profile_id")
                    or entry.get("formula_id")
                    or entry.get("id")
                )

                version = (
                    entry.get("version")
                    or entry.get("policy_version")
                    or entry.get("profile_version")
                    or entry.get("formula_version")
                    or entry.get("evidence_profile_version")
                )

                if not isinstance(identity, str):
                    raise ValueError(
                        "Registry entry identity missing"
                    )

                if not isinstance(version, str):
                    raise ValueError(
                        f"Registry version missing: "
                        f"{identity}"
                    )

                identities.append(
                    (identity, version)
                )

            duplicates = find_duplicates(
                identities
            )

            if duplicates:

                raise ValueError(
                    f"Duplicate registry identities: "
                    f"{duplicates}"
                )

            registries[label] = {
                "document": data,
                "identities": set(identities),
                "entries": entries,
            }

            report.success(
                "REGISTRY_VALID",
                f"{filename}: {len(entries)} entries",
            )

        except Exception as exc:

            report.failure(
                "REGISTRY_INVALID",
                f"{filename}: {exc}",
            )

    return registries


def check_registry_reference(
    registry: dict | None,
    identity: str | None,
    version: str | None,
    label: str,
    errors: list[str],
) -> None:

    if identity is None and version is None:
        return

    if identity is None or version is None:

        errors.append(
            f"Incomplete {label} identity/version pair"
        )

        return

    if registry is None:

        errors.append(
            f"{label} registry unavailable"
        )

        return

    if (identity, version) not in registry[
        "identities"
    ]:

        errors.append(
            f"Unknown {label}: {identity}@{version}"
        )


def validate_registry_references(
    data: dict,
    registries: dict,
) -> list[str]:

    errors = []

    check_registry_reference(
        registries.get("policies"),
        data.get("policy_id"),
        data.get("policy_version"),
        "verification policy",
        errors,
    )

    check_registry_reference(
        registries.get("formulas"),
        data.get("formula_profile"),
        data.get("formula_version"),
        "formula profile",
        errors,
    )

    check_registry_reference(
        registries.get("evidence"),
        data.get("evidence_profile"),
        data.get("evidence_profile_version"),
        "evidence profile",
        errors,
    )

    return errors


# ============================================================
# Numerical formulas
# ============================================================

def calculate_ratio(
    numerator: Any,
    denominator: Any,
) -> Decimal | None:

    if numerator is None or denominator is None:
        return None

    if not is_count(numerator):
        raise ValueError(
            "Invalid numerator"
        )

    if not is_count(denominator):
        raise ValueError(
            "Invalid denominator"
        )

    if numerator > denominator:
        raise ValueError(
            "Numerator exceeds denominator"
        )

    if denominator == 0:
        return None

    with localcontext() as context:

        context.prec = 50

        return (
            Decimal(numerator)
            / Decimal(denominator)
        )


def calculate_rs(
    successful: Any,
    valid: Any,
) -> Decimal | None:

    return calculate_ratio(
        successful,
        valid,
    )


def calculate_fr(
    survived: Any,
    valid: Any,
) -> Decimal | None:

    return calculate_ratio(
        survived,
        valid,
    )


def calculate_ur(
    successful: Any,
    failed: Any,
) -> Decimal | None:

    if successful is None or failed is None:
        return None

    if not is_count(successful):
        raise ValueError(
            "Invalid successful usage count"
        )

    if not is_count(failed):
        raise ValueError(
            "Invalid failed usage count"
        )

    return calculate_ratio(
        successful,
        successful + failed,
    )


def calculate_vqs(
    rs: Any,
    fr: Any,
    ev: Any,
    ur: Any,
) -> Decimal | None:

    values = (rs, fr, ev, ur)

    if any(value is None for value in values):
        return None

    if not all(
        is_score(value)
        for value in values
    ):
        raise ValueError(
            "VQS inputs must be within [0, 1]"
        )

    with localcontext() as context:

        context.prec = 50

        return (
            Decimal("0.3") * as_decimal(rs)
            + Decimal("0.3") * as_decimal(fr)
            + Decimal("0.2") * as_decimal(ev)
            + Decimal("0.2") * as_decimal(ur)
        )


def calculate_bootstrap_vqs(
    rs: Any,
    fr: Any,
    ev: Any,
) -> Decimal | None:

    values = (rs, fr, ev)

    if any(value is None for value in values):
        return None

    if not all(
        is_score(value)
        for value in values
    ):
        raise ValueError(
            "Bootstrap inputs must be within [0, 1]"
        )

    with localcontext() as context:

        context.prec = 50

        return (
            Decimal("0.3") * as_decimal(rs)
            + Decimal("0.3") * as_decimal(fr)
            + Decimal("0.2") * as_decimal(ev)
        ) / Decimal("0.8")


def calculate_cvs(
    quality: Any,
    compatibility: Any,
) -> Decimal | None:

    if quality is None or compatibility is None:
        return None

    if not is_score(quality):
        raise ValueError("Invalid quality score")

    if not is_score(compatibility):
        raise ValueError("Invalid compatibility score")

    with localcontext() as context:

        context.prec = 50

        return (
            as_decimal(quality)
            * as_decimal(compatibility)
        )


def compare_score(
    name: str,
    actual: Any,
    expected: Decimal | None,
    errors: list[str],
) -> None:

    if expected is None:

        if actual is not None:

            errors.append(
                f"{name}: expected null, "
                f"received {actual}"
            )

        return

    if actual is None:

        errors.append(
            f"{name}: missing calculated value"
        )

        return

    if not is_score(actual):

        errors.append(
            f"{name}: invalid score {actual}"
        )

        return

    difference = abs(
        as_decimal(actual) - expected
    )

    if difference > SCORE_TOLERANCE:

        errors.append(
            f"{name}: expected {expected}, "
            f"received {actual}"
        )


# ============================================================
# Temporal validation
# ============================================================

def validate_time_order(
    data: dict,
    first_key: str,
    second_key: str,
) -> list[str]:

    errors = []

    first = data.get(first_key)
    second = data.get(second_key)

    if first is None or second is None:
        return errors

    try:

        first_time = parse_datetime(first)
        second_time = parse_datetime(second)

        if first_time > second_time:

            errors.append(
                f"{first_key} must not be later "
                f"than {second_key}"
            )

    except ValueError as exc:

        errors.append(str(exc))

    return errors


# ============================================================
# Reasoning object validation
# ============================================================

STATE_COMPATIBILITY = {
    "draft": {
        "dormant",
        "archived",
    },
    "candidate": {
        "dormant",
        "stale",
        "deprecated",
        "archived",
    },
    "review": {
        "dormant",
        "stale",
        "deprecated",
        "archived",
        "obsolete",
    },
    "verified": {
        "active",
        "dormant",
        "stale",
        "deprecated",
        "archived",
        "obsolete",
    },
    "rejected": {
        "dormant",
        "stale",
        "deprecated",
        "archived",
        "obsolete",
    },
}


def validate_reasoning_object(
    data: dict,
) -> list[str]:

    errors = []

    dna = data.get(
        "structural_dna", {}
    )

    assumptions = dna.get(
        "assumptions", []
    )

    evidence = data.get(
        "evidence", []
    )

    steps = data.get(
        "reasoning_steps", []
    )

    sources = data.get(
        "provenance", {}
    ).get(
        "sources", []
    )

    assumption_ids = [
        item["assumption_id"]
        for item in assumptions
    ]

    evidence_ids = [
        item["evidence_id"]
        for item in evidence
    ]

    source_ids = [
        item["source_id"]
        for item in sources
    ]

    step_numbers = [
        item["step_no"]
        for item in steps
    ]

    identity_sets = (
        ("assumption_id", assumption_ids),
        ("evidence_id", evidence_ids),
        ("source_id", source_ids),
        ("step_no", step_numbers),
    )

    for label, values in identity_sets:

        duplicates = find_duplicates(values)

        if duplicates:

            errors.append(
                f"Duplicate {label}: {duplicates}"
            )

    assumption_set = set(assumption_ids)
    evidence_set = set(evidence_ids)
    source_set = set(source_ids)
    step_set = set(step_numbers)

    for step in steps:

        for reference in step.get(
            "assumption_refs", []
        ):

            if reference not in assumption_set:

                errors.append(
                    f"Step {step['step_no']}: "
                    f"unknown assumption {reference}"
                )

        for reference in step.get(
            "evidence_refs", []
        ):

            if reference not in evidence_set:

                errors.append(
                    f"Step {step['step_no']}: "
                    f"unknown evidence {reference}"
                )

    for assumption in assumptions:

        for reference in assumption.get(
            "evidence_refs", []
        ):

            if reference not in evidence_set:

                errors.append(
                    f"Assumption "
                    f"{assumption['assumption_id']}: "
                    f"unknown evidence {reference}"
                )

    for item in evidence:

        for reference in item.get(
            "source_refs", []
        ):

            if reference not in source_set:

                errors.append(
                    f"Evidence {item['evidence_id']}: "
                    f"unknown source {reference}"
                )

    relationships = data.get(
        "relationships", []
    )

    record_id = data.get("record_id")

    for relationship in relationships:

        if (
            relationship.get("target_record_id")
            == record_id
        ):

            errors.append(
                "Self-referential asset relationship"
            )

    validation_status = data.get(
        "validation_status"
    )

    metabolic_status = data.get(
        "metabolic_status"
    )

    allowed_states = STATE_COMPATIBILITY.get(
        validation_status, set()
    )

    if metabolic_status not in allowed_states:

        errors.append(
            "Incompatible validation/metabolic state"
        )

    if validation_status != "draft":

        for key in ("input", "process", "output"):

            if not isinstance(
                dna.get(key), str
            ) or not dna[key].strip():

                errors.append(
                    f"Finalized DNA requires {key}"
                )

        if not data.get("finalized_at"):
            errors.append(
                "Finalized asset timestamp missing"
            )

        if not steps:
            errors.append(
                "Finalized asset has no reasoning steps"
            )

        if not sources:
            errors.append(
                "Finalized asset has no sources"
            )

        if not dna.get("failure_conditions"):
            errors.append(
                "Failure conditions missing"
            )

        if not data.get("invalidation_conditions"):
            errors.append(
                "Invalidation conditions missing"
            )

    elif data.get("finalized_at") is not None:

        errors.append(
            "Draft asset cannot be finalized"
        )

    review = data.get("review", {})
    permissions = data.get("permissions", {})

    if validation_status == "verified":

        if not data.get(
            "verification_certificate_refs"
        ):

            errors.append(
                "Verified asset lacks certificate references"
            )

        if not review.get("last_verified_at"):

            errors.append(
                "Verified asset lacks verification timestamp"
            )

    if metabolic_status == "active":

        if permissions.get("normal_reuse") is not True:

            errors.append(
                "Active asset lacks normal reuse permission"
            )

        if review.get("review_required") is not False:

            errors.append(
                "Active asset has pending global review"
            )

        if not review.get("review_due_at"):

            errors.append(
                "Active asset lacks review deadline"
            )

    errors.extend(
        validate_time_order(
            data,
            "created_at",
            "finalized_at",
        )
    )

    errors.extend(
        validate_time_order(
            data,
            "finalized_at",
            "updated_at",
        )
    )

    errors.extend(
        validate_time_order(
            data,
            "created_at",
            "updated_at",
        )
    )

    errors.extend(
        validate_time_order(
            review,
            "last_verified_at",
            "review_due_at",
        )
    )

    # Optional experimental component graph.

    component_map = data.get(
        "metadata", {}
    ).get(
        "component_dependency_map"
    )

    if isinstance(component_map, dict):

        graph = {}

        for component, dependencies in (
            component_map.items()
        ):

            try:
                component_id = int(component)
            except (TypeError, ValueError):
                errors.append(
                    f"Invalid component ID: {component}"
                )
                continue

            if component_id not in step_set:

                errors.append(
                    f"Unknown component: {component_id}"
                )

            if not isinstance(dependencies, list):

                errors.append(
                    "Component dependencies must be a list"
                )

                continue

            graph[component_id] = []

            for dependency in dependencies:

                if dependency not in step_set:

                    errors.append(
                        f"Unknown component dependency: "
                        f"{dependency}"
                    )

                else:

                    graph[component_id].append(
                        dependency
                    )

        errors.extend(
            validate_graph(
                graph,
                "component dependency",
            )
        )

    return errors


# ============================================================
# Observation event validation
# ============================================================

def validate_validation_event(
    data: dict,
) -> list[str]:

    errors = []

    event_type = data.get("event_type")
    result = data.get("result")

    valid = data.get("valid_trials")
    successful = data.get("successful_trials")

    if event_type in {
        "reproduction",
        "falsification",
    }:

        if (
            (valid is None)
            != (successful is None)
        ):

            errors.append(
                "Observation counts must be paired"
            )

        elif valid is not None:

            try:

                ratio = calculate_ratio(
                    successful,
                    valid,
                )

                if (
                    result in {"pass", "fail"}
                    and valid == 0
                ):

                    errors.append(
                        "Resolved observation requires "
                        "a positive denominator"
                    )

                score_data = data.get(
                    "payload", {}
                ).get(
                    "score_calculation", {}
                )

                score_key = (
                    "reproducibility_score"
                    if event_type == "reproduction"
                    else "falsification_resistance_score"
                )

                if score_key in score_data:

                    compare_score(
                        score_key,
                        score_data[score_key],
                        ratio,
                        errors,
                    )

            except ValueError as exc:

                errors.append(str(exc))

        elif result in {"pass", "fail"}:

            errors.append(
                "Resolved result lacks observations"
            )

    elif valid is not None or successful is not None:

        errors.append(
            "Trial counts supplied for an incompatible "
            "validation event type"
        )

    critical = data.get(
        "critical_falsification"
    )

    if (
        event_type == "falsification"
        and result == "pass"
        and critical is not False
    ):

        errors.append(
            "Passing falsification requires "
            "critical_falsification=false"
        )

    if critical is True:

        if event_type not in {
            "falsification",
            "verification_decision",
        }:

            errors.append(
                "Invalid critical falsification event type"
            )

        if result != "fail":

            errors.append(
                "Critical falsification requires fail"
            )

        payload = data.get("payload", {})

        if not payload.get("affected_scope"):

            errors.append(
                "Critical affected scope missing"
            )

        if not payload.get("criticality_reason"):

            errors.append(
                "Criticality reason missing"
            )

        if not payload.get("evidence_refs"):

            errors.append(
                "Critical finding lacks evidence references"
            )

    payload = data.get("payload", {})

    basis = payload.get("outcome_basis")

    if basis == "empirical":

        sources = data.get(
            "provenance", {}
        ).get(
            "source_refs", []
        )

        if not sources:

            errors.append(
                "Empirical validation lacks source references"
            )

    errors.extend(
        validate_time_order(
            data,
            "occurred_at",
            "recorded_at",
        )
    )

    return errors


# ============================================================
# Reuse event validation
# ============================================================

def validate_reuse_event(
    data: dict,
) -> list[str]:

    errors = []

    reuse_type = data.get("reuse_type")
    outcome = data.get("outcome")
    components = data.get("component_refs", [])

    if reuse_type == "rejected":

        if outcome != "unknown":

            errors.append(
                "Rejected request cannot have a "
                "resolved execution outcome"
            )

    elif reuse_type == "full":

        if components:

            errors.append(
                "Full reuse must use an empty "
                "component selection"
            )

    elif reuse_type == "partial":

        if not components:

            errors.append(
                "Partial reuse requires components"
            )

    if reuse_type in {"full", "partial"}:

        required = (
            "certificate_ref",
            "policy_id",
            "policy_version",
            "decision_state_revision",
        )

        for key in required:

            if data.get(key) is None:

                errors.append(
                    f"Executed reuse lacks {key}"
                )

    if outcome in {"success", "failure"}:

        if not data.get("outcome_criteria"):

            errors.append(
                "Resolved outcome lacks criteria"
            )

        if data.get("outcome_basis") not in {
            "empirical",
            "simulation",
        }:

            errors.append(
                "Resolved outcome lacks a known basis"
            )

    baseline = data.get("baseline_cost")
    actual = data.get("actual_cost")

    for name, value in (
        ("baseline_cost", baseline),
        ("actual_cost", actual),
    ):

        if value is not None:

            try:

                if as_decimal(value) < 0:

                    errors.append(
                        f"{name} cannot be negative"
                    )

            except ValueError as exc:

                errors.append(str(exc))

    if baseline is not None or actual is not None:

        for key in (
            "cost_unit",
            "measurement_type",
            "accounting_context",
        ):

            if not data.get(key):

                errors.append(
                    f"Known resource cost lacks {key}"
                )

    errors.extend(
        validate_time_order(
            data,
            "decided_at",
            "occurred_at",
        )
    )

    errors.extend(
        validate_time_order(
            data,
            "occurred_at",
            "recorded_at",
        )
    )

    return errors


# ============================================================
# Lifecycle transition rules
# ============================================================

VALIDATION_TRANSITIONS = {
    "draft": {
        "candidate",
    },
    "candidate": {
        "review",
    },
    "review": {
        "verified",
        "rejected",
        "candidate",
    },
    "verified": {
        "review",
    },
    "rejected": {
        "review",
    },
}


METABOLIC_TRANSITIONS = {
    "dormant": {
        "active",
        "stale",
        "deprecated",
        "archived",
        "obsolete",
    },
    "active": {
        "dormant",
        "stale",
        "deprecated",
        "archived",
        "obsolete",
    },
    "stale": {
        "dormant",
        "deprecated",
        "archived",
        "obsolete",
    },
    "deprecated": {
        "dormant",
        "stale",
        "archived",
        "obsolete",
    },
    "archived": {
        "dormant",
        "stale",
        "obsolete",
    },
    "obsolete": {
        "stale",
    },
}


PERMISSION_KEYS = (
    "normal_reuse",
    "evaluation_reuse",
    "partial_reuse",
    "attribution_required",
)


def lifecycle_violations(
    data: dict,
) -> list[tuple[str, str]]:

    violations = []

    def reject(
        code: str,
        message: str,
    ) -> None:

        violations.append(
            (code, message)
        )

    event_type = data.get("event_type")

    previous_validation = data.get(
        "previous_validation_status"
    )

    new_validation = data.get(
        "new_validation_status"
    )

    previous_metabolic = data.get(
        "previous_metabolic_status"
    )

    new_metabolic = data.get(
        "new_metabolic_status"
    )

    previous_revision = data.get(
        "previous_state_revision"
    )

    new_revision = data.get(
        "new_state_revision"
    )

    previous_metadata = data.get(
        "previous_metadata", {}
    )

    new_metadata = data.get(
        "new_metadata", {}
    )

    payload = data.get("payload", {})

    if not is_count(previous_revision):

        reject(
            "INVALID_PREVIOUS_REVISION",
            "Previous revision must be nonnegative",
        )

    elif (
        not is_count(new_revision)
        or new_revision != previous_revision + 1
    ):

        reject(
            "REVISION_INCREMENT_INVALID",
            "New revision must equal previous revision + 1",
        )

    if previous_validation != new_validation:

        if new_validation not in (
            VALIDATION_TRANSITIONS.get(
                previous_validation, set()
            )
        ):

            reject(
                "INVALID_VALIDATION_TRANSITION",
                f"{previous_validation} -> {new_validation}",
            )

    if previous_metabolic != new_metabolic:

        if new_metabolic not in (
            METABOLIC_TRANSITIONS.get(
                previous_metabolic, set()
            )
        ):

            reject(
                "INVALID_METABOLIC_TRANSITION",
                f"{previous_metabolic} -> {new_metabolic}",
            )

    if new_metabolic not in (
        STATE_COMPATIBILITY.get(
            new_validation, set()
        )
    ):

        reject(
            "STATE_COMPATIBILITY_ERROR",
            "Requested state combination is prohibited",
        )

    if previous_metabolic == "obsolete":

        if new_metabolic != "obsolete":

            if not (
                event_type == "reactivation"
                and new_metabolic == "stale"
                and new_validation == "review"
                and payload.get(
                    "exceptional_reevaluation"
                ) is True
                and data.get("authorization_ref")
                and payload.get("evidence_refs")
            ):

                reject(
                    "OBSOLETE_RECOVERY_FORBIDDEN",
                    "Exceptional reevaluation is required",
                )

    if new_metabolic == "active":

        if new_validation != "verified":

            reject(
                "ACTIVE_REQUIRES_VERIFIED",
                "Active state requires verified status",
            )

        if new_metadata.get(
            "review_required"
        ) is True:

            reject(
                "ACTIVE_REVIEW_CONFLICT",
                "Active state cannot require global review",
            )

    if (
        previous_metabolic != "active"
        and new_metabolic == "active"
        and event_type != "activation"
    ):

        reject(
            "SEPARATE_ACTIVATION_REQUIRED",
            "Only activation may enter active status",
        )

    if event_type == "activation":

        if previous_metabolic != "dormant":

            reject(
                "INVALID_ACTIVATION_ORIGIN",
                "Activation requires dormant origin",
            )

        if new_metabolic != "active":

            reject(
                "INVALID_ACTIVATION_TARGET",
                "Activation requires active target",
            )

        if (
            previous_validation != "verified"
            or new_validation != "verified"
        ):

            reject(
                "ACTIVATION_REQUIRES_VERIFIED",
                "Activation requires prior verification",
            )

        if payload.get(
            "evaluation_mode"
        ) != "standard":

            reject(
                "BOOTSTRAP_ACTIVATION_FORBIDDEN",
                "Activation requires standard verification",
            )

        if payload.get(
            "evaluation_basis"
        ) != "empirical":

            reject(
                "SIMULATION_OPERATIONAL_ACTIVATION_FORBIDDEN",
                "Operational activation requires "
                "empirical verification",
            )

        if not data.get("authorization_ref"):

            reject(
                "ACTOR_AUTHORIZATION_MISSING",
                "Activation authorization is required",
            )

        if not data.get("validation_event_ref"):

            reject(
                "SUPPORTING_VALIDATION_EVENT_MISSING",
                "Supporting verification event required",
            )

        if not payload.get("certificate_ref"):

            reject(
                "ACTIVATION_CERTIFICATE_MISSING",
                "Activation certificate required",
            )

        if previous_metadata.get(
            "normal_reuse"
        ) is not True:

            reject(
                "NORMAL_REUSE_PERMISSION_MISSING",
                "Existing normal reuse permission required",
            )

        if new_metadata.get(
            "normal_reuse"
        ) is not True:

            reject(
                "ACTIVATION_PERMISSION_INVALID",
                "Normal reuse permission must remain enabled",
            )

        if new_metadata.get(
            "review_required"
        ) is not False:

            reject(
                "ACTIVATION_REVIEW_PENDING",
                "Mandatory review must be resolved",
            )

        for key in (
            "last_verified_at",
            "review_due_at",
        ):

            if not new_metadata.get(key):

                reject(
                    "ACTIVATION_TEMPORAL_DATA_MISSING",
                    f"Activation requires {key}",
                )

        if payload.get(
            "restriction_action"
        ) != "none":

            reject(
                "ACTIVATION_RESTRICTION_CONFLICT",
                "Activation cannot modify restrictions",
            )

        certificate_assessment = payload.get(
            "certificate_assessment", {}
        )

        # Nested assessment cannot authorize a request.
        # It can, however, reveal contradictions.

        if certificate_assessment.get(
            "certificate_authorized_reuse_mode"
        ) == "evaluation":

            reject(
                "CERTIFICATE_MODE_MISMATCH",
                "Evaluation-only certificate cannot activate",
            )

        if certificate_assessment.get(
            "bootstrap_score_substitution_attempted"
        ) is True:

            reject(
                "BOOTSTRAP_SCORE_SUBSTITUTION",
                "Bootstrap score cannot replace standard CVS",
            )

        if (
            "standard_current_validity_score"
            in certificate_assessment
            and certificate_assessment[
                "standard_current_validity_score"
            ] is None
        ):

            reject(
                "STANDARD_VERIFICATION_UNRESOLVED",
                "Standard validity remains unknown",
            )

    if event_type != "permission_change":

        for key in PERMISSION_KEYS:

            if key in new_metadata:

                if key not in previous_metadata:

                    reject(
                        "PERMISSION_PRESTATE_MISSING",
                        f"Cannot establish prior {key}",
                    )

                elif (
                    new_metadata[key]
                    != previous_metadata[key]
                ):

                    reject(
                        "UNAUTHORIZED_PERMISSION_ESCALATION",
                        f"Permission changed outside "
                        f"permission_change: {key}",
                    )

    if event_type == "permission_change":

        if not data.get("authorization_ref"):

            reject(
                "PERMISSION_AUTHORIZATION_MISSING",
                "Permission change requires authorization",
            )

        for key in PERMISSION_KEYS:

            if (
                key not in previous_metadata
                or key not in new_metadata
            ):

                reject(
                    "INCOMPLETE_PERMISSION_SNAPSHOT",
                    key,
                )

    restriction_action = payload.get(
        "restriction_action"
    )

    if restriction_action not in {
        "none",
        "block",
        "release",
    }:

        reject(
            "INVALID_RESTRICTION_ACTION",
            str(restriction_action),
        )

    if restriction_action in {
        "block",
        "release",
    }:

        if not payload.get("restriction_id"):

            reject(
                "RESTRICTION_ID_MISSING",
                "Restriction identity is required",
            )

        scope = payload.get("restriction_scope")

        if not isinstance(scope, dict):

            reject(
                "RESTRICTION_SCOPE_MISSING",
                "Restriction scope is required",
            )

        else:

            scope_type = scope.get("scope_type")
            context_id = scope.get("context_id")
            components = scope.get("component_refs", [])

            if scope_type == "asset-wide":

                if context_id is not None or components:

                    reject(
                        "INVALID_ASSET_WIDE_SCOPE",
                        "Asset-wide scope cannot select a "
                        "context or components",
                    )

            elif scope_type == "context":

                if not context_id or components:

                    reject(
                        "INVALID_CONTEXT_SCOPE",
                        "Context scope requires a context "
                        "without a component selection",
                    )

            elif scope_type == "component":

                if not components:

                    reject(
                        "INVALID_COMPONENT_SCOPE",
                        "Component scope requires components",
                    )

            elif scope_type != "unresolved":

                reject(
                    "UNKNOWN_RESTRICTION_SCOPE",
                    str(scope_type),
                )

            if (
                restriction_action == "block"
                and scope_type in {
                    "asset-wide",
                    "unresolved",
                }
                and new_metabolic == "active"
            ):

                reject(
                    "GLOBAL_BLOCK_ACTIVE_CONFLICT",
                    "Conservative global block requires "
                    "a nonactive state",
                )

            if (
                restriction_action == "release"
                and scope_type == "unresolved"
            ):

                reject(
                    "UNRESOLVED_SCOPE_RELEASE_FORBIDDEN",
                    "Scope must be resolved before release",
                )

    if restriction_action == "release":

        if event_type not in {
            "reactivation",
            "validation_transition",
            "permission_change",
            "review_update",
        }:

            reject(
                "INVALID_RELEASE_EVENT_TYPE",
                str(event_type),
            )

        if not data.get("authorization_ref"):

            reject(
                "RELEASE_AUTHORIZATION_MISSING",
                "Restriction release requires authorization",
            )

        if not data.get("validation_event_ref"):

            reject(
                "RELEASE_VALIDATION_MISSING",
                "Restriction release requires validation",
            )

    if (
        event_type == "review_request"
        and new_metabolic == "active"
    ):

        scope = payload.get(
            "restriction_scope", {}
        )

        if not (
            previous_metabolic == "active"
            and restriction_action == "block"
            and scope.get("scope_type") in {
                "context",
                "component",
            }
            and new_metadata.get(
                "review_required"
            ) is False
        ):

            reject(
                "ACTIVE_REVIEW_SCOPE_INVALID",
                "Active review request must use a "
                "scoped restriction",
            )

    if (
        new_metabolic == "obsolete"
        and previous_metabolic != "obsolete"
    ):

        scope = payload.get(
            "restriction_scope", {}
        )

        if not (
            event_type == "invalidation"
            and payload.get(
                "full_scope_invalidation"
            ) is True
            and restriction_action == "block"
            and scope.get(
                "scope_type"
            ) == "asset-wide"
            and data.get("validation_event_ref")
        ):

            reject(
                "OBSOLETE_TRANSITION_UNSUPPORTED",
                "Obsolete transition requires supported "
                "full-scope invalidation",
            )

    if payload.get(
        "critical_falsification"
    ) is True:

        if not (
            restriction_action == "block"
            and data.get("validation_event_ref")
            and payload.get("priority_class") == "P0"
        ):

            reject(
                "CRITICAL_PROTECTION_MISSING",
                "Critical finding requires P0 protection",
            )

    for error in validate_time_order(
        data,
        "occurred_at",
        "recorded_at",
    ):

        reject(
            "TEMPORAL_ORDER_INVALID",
            error,
        )

    return violations


def validate_metabolism_event(
    data: dict,
) -> list[str]:

    return [
        f"{code}: {message}"
        for code, message
        in lifecycle_violations(data)
    ]


# ============================================================
# Verification certificate validation
# ============================================================

REQUIRED_HARD_GATES = (
    "structural_integrity",
    "mandatory_assumptions",
    "required_dependencies",
    "reuse_permission",
    "required_evidence",
    "required_observations",
    "blocking_restriction",
)


def validate_certificate(
    data: dict,
) -> list[str]:

    errors = []

    scores = data.get("scores", {})
    observations = data.get("observations", {})
    gates = data.get("hard_gates", {})
    decision = data.get("decision", {})
    review = data.get("review", {})

    mode = data.get("evaluation_mode")

    for name, value in scores.items():

        if value is not None and not is_score(value):

            errors.append(
                f"Invalid certificate score: {name}"
            )

    for name, value in observations.items():

        if value is not None and not is_count(value):

            errors.append(
                f"Invalid observation count: {name}"
            )

    try:

        rs = calculate_rs(
            observations.get(
                "successful_reproductions"
            ),
            observations.get(
                "reproduction_trials"
            ),
        )

        fr = calculate_fr(
            observations.get(
                "survived_falsification_trials"
            ),
            observations.get(
                "falsification_trials"
            ),
        )

        ur = calculate_ur(
            observations.get("successful_usage"),
            observations.get("failed_usage"),
        )

        compare_score(
            "reproducibility",
            scores.get("reproducibility"),
            rs,
            errors,
        )

        compare_score(
            "falsification_resistance",
            scores.get("falsification_resistance"),
            fr,
            errors,
        )

        compare_score(
            "usage_reliability",
            scores.get("usage_reliability"),
            ur,
            errors,
        )

        ev = scores.get("evidence_quality")
        compatibility = scores.get(
            "context_compatibility"
        )

        if mode == "standard":

            vqs = calculate_vqs(
                rs, fr, ev, ur
            )

            cvs = calculate_cvs(
                vqs, compatibility
            )

            compare_score(
                "verification_quality_score",
                scores.get(
                    "verification_quality_score"
                ),
                vqs,
                errors,
            )

            compare_score(
                "current_validity_score",
                scores.get(
                    "current_validity_score"
                ),
                cvs,
                errors,
            )

            for key in (
                "bootstrap_verification_quality_score",
                "bootstrap_current_validity_score",
            ):

                if scores.get(key) is not None:

                    errors.append(
                        f"Standard certificate contains {key}"
                    )

        elif mode == "bootstrap":

            bvqs = calculate_bootstrap_vqs(
                rs, fr, ev
            )

            bcvs = calculate_cvs(
                bvqs, compatibility
            )

            compare_score(
                "bootstrap_verification_quality_score",
                scores.get(
                    "bootstrap_verification_quality_score"
                ),
                bvqs,
                errors,
            )

            compare_score(
                "bootstrap_current_validity_score",
                scores.get(
                    "bootstrap_current_validity_score"
                ),
                bcvs,
                errors,
            )

            for key in (
                "usage_reliability",
                "verification_quality_score",
                "current_validity_score",
            ):

                if scores.get(key) is not None:

                    errors.append(
                        f"Bootstrap certificate contains {key}"
                    )

    except (
        ValueError,
        InvalidOperation,
    ) as exc:

        errors.append(
            f"Score calculation failed: {exc}"
        )

    status = decision.get("status")
    result = decision.get("verification_result")

    authorized_mode = decision.get(
        "authorized_reuse_mode"
    )

    if gates.get(
        "critical_falsification"
    ) is True:

        if (
            status != "rejected"
            or authorized_mode != "none"
        ):

            errors.append(
                "Critical falsification requires rejection"
            )

    if result == "fail" and status != "rejected":

        errors.append(
            "Failed verification requires rejection"
        )

    if status != "eligible":

        if authorized_mode != "none":

            errors.append(
                "Noneligible certificate grants reuse"
            )

    if status == "eligible":

        if result != "pass":

            errors.append(
                "Eligible certificate requires pass"
            )

        for gate in REQUIRED_HARD_GATES:

            if gates.get(gate) != "pass":

                errors.append(
                    f"Eligible certificate has unresolved "
                    f"or failed gate: {gate}"
                )

        if gates.get(
            "critical_falsification"
        ) is not False:

            errors.append(
                "Eligible certificate has unresolved "
                "critical falsification"
            )

        if gates.get(
            "mandatory_review_pending"
        ) is not False:

            errors.append(
                "Eligible certificate has pending review"
            )

        if review.get("review_required") is not False:

            errors.append(
                "Eligible certificate requires completed review"
            )

        if not review.get("last_verified_at"):

            errors.append(
                "Eligible certificate lacks verification time"
            )

        if not review.get("review_due_at"):

            errors.append(
                "Eligible certificate lacks review deadline"
            )

        if mode == "standard":

            if authorized_mode not in {
                "normal",
                "evaluation",
            }:

                errors.append(
                    "Invalid standard authorized reuse mode"
                )

            if scores.get(
                "current_validity_score"
            ) is None:

                errors.append(
                    "Eligible standard certificate lacks CVS"
                )

        if mode == "bootstrap":

            if authorized_mode != "evaluation":

                errors.append(
                    "Bootstrap authorizes evaluation only"
                )

            if (
                data.get("validation_status")
                != "verified"
                or data.get("metabolic_status")
                != "dormant"
            ):

                errors.append(
                    "Eligible bootstrap requires "
                    "verified/dormant snapshot"
                )

            if (
                observations.get("successful_usage") != 0
                or observations.get("failed_usage") != 0
            ):

                errors.append(
                    "Initial bootstrap requires zero "
                    "resolved usage outcomes"
                )

            population = data.get(
                "provenance", {}
            ).get(
                "observation_population", {}
            )

            if population.get(
                "usage_population_known_empty"
            ) is not True:

                errors.append(
                    "Bootstrap usage population is "
                    "not established as empty"
                )

            if scores.get(
                "bootstrap_current_validity_score"
            ) is None:

                errors.append(
                    "Eligible bootstrap lacks BCVS"
                )

    errors.extend(
        validate_time_order(
            data,
            "evaluated_at",
            "issued_at",
        )
    )

    errors.extend(
        validate_time_order(
            review,
            "last_verified_at",
            "review_due_at",
        )
    )

    applicability = data.get(
        "applicability", {}
    )

    if (
        applicability.get("context_id")
        != data.get("context_id")
    ):

        errors.append(
            "Certificate applicability context mismatch"
        )

    return errors


# ============================================================
# Graph validation
# ============================================================

def validate_graph(
    graph: dict,
    label: str,
) -> list[str]:

    errors = []

    for start in graph:

        visited = set()
        active = set()

        def visit(
            node: Any,
            depth: int,
        ) -> None:

            if node in active:

                raise ValueError(
                    f"{label} cycle detected at {node}"
                )

            if depth > MAX_DEPENDENCY_DEPTH:

                raise ValueError(
                    f"{label} depth limit exceeded"
                )

            if node not in visited:

                visited.add(node)

                if len(visited) > MAX_DEPENDENCY_RECORDS:

                    raise ValueError(
                        f"{label} traversal limit exceeded"
                    )

            active.add(node)

            for target in graph.get(node, []):

                visit(
                    target,
                    depth + 1,
                )

            active.remove(node)

        try:

            visit(start, 0)

        except ValueError as exc:

            errors.append(str(exc))

    return sorted(set(errors))


# ============================================================
# Local fixture validation
# ============================================================

LOCAL_VALIDATORS = {
    "reasoning-object.schema.json":
        validate_reasoning_object,

    "reuse-event.schema.json":
        validate_reuse_event,

    "validation-event.schema.json":
        validate_validation_event,

    "metabolism-event.schema.json":
        validate_metabolism_event,

    "verification-certificate.schema.json":
        validate_certificate,
}


def validate_local_examples(
    examples: dict,
    registries: dict,
    report: ValidationReport,
) -> None:

    print()
    print("L2-L4 — LOCAL FIXTURE VALIDATION")

    for name, data in examples.items():

        schema_name = EXAMPLE_SCHEMA_MAP[name]

        validator = LOCAL_VALIDATORS[
            schema_name
        ]

        try:

            errors = validator(data)

            errors.extend(
                validate_registry_references(
                    data,
                    registries,
                )
            )

        except Exception as exc:

            report.failure(
                "LOCAL_VALIDATION_EXECUTION_ERROR",
                f"{name}: {exc}",
            )

            continue

        if errors:

            for error in errors:

                report.failure(
                    "LOCAL_INTEGRITY_ERROR",
                    f"{name}: {error}",
                )

        else:

            report.success(
                "LOCAL_INTEGRITY_PASS",
                name,
            )


# ============================================================
# Independent negative lifecycle test
# ============================================================

def validate_negative_lifecycle(
    all_examples: dict,
    report: ValidationReport,
) -> None:

    print()
    print("L4 — NEGATIVE LIFECYCLE TESTS")

    for name in EXPECTED_LIFECYCLE_FAILURES:

        data = all_examples.get(name)

        if data is None:

            report.failure(
                "NEGATIVE_FIXTURE_UNAVAILABLE",
                name,
            )

            continue

        try:

            violations = lifecycle_violations(data)

        except Exception as exc:

            report.failure(
                "NEGATIVE_TEST_EXECUTION_ERROR",
                f"{name}: {exc}",
            )

            continue

        detected_codes = {
            code
            for code, _ in violations
        }

        required_codes = {
            "BOOTSTRAP_ACTIVATION_FORBIDDEN",
            "ACTOR_AUTHORIZATION_MISSING",
            "NORMAL_REUSE_PERMISSION_MISSING",
            "UNAUTHORIZED_PERMISSION_ESCALATION",
        }

        missing = required_codes - detected_codes

        if not violations:

            report.failure(
                "INVALID_TRANSITION_ACCEPTED",
                name,
            )

        elif missing:

            report.failure(
                "NEGATIVE_TEST_INCOMPLETE",
                f"{name}: missing violations "
                f"{sorted(missing)}",
            )

        else:

            report.success(
                "EXPECTED_LIFECYCLE_REJECTION",
                f"{name}: {len(violations)} violations",
            )

            for code, message in violations:

                print(
                    f"       {code}: {message}"
                )


# ============================================================
# Formula regression checks
# ============================================================

def validate_formula_regression(
    report: ValidationReport,
) -> None:

    print()
    print("L3 — FORMULA REGRESSION TESTS")

    vectors = (
        (
            "RS-001",
            lambda: calculate_rs(84, 100),
            Decimal("0.84"),
        ),
        (
            "FR-001",
            lambda: calculate_fr(78, 100),
            Decimal("0.78"),
        ),
        (
            "UR-001",
            lambda: calculate_ur(88, 12),
            Decimal("0.88"),
        ),
        (
            "UR-EMPTY",
            lambda: calculate_ur(0, 0),
            None,
        ),
        (
            "UR-UNKNOWN",
            lambda: calculate_ur(None, None),
            None,
        ),
        (
            "VQS-001",
            lambda: calculate_vqs(
                0.84, 0.78, 0.9, 0.88
            ),
            Decimal("0.842"),
        ),
        (
            "VQS-UNKNOWN",
            lambda: calculate_vqs(
                0.84, 0.78, None, 0.88
            ),
            None,
        ),
        (
            "CVS-001",
            lambda: calculate_cvs(
                0.842, 0.95
            ),
            Decimal("0.7999"),
        ),
        (
            "CVS-UNKNOWN",
            lambda: calculate_cvs(
                0.842, None
            ),
            None,
        ),
        (
            "BVQS-001",
            lambda: calculate_bootstrap_vqs(
                0.84, 0.78, 0.9
            ),
            Decimal("0.8325"),
        ),
        (
            "BCVS-001",
            lambda: calculate_cvs(
                0.8325, 0.95
            ),
            Decimal("0.790875"),
        ),
        (
            "BVQS-UNKNOWN",
            lambda: calculate_bootstrap_vqs(
                0.84, 0.78, None
            ),
            None,
        ),
        (
            "STANDARD-AFTER-BOOTSTRAP",
            lambda: calculate_vqs(
                0.84, 0.78, 0.9, 0.8
            ),
            Decimal("0.826"),
        ),
        (
            "STANDARD-CVS-AFTER-BOOTSTRAP",
            lambda: calculate_cvs(
                0.826, 0.95
            ),
            Decimal("0.7847"),
        ),
        (
            "REACTIVATED-VQS",
            lambda: calculate_vqs(
                0.9, 0.84, 0.9, 0.92
            ),
            Decimal("0.886"),
        ),
        (
            "CRITICAL-HIGH-SCORE",
            lambda: calculate_vqs(
                0.98, 0.99, 0.97, 0.98
            ),
            Decimal("0.981"),
        ),
    )

    for name, function, expected in vectors:

        try:

            actual = function()

            if actual == expected:

                report.success(
                    "FORMULA_TEST_PASS",
                    f"{name}: {actual}",
                )

            else:

                report.failure(
                    "FORMULA_TEST_FAIL",
                    f"{name}: expected {expected}, "
                    f"received {actual}",
                )

        except Exception as exc:

            report.failure(
                "FORMULA_EXECUTION_ERROR",
                f"{name}: {exc}",
            )

    negative_vectors = (
        (
            "COUNT-EXCEEDS-DENOMINATOR",
            lambda: calculate_ratio(11, 10),
        ),
        (
            "NEGATIVE-COUNT",
            lambda: calculate_ratio(-1, 10),
        ),
        (
            "BOOLEAN-COUNT",
            lambda: calculate_ratio(True, 10),
        ),
        (
            "INVALID-SCORE",
            lambda: calculate_vqs(
                1.2, 0.8, 0.9, 0.8
            ),
        ),
    )

    for name, function in negative_vectors:

        try:

            function()

        except (ValueError, InvalidOperation):

            report.success(
                "EXPECTED_FORMULA_REJECTION",
                name,
            )

        except Exception as exc:

            report.failure(
                "UNEXPECTED_FORMULA_ERROR",
                f"{name}: {exc}",
            )

        else:

            report.failure(
                "INVALID_FORMULA_INPUT_ACCEPTED",
                name,
            )


# ============================================================
# Cross-file indexes
# ============================================================

@dataclass
class ReferenceIndex:

    assets: dict[str, dict] = field(
        default_factory=dict
    )

    certificates: dict[str, dict] = field(
        default_factory=dict
    )

    events: dict[str, dict] = field(
        default_factory=dict
    )

    event_types: dict[str, str] = field(
        default_factory=dict
    )


def build_reference_index(
    examples: dict,
    report: ValidationReport,
) -> ReferenceIndex:

    index = ReferenceIndex()

    asset_versions = set()

    for name, data in examples.items():

        schema = EXAMPLE_SCHEMA_MAP[name]

        if schema == "reasoning-object.schema.json":

            record_id = data["record_id"]

            version_key = (
                data["asset_id"],
                data["version"],
            )

            if record_id in index.assets:

                report.failure(
                    "DUPLICATE_RECORD_ID",
                    record_id,
                )

                continue

            if version_key in asset_versions:

                report.failure(
                    "DUPLICATE_ASSET_VERSION",
                    str(version_key),
                )

            asset_versions.add(version_key)

            index.assets[record_id] = data

        elif schema == (
            "verification-certificate.schema.json"
        ):

            identity = data["certificate_id"]

            if identity in index.certificates:

                report.failure(
                    "DUPLICATE_CERTIFICATE_ID",
                    identity,
                )

                continue

            index.certificates[identity] = data

        elif "event_id" in data:

            identity = data["event_id"]

            if identity in index.events:

                report.failure(
                    "DUPLICATE_EVENT_ID",
                    identity,
                )

                continue

            index.events[identity] = data
            index.event_types[identity] = schema

    return index


# ============================================================
# Cross-file reference integrity
# ============================================================

def validate_asset_references(
    index: ReferenceIndex,
    report: ValidationReport,
) -> None:

    graph = {}

    for record_id, asset in index.assets.items():

        graph[record_id] = []

        for relationship in asset.get(
            "relationships", []
        ):

            target = relationship.get(
                "target_record_id"
            )

            relation = relationship.get(
                "relation"
            )

            if target not in index.assets:

                report.failure(
                    "UNRESOLVED_ASSET_RELATIONSHIP",
                    f"{record_id} -> {target}",
                )

            elif relation in {
                "depends_on",
                "derived_from",
            }:

                graph[record_id].append(
                    target
                )

        for certificate_id in asset.get(
            "verification_certificate_refs", []
        ):

            certificate = index.certificates.get(
                certificate_id
            )

            if certificate is None:

                report.failure(
                    "UNRESOLVED_ASSET_CERTIFICATE",
                    f"{record_id}: {certificate_id}",
                )

                continue

            if certificate.get(
                "record_id"
            ) != record_id:

                report.failure(
                    "CERTIFICATE_RECORD_MISMATCH",
                    f"{record_id}: {certificate_id}",
                )

            if certificate.get(
                "asset_id"
            ) != asset.get("asset_id"):

                report.failure(
                    "CERTIFICATE_ASSET_MISMATCH",
                    certificate_id,
                )

            if certificate.get(
                "asset_version"
            ) != asset.get("version"):

                report.failure(
                    "CERTIFICATE_VERSION_MISMATCH",
                    certificate_id,
                )

        if asset.get(
            "metabolic_status"
        ) == "active":

            certificates = [
                index.certificates[reference]
                for reference in asset.get(
                    "verification_certificate_refs", []
                )
                if reference in index.certificates
            ]

            eligible = [
                certificate
                for certificate in certificates
                if (
                    certificate.get("record_id")
                    == record_id
                    and certificate.get("asset_id")
                    == asset.get("asset_id")
                    and certificate.get("asset_version")
                    == asset.get("version")
                    and certificate.get("evaluation_mode")
                    == "standard"
                    and certificate.get("decision", {}).get(
                        "status"
                    ) == "eligible"
                    and certificate.get("decision", {}).get(
                        "authorized_reuse_mode"
                    ) == "normal"
                )
            ]

            if not eligible:

                report.failure(
                    "ACTIVE_WITHOUT_ELIGIBLE_CERTIFICATE",
                    record_id,
                )

    for error in validate_graph(
        graph,
        "asset dependency/lineage",
    ):

        report.failure(
            "DEPENDENCY_GRAPH_ERROR",
            error,
        )


def resolve_event_asset(
    event: dict,
    index: ReferenceIndex,
    report: ValidationReport,
) -> dict | None:

    record_id = event.get("record_id")
    event_id = event.get("event_id")

    asset = index.assets.get(record_id)

    if asset is None:

        report.failure(
            "UNRESOLVED_EVENT_RECORD",
            f"{event_id}: {record_id}",
        )

        return None

    if (
        event.get("asset_id") is not None
        and event["asset_id"] != asset["asset_id"]
    ):

        report.failure(
            "EVENT_ASSET_MISMATCH",
            event_id,
        )

    if (
        event.get("asset_version") is not None
        and event["asset_version"] != asset["version"]
    ):

        report.failure(
            "EVENT_VERSION_MISMATCH",
            event_id,
        )

    return asset


def validate_event_references(
    index: ReferenceIndex,
    report: ValidationReport,
) -> None:

    for event_id, event in index.events.items():

        asset = resolve_event_asset(
            event,
            index,
            report,
        )

        schema = index.event_types[event_id]

        if asset is not None:

            step_numbers = {
                step["step_no"]
                for step in asset.get(
                    "reasoning_steps", []
                )
            }

            for component in event.get(
                "component_refs", []
            ):

                if component not in step_numbers:

                    report.failure(
                        "UNRESOLVED_COMPONENT",
                        f"{event_id}: {component}",
                    )

        supersedes = event.get(
            "supersedes_event_id"
        )

        if supersedes:

            original = index.events.get(
                supersedes
            )

            if original is None:

                report.failure(
                    "UNRESOLVED_CORRECTION_REFERENCE",
                    event_id,
                )

            elif (
                original.get("record_id")
                != event.get("record_id")
            ):

                report.failure(
                    "CROSS_RECORD_CORRECTION",
                    event_id,
                )

            elif (
                index.event_types[supersedes]
                != schema
            ):

                report.failure(
                    "CORRECTION_EVENT_TYPE_MISMATCH",
                    event_id,
                )

        if schema == "reuse-event.schema.json":

            certificate_id = event.get(
                "certificate_ref"
            )

            certificate = index.certificates.get(
                certificate_id
            )

            if (
                certificate_id is not None
                and certificate is None
            ):

                report.failure(
                    "UNRESOLVED_REUSE_CERTIFICATE",
                    f"{event_id}: {certificate_id}",
                )

            if event.get("reuse_type") in {
                "full",
                "partial",
            }:

                if certificate is None:

                    report.failure(
                        "EXECUTED_REUSE_WITHOUT_CERTIFICATE",
                        event_id,
                    )

                    continue

                decision = certificate.get(
                    "decision", {}
                )

                if decision.get("status") != "eligible":

                    report.failure(
                        "REUSE_CERTIFICATE_NOT_ELIGIBLE",
                        event_id,
                    )

                if (
                    decision.get("authorized_reuse_mode")
                    != event.get("reuse_mode")
                ):

                    report.failure(
                        "REUSE_CERTIFICATE_MODE_MISMATCH",
                        event_id,
                    )

                if (
                    certificate.get("record_id")
                    != event.get("record_id")
                ):

                    report.failure(
                        "REUSE_CERTIFICATE_RECORD_MISMATCH",
                        event_id,
                    )

                if (
                    certificate.get("context_id")
                    != event.get("context_id")
                ):

                    report.failure(
                        "REUSE_CERTIFICATE_CONTEXT_MISMATCH",
                        event_id,
                    )

                if (
                    certificate.get("policy_id")
                    != event.get("policy_id")
                    or certificate.get("policy_version")
                    != event.get("policy_version")
                ):

                    report.failure(
                        "REUSE_CERTIFICATE_POLICY_MISMATCH",
                        event_id,
                    )

                if (
                    certificate.get("evaluation_basis")
                    != event.get("outcome_basis")
                ):

                    report.failure(
                        "REUSE_EVALUATION_BASIS_MISMATCH",
                        event_id,
                    )

                try:

                    decided_at = parse_datetime(
                        event["decided_at"]
                    )

                    occurred_at = parse_datetime(
                        event["occurred_at"]
                    )

                    issued_at = parse_datetime(
                        certificate["issued_at"]
                    )

                    if issued_at > decided_at:

                        report.failure(
                            "CERTIFICATE_ISSUED_AFTER_DECISION",
                            event_id,
                        )

                    due = certificate.get(
                        "review", {}
                    ).get(
                        "review_due_at"
                    )

                    if due is None:

                        report.failure(
                            "REUSE_CERTIFICATE_DEADLINE_UNKNOWN",
                            event_id,
                        )

                    elif (
                        decided_at >= parse_datetime(due)
                        or occurred_at >= parse_datetime(due)
                    ):

                        report.failure(
                            "REUSE_CERTIFICATE_EXPIRED",
                            event_id,
                        )

                except (
                    ValueError,
                    KeyError,
                ) as exc:

                    report.failure(
                        "REUSE_TEMPORAL_ERROR",
                        f"{event_id}: {exc}",
                    )

        elif schema == "metabolism-event.schema.json":

            reference = event.get(
                "validation_event_ref"
            )

            if reference:

                supporting = index.events.get(
                    reference
                )

                if supporting is None:

                    report.failure(
                        "UNRESOLVED_SUPPORTING_VALIDATION",
                        event_id,
                    )

                elif (
                    index.event_types[reference]
                    != "validation-event.schema.json"
                    or supporting.get("record_id")
                    != event.get("record_id")
                ):

                    report.failure(
                        "SUPPORTING_VALIDATION_MISMATCH",
                        event_id,
                    )

            certificate_id = event.get(
                "payload", {}
            ).get(
                "certificate_ref"
            )

            if (
                certificate_id
                and certificate_id not in index.certificates
            ):

                report.failure(
                    "UNRESOLVED_METABOLISM_CERTIFICATE",
                    f"{event_id}: {certificate_id}",
                )

            if event.get("authorization_ref"):

                report.failure(
                    "AUTHORIZATION_NOT_RESOLVED",
                    f"{event_id}: external authorization "
                    "resolution is not implemented",
                )


# ============================================================
# Certificate observation references
# ============================================================

def validate_certificate_references(
    index: ReferenceIndex,
    report: ValidationReport,
) -> None:

    for certificate_id, certificate in (
        index.certificates.items()
    ):

        record_id = certificate.get(
            "record_id"
        )

        asset = index.assets.get(record_id)

        if asset is None:

            report.failure(
                "UNRESOLVED_CERTIFICATE_RECORD",
                f"{certificate_id}: {record_id}",
            )

        elif (
            certificate.get("asset_id")
            != asset.get("asset_id")
            or certificate.get("asset_version")
            != asset.get("version")
        ):

            report.failure(
                "CERTIFICATE_ASSET_IDENTITY_MISMATCH",
                certificate_id,
            )

        provenance = certificate.get(
            "provenance", {}
        )

        evaluation_basis = certificate.get(
            "evaluation_basis"
        )

        cutoff = parse_datetime(
            certificate["evaluated_at"]
        )

        totals = {
            "reproduction_trials": 0,
            "successful_reproductions": 0,
            "falsification_trials": 0,
            "survived_falsification_trials": 0,
            "successful_usage": 0,
            "failed_usage": 0,
        }

        resolved_categories = set()
        populations = set()

        validation_refs = provenance.get(
            "validation_event_refs", []
        )

        usage_refs = provenance.get(
            "usage_event_refs", []
        )

        all_refs = (
            list(validation_refs)
            + list(usage_refs)
        )

        duplicates = find_duplicates(
            all_refs
        )

        if duplicates:

            report.failure(
                "DUPLICATE_CERTIFICATE_OBSERVATION",
                f"{certificate_id}: {duplicates}",
            )

        for reference in set(all_refs):

            event = index.events.get(reference)

            if event is None:

                report.failure(
                    "UNRESOLVED_CERTIFICATE_OBSERVATION",
                    f"{certificate_id}: {reference}",
                )

                continue

            expected_schema = (
                "validation-event.schema.json"
                if reference in validation_refs
                else "reuse-event.schema.json"
            )

            if index.event_types[reference] != expected_schema:

                report.failure(
                    "OBSERVATION_EVENT_TYPE_MISMATCH",
                    reference,
                )

                continue

            if (
                event.get("record_id") != record_id
                or event.get("context_id")
                != certificate.get("context_id")
            ):

                report.failure(
                    "OBSERVATION_SCOPE_MISMATCH",
                    reference,
                )

                continue

            if (
                event.get("policy_id")
                != certificate.get("policy_id")
                or event.get("policy_version")
                != certificate.get("policy_version")
            ):

                report.failure(
                    "OBSERVATION_POLICY_MISMATCH",
                    reference,
                )

                continue

            if (
                parse_datetime(
                    event["occurred_at"]
                ) > cutoff
                or parse_datetime(
                    event["recorded_at"]
                ) > cutoff
            ):

                report.failure(
                    "OBSERVATION_AFTER_CUTOFF",
                    reference,
                )

                continue

            superseding = [
                candidate
                for candidate in index.events.values()
                if (
                    candidate.get("supersedes_event_id")
                    == reference
                    and parse_datetime(
                        candidate["recorded_at"]
                    ) <= cutoff
                )
            ]

            if superseding:

                report.failure(
                    "SUPERSEDED_OBSERVATION_SELECTED",
                    reference,
                )

                continue

            if expected_schema == (
                "validation-event.schema.json"
            ):

                payload = event.get("payload", {})

                if payload.get(
                    "outcome_basis"
                ) != evaluation_basis:

                    report.failure(
                        "OBSERVATION_BASIS_MISMATCH",
                        reference,
                    )

                    continue

                event_type = event.get(
                    "event_type"
                )

                if event_type in {
                    "reproduction",
                    "falsification",
                }:

                    if event.get("result") not in {
                        "pass",
                        "fail",
                    }:

                        report.failure(
                            "UNRESOLVED_TRIAL_OBSERVATION",
                            reference,
                        )

                        continue

                    population = payload.get(
                        "observation_population", {}
                    )

                    population_id = population.get(
                        "population_id"
                    )

                    if not population_id:

                        report.failure(
                            "OBSERVATION_POPULATION_ID_MISSING",
                            reference,
                        )

                        continue

                    population_key = (
                        event_type,
                        population_id,
                    )

                    if population_key in populations:

                        report.failure(
                            "DUPLICATE_OBSERVATION_POPULATION",
                            reference,
                        )

                        continue

                    populations.add(
                        population_key
                    )

                    valid = event.get(
                        "valid_trials"
                    )

                    successful = event.get(
                        "successful_trials"
                    )

                    if valid is None or successful is None:

                        report.failure(
                            "OBSERVATION_COUNTS_MISSING",
                            reference,
                        )

                        continue

                    if event_type == "reproduction":

                        totals[
                            "reproduction_trials"
                        ] += valid

                        totals[
                            "successful_reproductions"
                        ] += successful

                        resolved_categories.update({
                            "reproduction_trials",
                            "successful_reproductions",
                        })

                    else:

                        totals[
                            "falsification_trials"
                        ] += valid

                        totals[
                            "survived_falsification_trials"
                        ] += successful

                        resolved_categories.update({
                            "falsification_trials",
                            "survived_falsification_trials",
                        })

                if (
                    event.get(
                        "critical_falsification"
                    ) is True
                    and certificate.get(
                        "decision", {}
                    ).get(
                        "status"
                    ) == "eligible"
                ):

                    report.failure(
                        "CRITICAL_OBSERVATION_IGNORED",
                        certificate_id,
                    )

            else:

                if (
                    event.get("certificate_ref")
                    == certificate_id
                ):

                    report.failure(
                        "CIRCULAR_CERTIFICATE_AUTHORIZATION",
                        reference,
                    )

                    continue

                if (
                    event.get("outcome_basis")
                    != evaluation_basis
                    or event.get("reuse_type") != "full"
                ):

                    report.failure(
                        "USAGE_OBSERVATION_INELIGIBLE",
                        reference,
                    )

                    continue

                if event.get("reuse_mode") == "evaluation":

                    # Evaluation usage requires explicit policy
                    # and cohort authorization resolution.
                    # This script cannot establish either.

                    report.failure(
                        "EVALUATION_COHORT_NOT_RESOLVED",
                        reference,
                    )

                    continue

                previous_certificate = (
                    index.certificates.get(
                        event.get("certificate_ref")
                    )
                )

                if (
                    previous_certificate is None
                    or previous_certificate.get(
                        "decision", {}
                    ).get("status") != "eligible"
                    or previous_certificate.get(
                        "decision", {}
                    ).get(
                        "authorized_reuse_mode"
                    ) != event.get("reuse_mode")
                ):

                    report.failure(
                        "USAGE_OBSERVATION_AUTHORIZATION_INVALID",
                        reference,
                    )

                    continue

                if event.get("outcome") == "success":

                    totals["successful_usage"] += 1

                elif event.get("outcome") == "failure":

                    totals["failed_usage"] += 1

                else:
                    continue

                resolved_categories.update({
                    "successful_usage",
                    "failed_usage",
                })

        observations = certificate.get(
            "observations", {}
        )

        for key, total in totals.items():

            declared = observations.get(key)

            if key in resolved_categories:

                if declared != total:

                    report.failure(
                        "CERTIFICATE_OBSERVATION_COUNT_MISMATCH",
                        f"{certificate_id}: {key}, "
                        f"declared={declared}, resolved={total}",
                    )

            elif declared is not None and declared > 0:

                report.failure(
                    "UNSUPPORTED_OBSERVATION_COUNT",
                    f"{certificate_id}: {key}={declared}",
                )

        population = provenance.get(
            "observation_population", {}
        )

        if certificate.get(
            "decision", {}
        ).get(
            "status"
        ) == "eligible":

            materialized = (
                population.get("population_complete")
                is True
                or population.get("actual_population_complete")
                is True
            )

            if not materialized:

                report.failure(
                    "ELIGIBLE_CERTIFICATE_POPULATION_INCOMPLETE",
                    certificate_id,
                )

        for reference in provenance.get(
            "supersedes_certificate_refs", []
        ):

            original = index.certificates.get(
                reference
            )

            if original is None:

                report.failure(
                    "UNRESOLVED_SUPERSEDED_CERTIFICATE",
                    f"{certificate_id}: {reference}",
                )

            elif (
                original.get("record_id")
                != record_id
            ):

                report.failure(
                    "CROSS_RECORD_CERTIFICATE_SUPERSESSION",
                    certificate_id,
                )

            elif (
                parse_datetime(
                    original["issued_at"]
                )
                >= parse_datetime(
                    certificate["issued_at"]
                )
            ):

                report.failure(
                    "CERTIFICATE_SUPERSESSION_ORDER_INVALID",
                    certificate_id,
                )


# ============================================================
# Critical finding protection references
# ============================================================

def validate_critical_protection(
    index: ReferenceIndex,
    report: ValidationReport,
) -> None:

    for event_id, event in index.events.items():

        if index.event_types[event_id] != (
            "validation-event.schema.json"
        ):
            continue

        if event.get(
            "critical_falsification"
        ) is not True:
            continue

        affected_scope = event.get(
            "payload", {}
        ).get(
            "affected_scope", {}
        )

        matching = []

        for protective_id, protective in (
            index.events.items()
        ):

            if index.event_types[protective_id] != (
                "metabolism-event.schema.json"
            ):
                continue

            payload = protective.get(
                "payload", {}
            )

            if (
                protective.get("record_id")
                == event.get("record_id")
                and protective.get("validation_event_ref")
                == event_id
                and payload.get("restriction_action")
                == "block"
                and payload.get("priority_class")
                == "P0"
            ):

                matching.append(protective)

        if not matching:

            report.failure(
                "CRITICAL_PROTECTION_EVENT_UNRESOLVED",
                event_id,
            )

            continue

        covered = any(
            protective.get(
                "payload", {}
            ).get(
                "restriction_scope"
            ) == affected_scope
            or protective.get(
                "payload", {}
            ).get(
                "restriction_scope", {}
            ).get(
                "scope_type"
            ) == "asset-wide"
            for protective in matching
        )

        if not covered:

            report.failure(
                "CRITICAL_PROTECTION_SCOPE_INSUFFICIENT",
                event_id,
            )


# ============================================================
# Integration validation coordinator
# ============================================================

def validate_integration(
    examples: dict,
    report: ValidationReport,
) -> None:

    print()
    print("L5-L6 — INTEGRATION VALIDATION")

    before = report.failed

    index = build_reference_index(
        examples,
        report,
    )

    print(
        f"Indexed assets       : "
        f"{len(index.assets)}"
    )

    print(
        f"Indexed certificates : "
        f"{len(index.certificates)}"
    )

    print(
        f"Indexed events       : "
        f"{len(index.events)}"
    )

    checks = (
        validate_asset_references,
        validate_event_references,
        validate_certificate_references,
        validate_critical_protection,
    )

    for check in checks:

        try:

            check(index, report)

        except Exception as exc:

            report.failure(
                "INTEGRATION_EXECUTION_ERROR",
                f"{check.__name__}: {exc}",
            )

    # This is a static reference validator.
    # It does not reconstruct transactional state history.

    report.warning(
        "STATE_HISTORY_REPLAY_NOT_IMPLEMENTED",
        "Historical revisions require independent "
        "event replay and database testing",
    )

    report.warning(
        "TRANSACTION_ATOMICITY_NOT_VERIFIED",
        "Cross-file references do not prove atomic "
        "database commits",
    )

    if report.failed == before:

        report.success(
            "STATIC_INTEGRATION_PASS",
            "Implemented cross-file checks passed",
        )


# ============================================================
# Simulation boundary reporting
# ============================================================

def report_simulation_boundaries(
    examples: dict,
    report: ValidationReport,
) -> None:

    print()
    print("SIMULATION BOUNDARY")

    synthetic_count = 0

    for name, data in examples.items():

        metadata = data.get("metadata", {})

        synthetic = (
            metadata.get("synthetic") is True
            or data.get("evaluation_basis") == "simulation"
            or data.get("outcome_basis") == "simulation"
            or data.get("payload", {}).get(
                "outcome_basis"
            ) == "simulation"
            or data.get("payload", {}).get(
                "transition_basis"
            ) == "simulation"
        )

        if synthetic:
            synthetic_count += 1

    print(
        f"Synthetic positive fixtures: "
        f"{synthetic_count}"
    )

    if not any(
        finding["code"] == "NO_OPERATIONAL_AUTHORIZATION"
        for finding in report.findings
    ):
        report.warning(
            "NO_OPERATIONAL_AUTHORIZATION",
            "Passing static validation does not authorize "
            "execution, reuse, activation, or invalidation",
        )


# ============================================================
# Command-line interface
# ============================================================

def parse_arguments() -> argparse.Namespace:

    parser = argparse.ArgumentParser(
        description=(
            "Validate Reasoning Asset Store "
            "repository fixtures."
        )
    )

    parser.add_argument(
        "--mode",
        choices=(
            "fixture",
            "integration",
            "all",
        ),
        default="fixture",
        help=(
            "Validation mode. Integration includes "
            "fixture prerequisites. Default: fixture."
        ),
    )

    parser.add_argument(
        "--report",
        type=Path,
        default=None,
        help="Export validation results as JSON.",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"RAS Validator {VERSION}",
    )

    parser.add_argument(
        "--release",
        action="store_true",
        help="Require a validated integration manifest.",
    )

    args = parser.parse_args()

    if args.release and args.mode == "fixture":
        parser.error("--release requires --mode integration or --mode all")

    return args


def main() -> int:

    args = parse_arguments()

    report = ValidationReport()

    print("=" * 64)
    print("REASONING ASSET STORE")
    print(f"Repository Validator v{VERSION}")
    print(f"Mode: {args.mode}")
    print(f"Root: {ROOT}")
    print("=" * 64)

    validate_repository(report)

    validators = load_validators(report)

    registries = load_registries(report)

    all_examples, valid_examples = load_examples(
        validators,
        report,
    )

    validate_local_examples(
        valid_examples,
        registries,
        report,
    )

    validate_negative_lifecycle(
        all_examples,
        report,
    )

    validate_formula_regression(report)

    if args.mode in {
        "integration",
        "all",
    }:

        print()
        print("L5-L6 — MANIFEST-DRIVEN INTEGRATION VALIDATION")

        try:
            if __package__:
                from .validate_integration import validate_manifest_integration
            else:
                from validate_integration import validate_manifest_integration
        except (ImportError, SyntaxError) as exc:
            report.failure("INTEGRATION_MODULE_LOAD_ERROR", str(exc))
        else:
            validate_manifest_integration(
                report,
                root=ROOT,
                release=args.release,
            )

    report_simulation_boundaries(
        valid_examples,
        report,
    )

    report.summary()

    if args.report is not None:

        try:

            report.export(args.report)

            print(
                f"Report exported: {args.report}"
            )

        except OSError as exc:

            print(
                f"[ERROR] Report export failed: {exc}"
            )

            return 2

    return 1 if report.failed else 0


if __name__ == "__main__":

    sys.exit(main())
