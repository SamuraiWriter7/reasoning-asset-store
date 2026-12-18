#!/usr/bin/env python3

"""
Reasoning Asset Store (RAS)
JSON Schema and Structural Integrity Tests

Version: 0.1.0
Organization: Kazene Research Institute

Test coverage:
- JSON Schema definitions
- Registered reference fixtures
- Expected negative fixtures
- Required properties
- Identifier integrity
- Numerical boundaries
- Observation consistency
- State compatibility
- Certificate mode separation
- Critical falsification
- Lifecycle transition constraints
- Registry identity integrity
- Simulation-only authorization schema
- Strict JSON parsing

These tests verify structural constraints.

Schema conformance does not establish empirical validity,
operational authorization, or database transaction safety.
"""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest

from pathlib import Path
from typing import Any

from jsonschema import (
Draft202012Validator,
FormatChecker,
)

# ============================================================

# Repository configuration

# ============================================================

ROOT = Path(__file__).resolve().parents[1]

SCHEMA_DIR = ROOT / "schemas"
EXAMPLE_DIR = ROOT / "examples"
REGISTRY_DIR = ROOT / "registry"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate import (
EXAMPLE_SCHEMA_MAP,
EXPECTED_SCHEMA_FAILURES,
load_json,
registry_entries,
validate_reasoning_object,
validate_reuse_event,
validate_validation_event,
validate_certificate,
lifecycle_violations,
)

SCHEMA_NAMES = (
"reasoning-object.schema.json",
"reuse-event.schema.json",
"validation-event.schema.json",
"metabolism-event.schema.json",
"verification-certificate.schema.json",
"simulation-authorization.schema.json",
)

REQUIRED_NEGATIVE_FIXTURES = {
"invalid-entry.json",
"invalid-transition.json",
}

EXPECTED_EXAMPLE_COUNT = 25

# ============================================================

# Shared test utilities

# ============================================================

class SchemaTestCase(unittest.TestCase):

    @classmethod
    def setUpClass(cls) -> None:

        cls.schemas = {}
        cls.validators = {}
        cls.examples = {}

        for name in SCHEMA_NAMES:

            path = SCHEMA_DIR / name

            if not path.is_file():

                raise FileNotFoundError(
                    f"Required schema missing: {path}"
                )

            schema = load_json(path)

            Draft202012Validator.check_schema(
                schema
            )

            cls.schemas[name] = schema

            cls.validators[name] = (
                Draft202012Validator(
                    schema,
                    format_checker=FormatChecker(),
                )
            )

        for name in EXAMPLE_SCHEMA_MAP:

            path = EXAMPLE_DIR / name

            if not path.is_file():

                raise FileNotFoundError(
                    f"Required fixture missing: {path}"
                )

            cls.examples[name] = load_json(
                path
            )

    def fixture(
        self,
        name: str,
    ) -> dict:

        return copy.deepcopy(
            self.examples[name]
        )

    def schema_errors(
        self,
        schema_name: str,
        data: Any,
    ) -> list:

        return list(
            self.validators[
                schema_name
            ].iter_errors(data)
        )

    def assert_schema_valid(
        self,
        schema_name: str,
        data: Any,
    ) -> None:

        errors = self.schema_errors(
            schema_name,
            data,
        )

        messages = []

        for error in errors:

            path = ".".join(
                str(part)
                for part in error.absolute_path
            ) or "$"

            messages.append(
                f"{path}: {error.message}"
            )

        self.assertFalse(
            errors,
            "\n".join(messages),
        )

    def assert_schema_invalid(
        self,
        schema_name: str,
        data: Any,
    ) -> None:

        errors = self.schema_errors(
            schema_name,
            data,
        )

        self.assertTrue(
            errors,
            f"Invalid input was accepted by {schema_name}",
        )

    def assert_fixture_valid(
        self,
        name: str,
        data: dict,
    ) -> None:

        self.assert_schema_valid(
            EXAMPLE_SCHEMA_MAP[name],
            data,
        )

    def assert_fixture_invalid(
        self,
        name: str,
        data: dict,
    ) -> None:

        self.assert_schema_invalid(
            EXAMPLE_SCHEMA_MAP[name],
            data,
        )

    def assert_mutation_rejected(
        self,
        fixture_name: str,
        mutate,
    ) -> None:

        self.assert_schema_mutation_rejected(
            EXAMPLE_SCHEMA_MAP[fixture_name],
            self.fixture(fixture_name),
            mutate,
        )

    def assert_schema_mutation_rejected(
        self,
        schema_name: str,
        original: dict,
        mutate,
    ) -> None:

        # A negative mutation must start from a valid
        # baseline. Otherwise an unrelated schema error
        # could produce a false-positive test result.
        self.assert_schema_valid(schema_name, original)

        modified = copy.deepcopy(original)
        mutate(modified)

        # Python considers True == 1 and False == 0.
        # JSON serialization preserves the difference in types,
        # and sorting keys prevents key ordering from counting
        # as a meaningful mutation.
        self.assertNotEqual(
            json.dumps(original, sort_keys=True),
            json.dumps(modified, sort_keys=True),
            "Mutation did not change the fixture's JSON representation",
        )

        self.assert_schema_invalid(schema_name, modified)

# ============================================================

# 1. Repository and schema definition tests

# ============================================================

class TestSchemaDefinitions(SchemaTestCase):

    def test_all_six_schemas_exist(self):

        expected = set(SCHEMA_NAMES)
        actual = {
            path.name
            for path in SCHEMA_DIR.glob("*.schema.json")
        }

        self.assertEqual(len(expected), 6)
        self.assertEqual(set(self.schemas), expected)
        self.assertEqual(actual, expected)

    def test_schema_definitions_are_valid(self):

        for name, schema in self.schemas.items():

            with self.subTest(schema=name):

                Draft202012Validator.check_schema(
                    schema
                )

    def test_schema_root_is_object(self):

        for name, schema in self.schemas.items():

            with self.subTest(schema=name):

                self.assertEqual(
                    schema.get("type"),
                    "object",
                )

    def test_schema_identifiers_are_unique(self):

        identities = [
            schema["$id"]
            for schema in self.schemas.values()
            if "$id" in schema
        ]

        self.assertEqual(
            len(identities),
            len(set(identities)),
        )

    def test_non_object_documents_are_rejected(self):

        invalid_documents = (
            None,
            [],
            "invalid",
            123,
            True,
        )

        for name in SCHEMA_NAMES:

            for document in invalid_documents:

                with self.subTest(
                    schema=name,
                    document=document,
                ):

                    self.assert_schema_invalid(
                        name,
                        document,
                    )

# ============================================================

# Simulation authorization schema tests

# ============================================================

class TestSimulationAuthorizationSchema(SchemaTestCase):

    schema_name = "simulation-authorization.schema.json"

    def authorization_fixture(self) -> dict:
        # Keep integration fixtures outside examples and its count.
        return load_json(
            ROOT / "integration" / "authorizations"
            / "critical-protection-authorization.json"
        )

    def assert_authorization_mutation_rejected(self, mutate) -> None:
        self.assert_schema_mutation_rejected(
            self.schema_name,
            self.authorization_fixture(),
            mutate,
        )

    def test_simulation_authorization_fixture(self):
        self.assert_schema_valid(
            self.schema_name,
            self.authorization_fixture(),
        )

    def test_required_authorization_properties(self):
        for name in self.schemas[self.schema_name]["required"]:
            with self.subTest(property=name):
                self.assert_authorization_mutation_rejected(
                    lambda data: data.pop(name)
                )

    def test_unknown_authorization_property(self):
        self.assert_authorization_mutation_rejected(
            lambda data: data.update(unregistered_authority=True)
        )

    def test_non_simulation_basis_rejected(self):
        self.assert_authorization_mutation_rejected(
            lambda data: data.update(authorization_basis="empirical")
        )

    def test_other_authorized_operations_rejected(self):
        for operation in ("activation", "permission_change", "reuse"):
            with self.subTest(operation=operation):
                self.assert_authorization_mutation_rejected(
                    lambda data: data.update(authorized_operation=operation)
                )

    def test_operational_authority_and_permission_escalation_rejected(self):
        fields = (
            "operational_authorization_granted",
            "operational_execution_authorized",
            "operational_reuse_authorized",
            "operational_state_mutation_allowed",
            "operational_database_import_allowed",
            "allow_content_mutation",
            "allow_permission_escalation",
            "allow_restriction_release",
            "allow_automatic_activation",
            "allow_asset_deletion",
            "allow_cross_scenario_use",
            "allow_authority_delegation",
        )
        for name in fields:
            for value in (True, 0):
                with self.subTest(property=name, value=value):
                    self.assert_authorization_mutation_rejected(
                        lambda data: data.update({name: value})
                    )

    def test_authorized_asset_version_must_be_positive_integer(self):
        for value in (0, -1, True, 1.5):
            with self.subTest(version=value):
                self.assert_authorization_mutation_rejected(
                    lambda data: data.update(authorized_asset_version=value)
                )

    def test_critical_protection_scope_cannot_be_narrowed(self):
        for changes in (
            {"scope_type": "context"},
            {"context_id": "CTX-001"},
            {"component_refs": ["CMP-001"]},
        ):
            with self.subTest(changes=changes):
                self.assert_authorization_mutation_rejected(
                    lambda data: data["authorized_scope"].update(changes)
                )

    def test_revocation_fields_must_match_grant_status(self):
        self.assert_authorization_mutation_rejected(
            lambda data: data.update(authorization_status="revoked")
        )
        self.assert_authorization_mutation_rejected(
            lambda data: data.update(revoked_at="2026-12-16T03:30:00Z")
        )

    def test_revoked_record_can_be_structurally_valid(self):
        # Schema validity never means a revoked grant is usable.
        # The integration validator enforces authorization resolution.
        data = self.authorization_fixture()
        data.update(
            authorization_status="revoked",
            revoked_at="2026-12-16T03:30:00Z",
        )
        self.assert_schema_valid(self.schema_name, data)

    def test_invalid_authorization_timestamp(self):
        self.assert_authorization_mutation_rejected(
            lambda data: data.update(issued_at="not-a-timestamp")
        )

# ============================================================

# 2. Reference fixture tests

# ============================================================

class TestReferenceFixtures(SchemaTestCase):

    def test_expected_fixture_count(self):

        self.assertEqual(
            len(EXAMPLE_SCHEMA_MAP),
            EXPECTED_EXAMPLE_COUNT,
        )

    def test_expected_negative_fixture_configuration(self):

        self.assertEqual(
            set(EXPECTED_SCHEMA_FAILURES),
            REQUIRED_NEGATIVE_FIXTURES,
        )

    def test_all_fixtures_have_registered_schemas(self):

        for name, schema_name in (
            EXAMPLE_SCHEMA_MAP.items()
        ):

            with self.subTest(fixture=name):

                self.assertIn(
                    schema_name,
                    self.validators,
                )

    def test_positive_fixtures_pass_schema(self):

        for name, data in self.examples.items():

            if name in EXPECTED_SCHEMA_FAILURES:
                continue

            with self.subTest(fixture=name):

                self.assert_fixture_valid(
                    name,
                    data,
                )

    def test_negative_fixtures_fail_schema(self):

        for name in REQUIRED_NEGATIVE_FIXTURES:

            with self.subTest(fixture=name):

                self.assert_fixture_invalid(
                    name,
                    self.fixture(name),
                )

    def test_positive_record_ids_are_unique(self):

        record_ids = []

        for name, data in self.examples.items():

            if name in EXPECTED_SCHEMA_FAILURES:
                continue

            if EXAMPLE_SCHEMA_MAP[name] != (
                "reasoning-object.schema.json"
            ):
                continue

            record_ids.append(
                data["record_id"]
            )

        self.assertEqual(
            len(record_ids),
            len(set(record_ids)),
        )

    def test_positive_asset_versions_are_unique(self):

        versions = []

        for name, data in self.examples.items():

            if name in EXPECTED_SCHEMA_FAILURES:
                continue

            if EXAMPLE_SCHEMA_MAP[name] != (
                "reasoning-object.schema.json"
            ):
                continue

            versions.append((
                data["asset_id"],
                data["version"],
            ))

        self.assertEqual(
            len(versions),
            len(set(versions)),
        )

    def test_positive_event_ids_are_unique(self):

        identities = [
            data["event_id"]
            for name, data in self.examples.items()
            if name not in EXPECTED_SCHEMA_FAILURES
            and "event_id" in data
        ]

        self.assertEqual(
            len(identities),
            len(set(identities)),
        )

    def test_certificate_ids_are_unique(self):

        identities = [
            data["certificate_id"]
            for name, data in self.examples.items()
            if EXAMPLE_SCHEMA_MAP[name]
            == "verification-certificate.schema.json"
        ]

        self.assertEqual(
            len(identities),
            len(set(identities)),
        )

# ============================================================

# 3. Required property tests

# ============================================================

class TestRequiredProperties(SchemaTestCase):

    BASELINE_FIXTURES = {
        "reasoning-object.schema.json":
            "reasoning.json",

        "reuse-event.schema.json":
            "full-reuse.json",

        "validation-event.schema.json":
            "validation-event.json",

        "metabolism-event.schema.json":
            "metabolism-event.json",

        "verification-certificate.schema.json":
            "verification-certificate.json",
    }

    def test_required_root_properties(self):

        for schema_name, fixture_name in (
            self.BASELINE_FIXTURES.items()
        ):

            schema = self.schemas[
                schema_name
            ]

            required = schema.get(
                "required", []
            )

            self.assertTrue(
                required,
                f"No required fields: {schema_name}",
            )

            original = self.fixture(
                fixture_name
            )

            self.assert_schema_valid(
                schema_name,
                original,
            )

            for key in required:

                with self.subTest(
                    schema=schema_name,
                    field=key,
                ):

                    self.assertIn(
                        key,
                        original,
                    )

                    modified = copy.deepcopy(
                        original
                    )

                    del modified[key]

                    self.assert_schema_invalid(
                        schema_name,
                        modified,
                    )

# ===========================================================

# 4. Reasoning object schema tests

# ============================================================

class TestReasoningObjectSchema(SchemaTestCase):

    def test_record_id_format(self):

        self.assert_mutation_rejected(
            "reasoning.json",
            lambda data: data.update(
                record_id="not-a-valid-uuid"
            ),
        )

    def test_asset_id_format(self):

        self.assert_mutation_rejected(
            "reasoning.json",
            lambda data: data.update(
                asset_id="invalid-asset"
            ),
        )

    def test_version_must_be_positive(self):

        for version in (0, -1, True, 1.5):

            with self.subTest(version=version):

                self.assert_mutation_rejected(
                    "reasoning.json",
                    lambda data: data.update(
                        version=version
                    ),
                )

    def test_unknown_reasoning_type(self):

        self.assert_mutation_rejected(
            "reasoning.json",
            lambda data: data.update(
                type="undefined-type"
            ),
        )

    def test_empty_title_rejected(self):

        self.assert_mutation_rejected(
            "reasoning.json",
            lambda data: data.update(
                title=""
            ),
        )

    def test_confidence_boundaries(self):

        for confidence in (
            0,
            0.5,
            1,
            None,
        ):

            with self.subTest(
                confidence=confidence
            ):

                data = self.fixture(
                    "reasoning.json"
                )

                data["confidence"] = confidence

                self.assert_fixture_valid(
                    "reasoning.json",
                    data,
                )

    def test_invalid_confidence(self):

        for confidence in (
            -0.01,
            1.01,
            True,
            "0.8",
        ):

            with self.subTest(
                confidence=confidence
            ):

                self.assert_mutation_rejected(
                    "reasoning.json",
                    lambda data: data.update(
                        confidence=confidence
                    ),
                )

    def test_negative_state_revision(self):

        self.assert_mutation_rejected(
            "reasoning.json",
            lambda data: data.update(
                state_revision=-1
            ),
        )

    def test_unknown_validation_status(self):

        self.assert_mutation_rejected(
            "reasoning.json",
            lambda data: data.update(
                validation_status="approved"
            ),
        )

    def test_expired_is_not_metabolic_status(self):

        self.assert_mutation_rejected(
            "active-asset.json",
            lambda data: data.update(
                metabolic_status="expired"
            ),
        )

    def test_candidate_cannot_be_active(self):

        self.assert_mutation_rejected(
            "candidate-asset.json",
            lambda data: data.update(
                metabolic_status="active"
            ),
        )

    def test_active_requires_normal_permission(self):

        def mutate(data):

            data["permissions"][
                "normal_reuse"
            ] = False

        self.assert_mutation_rejected(
            "active-asset.json",
            mutate,
        )

    def test_active_cannot_have_pending_global_review(self):

        def mutate(data):

            data["review"][
                "review_required"
            ] = True

        self.assert_mutation_rejected(
            "active-asset.json",
            mutate,
        )

    def test_verified_requires_certificate_reference(self):

        self.assert_mutation_rejected(
            "active-asset.json",
            lambda data: data.update(
                verification_certificate_refs=[]
            ),
        )

    def test_finalized_asset_requires_reasoning_steps(self):

        self.assert_mutation_rejected(
            "reasoning.json",
            lambda data: data.update(
                reasoning_steps=[]
            ),
        )

    def test_finalized_asset_requires_structural_dna(self):

        def mutate(data):

            data["structural_dna"][
                "process"
            ] = None

        self.assert_mutation_rejected(
            "reasoning.json",
            mutate,
        )

    def test_invalid_evidence_level(self):

        def mutate(data):

            data["evidence"][0][
                "level"
            ] = "E9"

        self.assert_mutation_rejected(
            "reasoning.json",
            mutate,
        )

    def test_invalid_timestamp(self):

        # jsonschema silently ignores formats for which its
        # optional checker dependencies are not installed.
        # Fail explicitly instead of accepting malformed dates.
        self.assertTrue(
            "date-time" in FormatChecker().checkers,
            'Install date-time format support: '
            'python -m pip install "jsonschema[format]>=4.18,<5"',
        )

        self.assert_mutation_rejected(
            "reasoning.json",
            lambda data: data.update(
                created_at="not-a-timestamp"
            ),
        )

# ============================================================

# 5. Reasoning object semantic integrity

# ============================================================

class TestReasoningObjectIntegrity(SchemaTestCase):

    def test_positive_objects_have_local_integrity(self):

        for name, data in self.examples.items():

            if name in EXPECTED_SCHEMA_FAILURES:
                continue

            if EXAMPLE_SCHEMA_MAP[name] != (
                "reasoning-object.schema.json"
            ):
                continue

            with self.subTest(fixture=name):

                errors = validate_reasoning_object(
                    data
                )

                self.assertFalse(
                    errors,
                    "\n".join(errors),
                )

    def test_duplicate_assumption_identifier(self):

        data = self.fixture(
            "reasoning.json"
        )

        assumptions = data[
            "structural_dna"
        ]["assumptions"]

        assumptions.append(
            copy.deepcopy(assumptions[0])
        )

        errors = validate_reasoning_object(
            data
        )

        self.assertTrue(
            any(
                "Duplicate assumption_id" in error
                for error in errors
            ),
            errors,
        )

    def test_duplicate_step_number(self):

        data = self.fixture(
            "reasoning.json"
        )

        data["reasoning_steps"].append(
            copy.deepcopy(
                data["reasoning_steps"][0]
            )
        )

        errors = validate_reasoning_object(
            data
        )

        self.assertTrue(
            any(
                "Duplicate step_no" in error
                for error in errors
            ),
            errors,
        )

    def test_unknown_assumption_reference(self):

        data = self.fixture(
            "reasoning.json"
        )

        data["reasoning_steps"][0][
            "assumption_refs"
        ].append(
            "A-UNRESOLVED"
        )

        errors = validate_reasoning_object(
            data
        )

        self.assertTrue(
            any(
                "unknown assumption" in error
                for error in errors
            ),
            errors,
        )

    def test_unknown_evidence_reference(self):

        data = self.fixture(
            "reasoning.json"
        )

        data["reasoning_steps"][0][
            "evidence_refs"
        ].append(
            "E-UNRESOLVED"
        )

        errors = validate_reasoning_object(
            data
        )

        self.assertTrue(
            any(
                "unknown evidence" in error
                for error in errors
            ),
            errors,
        )

    def test_unknown_evidence_source(self):

        data = self.fixture(
            "reasoning.json"
        )

        data["evidence"][0][
            "source_refs"
        ].append(
            "SOURCE-UNRESOLVED"
        )

        errors = validate_reasoning_object(
            data
        )

        self.assertTrue(
            any(
                "unknown source" in error
                for error in errors
            ),
            errors,
        )

    def test_self_referential_relationship(self):

        data = self.fixture(
            "reasoning.json"
        )

        data["relationships"].append({
            "relation": "depends_on",
            "target_record_id": data["record_id"],
        })

        errors = validate_reasoning_object(
            data
        )

        self.assertTrue(
            any(
                "Self-referential" in error
                for error in errors
            ),
            errors,
        )

    def test_timestamp_order(self):

        data = self.fixture(
            "reasoning.json"
        )

        data["updated_at"] = (
            "2000-01-01T00:00:00Z"
        )

        errors = validate_reasoning_object(
            data
        )

        self.assertTrue(
            any(
                "updated_at" in error
                for error in errors
            ),
            errors,
        )

# ============================================================

# 6. Reuse event tests

# ============================================================

class TestReuseEventSchema(SchemaTestCase):

    def test_full_reuse_has_no_component_selection(self):

        self.assert_mutation_rejected(
            "full-reuse.json",
            lambda data: data.update(
                component_refs=[1]
            ),
        )

    def test_partial_reuse_requires_components(self):

        self.assert_mutation_rejected(
            "partial-reuse.json",
            lambda data: data.update(
                component_refs=[]
            ),
        )

    def test_duplicate_component_references(self):

        self.assert_mutation_rejected(
            "partial-reuse.json",
            lambda data: data.update(
                component_refs=[1, 1]
            ),
        )

    def test_nonpositive_component_reference(self):

        for components in (
            [0],
            [-1],
            [True],
        ):

            with self.subTest(
                components=components
            ):

                self.assert_mutation_rejected(
                    "partial-reuse.json",
                    lambda data: data.update(
                        component_refs=components
                    ),
                )

    def test_rejected_request_has_unknown_outcome(self):

        self.assert_mutation_rejected(
            "rejected-reuse.json",
            lambda data: data.update(
                outcome="success"
            ),
        )

    def test_executed_reuse_requires_certificate(self):

        self.assert_mutation_rejected(
            "full-reuse.json",
            lambda data: data.update(
                certificate_ref=None
            ),
        )

    def test_executed_reuse_requires_revision(self):

        self.assert_mutation_rejected(
            "full-reuse.json",
            lambda data: data.update(
                decision_state_revision=None
            ),
        )

    def test_negative_resource_cost(self):

        for key in (
            "baseline_cost",
            "actual_cost",
        ):

            with self.subTest(field=key):

                self.assert_mutation_rejected(
                    "full-reuse.json",
                    lambda data: data.update({
                        key: -1
                    }),
                )

    def test_known_cost_requires_accounting_context(self):

        self.assert_mutation_rejected(
            "full-reuse.json",
            lambda data: data.update(
                accounting_context=None
            ),
        )

    def test_unknown_cost_remains_permitted(self):

        data = self.fixture(
            "full-reuse.json"
        )

        data["baseline_cost"] = None
        data["actual_cost"] = None

        self.assert_fixture_valid(
            "full-reuse.json",
            data,
        )

    def test_reuse_outcome_basis_must_be_resolved(self):

        data = self.fixture(
            "full-reuse.json"
        )

        data["outcome_basis"] = "unknown"

        errors = validate_reuse_event(
            data
        )

        self.assertTrue(
            any(
                "known basis" in error
                for error in errors
            ),
            errors,
        )

    def test_reuse_temporal_order(self):

        data = self.fixture(
            "full-reuse.json"
        )

        data["recorded_at"] = (
            "2000-01-01T00:00:00Z"
        )

        errors = validate_reuse_event(
            data
        )

        self.assertTrue(
            errors
        )

# ============================================================

# 7. Validation event tests

# ============================================================

class TestValidationEventSchema(SchemaTestCase):

    def test_negative_trial_count(self):

        self.assert_mutation_rejected(
            "validation-event.json",
            lambda data: data.update(
                valid_trials=-1
            ),
        )

    def test_observation_counts_must_be_paired(self):

        self.assert_mutation_rejected(
            "validation-event.json",
            lambda data: data.update(
                successful_trials=None
            ),
        )

    def test_success_count_cannot_exceed_trials(self):

        data = self.fixture(
            "validation-event.json"
        )

        data["valid_trials"] = 10
        data["successful_trials"] = 11

        errors = validate_validation_event(
            data
        )

        self.assertTrue(
            any(
                "Numerator exceeds denominator"
                in error
                for error in errors
            ),
            errors,
        )

    def test_passing_falsification_cannot_be_critical(self):

        self.assert_mutation_rejected(
            "falsification-event.json",
            lambda data: data.update(
                critical_falsification=True
            ),
        )

    def test_critical_event_requires_affected_scope(self):

        def mutate(data):

            del data["payload"][
                "affected_scope"
            ]

        self.assert_mutation_rejected(
            "critical-falsification.json",
            mutate,
        )

    def test_critical_event_requires_evidence(self):

        def mutate(data):

            data["payload"][
                "evidence_refs"
            ] = []

        self.assert_mutation_rejected(
            "critical-falsification.json",
            mutate,
        )

    def test_critical_event_requires_reason(self):

        def mutate(data):

            del data["payload"][
                "criticality_reason"
            ]

        self.assert_mutation_rejected(
            "critical-falsification.json",
            mutate,
        )

    def test_criticality_is_not_overridden_by_high_fr(self):

        data = self.fixture(
            "critical-falsification.json"
        )

        self.assertEqual(
            data["valid_trials"],
            100,
        )

        self.assertEqual(
            data["successful_trials"],
            99,
        )

        self.assertIs(
            data["critical_falsification"],
            True,
        )

        self.assertEqual(
            data["result"],
            "fail",
        )

        self.assert_fixture_valid(
            "critical-falsification.json",
            data,
        )

    def test_simulated_critical_event_is_not_empirical(self):

        data = self.fixture(
            "critical-falsification.json"
        )

        self.assertEqual(
            data["payload"]["outcome_basis"],
            "simulation",
        )

        self.assertIs(
            data["metadata"][
                "simulation_boundary"
            ][
                "operational_state_mutation_allowed"
            ],
            False,
        )

# ============================================================

# 8. Metabolism event tests

# ============================================================

class TestMetabolismEventSchema(SchemaTestCase):

    def test_negative_revision_is_rejected(self):

        self.assert_mutation_rejected(
            "metabolism-event.json",
            lambda data: data.update(
                previous_state_revision=-1
            ),
        )

    def test_unknown_metabolism_event_type(self):

        self.assert_mutation_rejected(
            "metabolism-event.json",
            lambda data: data.update(
                event_type="delete-asset"
            ),
        )

    def test_revision_must_increment_by_one(self):

        data = self.fixture(
            "metabolism-event.json"
        )

        data["new_state_revision"] = (
            data["previous_state_revision"] + 2
        )

        codes = {
            code
            for code, _ in lifecycle_violations(data)
        }

        self.assertIn(
            "REVISION_INCREMENT_INVALID",
            codes,
        )

    def test_restriction_block_requires_identity(self):

        def mutate(data):

            del data["payload"][
                "restriction_id"
            ]

        self.assert_mutation_rejected(
            "metabolism-event.json",
            mutate,
        )

    def test_restriction_block_requires_scope(self):

        def mutate(data):

            del data["payload"][
                "restriction_scope"
            ]

        self.assert_mutation_rejected(
            "metabolism-event.json",
            mutate,
        )

    def test_context_scope_requires_context(self):

        def mutate(data):

            data["payload"][
                "restriction_scope"
            ]["context_id"] = None

        self.assert_mutation_rejected(
            "metabolism-event.json",
            mutate,
        )

    def test_scoped_review_can_preserve_active_state(self):

        data = self.fixture(
            "metabolism-event.json"
        )

        self.assertEqual(
            data["previous_metabolic_status"],
            "active",
        )

        self.assertEqual(
            data["new_metabolic_status"],
            "active",
        )

        self.assertEqual(
            data["payload"][
                "restriction_scope"
            ]["scope_type"],
            "context",
        )

        errors = lifecycle_violations(
            data
        )

        self.assertFalse(
            errors,
            errors,
        )

    def test_asset_wide_block_cannot_preserve_active(self):

        data = self.fixture(
            "metabolism-event.json"
        )

        data["payload"][
            "restriction_scope"
        ] = {
            "scope_type": "asset-wide",
            "context_id": None,
            "component_refs": [],
            "description": "Test global block.",
        }

        codes = {
            code
            for code, _ in lifecycle_violations(data)
        }

        self.assertIn(
            "GLOBAL_BLOCK_ACTIVE_CONFLICT",
            codes,
        )

    def test_bootstrap_activation_is_rejected(self):

        data = self.fixture(
            "invalid-transition.json"
        )

        codes = {
            code
            for code, _ in lifecycle_violations(data)
        }

        required = {
            "BOOTSTRAP_ACTIVATION_FORBIDDEN",
            "ACTOR_AUTHORIZATION_MISSING",
            "SUPPORTING_VALIDATION_EVENT_MISSING",
            "NORMAL_REUSE_PERMISSION_MISSING",
            "UNAUTHORIZED_PERMISSION_ESCALATION",
        }

        self.assertTrue(
            required.issubset(codes),
            f"Missing violations: {required - codes}",
        )

    def test_negative_transition_is_not_committed(self):

        data = self.fixture(
            "invalid-transition.json"
        )

        expected = data["metadata"][
            "expected_atomicity"
        ]

        self.assertIs(
            expected["event_commit_allowed"],
            False,
        )

        self.assertEqual(
            expected["state_revision_increment"],
            0,
        )

        # These assertions check the fixture's expected
        # behavior. Actual rollback is tested separately
        # against PostgreSQL.

# ============================================================

# 9. Verification certificate tests

# ===========================================================

class TestVerificationCertificateSchema(SchemaTestCase):

    def test_invalid_score_boundaries(self):

        for score in (
            -0.01,
            1.01,
            True,
            "0.84",
        ):

            with self.subTest(score=score):

                def mutate(data):

                    data["scores"][
                        "reproducibility"
                    ] = score

                self.assert_mutation_rejected(
                    "verification-certificate.json",
                    mutate,
                )

    def test_unknown_scores_are_permitted(self):

        data = self.fixture(
            "insufficient-evidence.json"
        )

        self.assertIsNone(
            data["scores"]["evidence_quality"]
        )

        self.assertIsNone(
            data["scores"][
                "verification_quality_score"
            ]
        )

        self.assertIsNone(
            data["scores"][
                "current_validity_score"
            ]
        )

        self.assert_fixture_valid(
            "insufficient-evidence.json",
            data,
        )

    def test_standard_certificate_excludes_bootstrap_scores(self):

        def mutate(data):

            data["scores"][
                "bootstrap_verification_quality_score"
            ] = 0.8325

        self.assert_mutation_rejected(
            "verification-certificate.json",
            mutate,
        )

    def test_bootstrap_certificate_excludes_standard_scores(self):

        def mutate(data):

            data["scores"][
                "verification_quality_score"
            ] = 0.8325

        self.assert_mutation_rejected(
            "bootstrap-evaluation.json",
            mutate,
        )

    def test_bootstrap_usage_reliability_must_be_null(self):

        def mutate(data):

            data["scores"][
                "usage_reliability"
            ] = 0

        self.assert_mutation_rejected(
            "bootstrap-evaluation.json",
            mutate,
        )

    def test_bootstrap_cannot_grant_normal_reuse(self):

        def mutate(data):

            data["decision"][
                "authorized_reuse_mode"
            ] = "normal"

        self.assert_mutation_rejected(
            "bootstrap-evaluation.json",
            mutate,
        )

    def test_bootstrap_requires_dormant_state(self):

        self.assert_mutation_rejected(
            "bootstrap-evaluation.json",
            lambda data: data.update(
                metabolic_status="active"
            ),
        )

    def test_bootstrap_requires_zero_resolved_outcomes(self):

        def mutate(data):

            data["observations"][
                "successful_usage"
            ] = 1

        self.assert_mutation_rejected(
            "bootstrap-evaluation.json",
            mutate,
        )

    def test_eligible_certificate_cannot_have_failed_gate(self):

        def mutate(data):

            data["hard_gates"][
                "required_evidence"
            ] = "fail"

        self.assert_mutation_rejected(
            "bootstrap-evaluation.json",
            mutate,
        )

    def test_eligible_certificate_cannot_have_unknown_gate(self):

        def mutate(data):

            data["hard_gates"][
                "required_dependencies"
            ] = "unknown"

        self.assert_mutation_rejected(
            "bootstrap-evaluation.json",
            mutate,
        )

    def test_eligible_certificate_cannot_have_critical_finding(self):

        def mutate(data):

            data["hard_gates"][
                "critical_falsification"
            ] = True

        self.assert_mutation_rejected(
            "bootstrap-evaluation.json",
            mutate,
        )

    def test_eligible_certificate_requires_completed_review(self):

        def mutate(data):

            data["review"][
                "review_required"
            ] = True

        self.assert_mutation_rejected(
            "bootstrap-evaluation.json",
            mutate,
        )

    def test_deferred_certificate_cannot_grant_reuse(self):

        data = self.fixture(
            "verification-certificate.json"
        )

        data["decision"][
            "authorized_reuse_mode"
        ] = "normal"

        errors = validate_certificate(
            data
        )

        self.assertIn(
            "Noneligible certificate grants reuse",
            errors,
        )

    def test_certificate_score_arithmetic(self):

        for name in (
            "verification-certificate.json",
            "insufficient-evidence.json",
            "bootstrap-evaluation.json",
        ):

            with self.subTest(fixture=name):

                errors = validate_certificate(
                    self.fixture(name)
                )

                self.assertFalse(
                    errors,
                    errors,
                )

    def test_incorrect_bootstrap_score_detected(self):

        data = self.fixture(
            "bootstrap-evaluation.json"
        )

        data["scores"][
            "bootstrap_current_validity_score"
        ] = 0.99

        errors = validate_certificate(
            data
        )

        self.assertTrue(
            any(
                "bootstrap_current_validity_score"
                in error
                for error in errors
            ),
            errors,
        )

    def test_missing_inputs_cannot_produce_standard_vqs(self):

        data = self.fixture(
            "insufficient-evidence.json"
        )

        data["scores"][
            "verification_quality_score"
        ] = 0.875

        errors = validate_certificate(
            data
        )

        self.assertTrue(
            any(
                "verification_quality_score"
                in error
                for error in errors
            ),
            errors,
        )

    def test_certificate_context_mismatch(self):

        data = self.fixture(
            "bootstrap-evaluation.json"
        )

        data["applicability"][
            "context_id"
        ] = "CTX-UNRELATED"

        errors = validate_certificate(
            data
        )

        self.assertIn(
            "Certificate applicability context mismatch",
            errors,
        )

# ============================================================

# 10. Registry tests

# ============================================================

class TestRegistryIntegrity(unittest.TestCase):

    CONFIGURATIONS = {
        "verification-policies.json": (
            "policies",
        ),

        "formula-profiles.json": (
            "profiles",
            "formula_profiles",
        ),

        "evidence-profiles.json": (
            "profiles",
            "evidence_profiles",
        ),
    }

    @staticmethod
    def identity(entry: dict) -> tuple:

        identifier = (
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

        return identifier, version

    def test_registries_exist_and_are_nonempty(self):

        for name, keys in (
            self.CONFIGURATIONS.items()
        ):

            with self.subTest(registry=name):

                document = load_json(
                    REGISTRY_DIR / name
                )

                self.assertIsInstance(
                    document,
                    dict,
                )

                entries = registry_entries(
                    document,
                    keys,
                )

                self.assertTrue(
                    entries
                )

    def test_registry_identity_version_pairs(self):

        for name, keys in (
            self.CONFIGURATIONS.items()
        ):

            with self.subTest(registry=name):

                document = load_json(
                    REGISTRY_DIR / name
                )

                entries = registry_entries(
                    document,
                    keys,
                )

                identities = []

                for entry in entries:

                    identifier, version = (
                        self.identity(entry)
                    )

                    self.assertIsInstance(
                        identifier,
                        str,
                    )

                    self.assertIsInstance(
                        version,
                        str,
                    )

                    self.assertTrue(
                        identifier.strip()
                    )

                    self.assertTrue(
                        version.strip()
                    )

                    identities.append(
                        (identifier, version)
                    )

                self.assertEqual(
                    len(identities),
                    len(set(identities)),
                )

    def test_default_policy_exists(self):

        document = load_json(
            REGISTRY_DIR
            / "verification-policies.json"
        )

        entries = registry_entries(
            document,
            ("policies",),
        )

        identities = {
            self.identity(entry)
            for entry in entries
        }

        self.assertIn(
            ("VGS-DEFAULT-001", "0.1.0"),
            identities,
        )

    def test_required_formula_profiles_exist(self):

        document = load_json(
            REGISTRY_DIR
            / "formula-profiles.json"
        )

        entries = registry_entries(
            document,
            (
                "profiles",
                "formula_profiles",
            ),
        )

        identities = {
            self.identity(entry)
            for entry in entries
        }

        required = {
            ("vqs-weighted-v0.1", "0.1.0"),
            ("vqs-bootstrap-v0.1", "0.1.0"),
        }

        self.assertTrue(
            required.issubset(identities),
            f"Missing profiles: {required - identities}",
        )

    def test_default_evidence_profile_exists(self):

        document = load_json(
            REGISTRY_DIR
            / "evidence-profiles.json"
        )

        entries = registry_entries(
            document,
            (
                "profiles",
                "evidence_profiles",
            ),
        )

        identities = {
            self.identity(entry)
            for entry in entries
        }

        self.assertIn(
            ("empirical-default-v0.1", "0.1.0"),
            identities,
        )

# ============================================================

# 11. Strict JSON parsing tests

# ============================================================

class TestStrictJSONParsing(unittest.TestCase):

    def load_text(
        self,
        text: str,
    ) -> Any:

        with tempfile.TemporaryDirectory() as directory:

            path = (
                Path(directory)
                / "temporary.json"
            )

            path.write_text(
                text,
                encoding="utf-8",
            )

            return load_json(path)

    def test_valid_json_document(self):

        result = self.load_text(
            '{"value": 1, "unknown": null}'
        )

        self.assertEqual(
            result,
            {
                "value": 1,
                "unknown": None,
            },
        )

    def test_duplicate_keys_are_rejected(self):

        with self.assertRaises(ValueError):

            self.load_text(
                '{"value": 1, "value": 2}'
            )

    def test_nested_duplicate_keys_are_rejected(self):

        with self.assertRaises(ValueError):

            self.load_text(
                '{"outer": {"value": 1, "value": 2}}'
            )

    def test_nan_is_rejected(self):

        with self.assertRaises(ValueError):

            self.load_text(
                '{"score": NaN}'
            )

    def test_infinity_is_rejected(self):

        for value in (
            "Infinity",
            "-Infinity",
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.load_text(
                        '{"score": ' + value + '}'
                    )

    def test_malformed_json_is_rejected(self):

        with self.assertRaises(ValueError):

            self.load_text(
                '{"value": }'
            )

# ============================================================

# Test entry point

# ============================================================

if __name__ == "__main__":

    unittest.main(verbosity=2)

