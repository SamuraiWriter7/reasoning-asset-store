#!/usr/bin/env python3

"""
Reasoning Asset Store (RAS)
Reasoning Reuse Eligibility Tests

Version: 0.1.0
Organization: Kazene Research Institute

Coverage:
    - Full and partial reuse
    - Component dependency closure
    - Mandatory gate enforcement
    - Certificate identity and validity
    - Critical falsification
    - Scoped restrictions
    - Bootstrap boundaries
    - Runtime dependency resolution
    - Resource efficiency calculations
    - Operational authorization boundaries

All positive eligibility scenarios use isolated,
synthetic, in-memory test data.

No test issues an authoritative certificate,
executes a reasoning asset, or modifies a database.
"""

from __future__ import annotations

import copy
import json
import sys
import unittest

from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


# ============================================================
# Repository configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate import (
    load_json,
    validate_certificate,
    validate_reasoning_object,
)

from scripts.evaluate_reuse import (
    ReuseRequest,
    ReuseDecision,
    RuntimeAssessment,
    RepositoryIndex,
    ReuseEvaluationError,
    DependencyResolutionError,
    evaluate_reuse,
    resolve_component_closure,
    restriction_overlaps,
    certificate_numeric_assessment,
    evaluate_resource_efficiency,
)


EXAMPLE_DIR = ROOT / "examples"

NOW = datetime(
    2026,
    12,
    16,
    1,
    40,
    tzinfo=timezone.utc,
)

RECORD_ID = (
    "10000000-0000-4000-8000-000000000021"
)

ASSET_ID = (
    "20000000-0000-4000-8000-000000000021"
)

DEPENDENCY_RECORD_ID = (
    "10000000-0000-4000-8000-000000000081"
)

DEPENDENCY_ASSET_ID = (
    "20000000-0000-4000-8000-000000000081"
)

CERTIFICATE_ID = "VGS-UNIT-TEST-001"

DEPENDENCY_CERTIFICATE_ID = (
    "VGS-UNIT-TEST-DEPENDENCY-001"
)

CONTEXT_ID = "CTX-001"

POLICY_ID = "VGS-DEFAULT-001"

POLICY_VERSION = "0.1.0"


# ============================================================
# Synthetic component dependency graph
# ============================================================

COMPONENT_GRAPH = {
    1: [],
    2: [1],
    3: [2],
    4: [2, 3],
    5: [4],
    6: [3, 4, 5],
    7: [6],
    8: [6, 7],
}


# ============================================================
# Synthetic fixture construction
# ============================================================

def build_test_asset() -> dict:

    asset = copy.deepcopy(
        load_json(
            EXAMPLE_DIR / "active-asset.json"
        )
    )

    asset.update({
        "record_id": RECORD_ID,
        "asset_id": ASSET_ID,
        "version": 1,
        "validation_status": "verified",
        "metabolic_status": "active",
        "state_revision": 5,
        "relationships": [],
        "verification_certificate_refs": [
            CERTIFICATE_ID
        ],
    })

    asset["permissions"].update({
        "normal_reuse": True,
        "evaluation_reuse": True,
        "partial_reuse": True,
        "attribution_required": True,
    })

    asset["review"].update({
        "review_required": False,
        "last_verified_at":
            "2026-12-16T01:20:00Z",
        "review_due_at":
            "2027-12-16T01:20:00Z",
    })

    asset["applicability"]["context_refs"] = [
        CONTEXT_ID
    ]

    asset["applicability"][
        "excluded_contexts"
    ] = []

    asset["metadata"] = {
        "synthetic": True,
        "fixture_type":
            "isolated-reuse-unit-test",
        "operational_admission_allowed":
            False,
    }

    return asset


def build_test_certificate() -> dict:

    certificate = copy.deepcopy(
        load_json(
            EXAMPLE_DIR
            / "verification-certificate.json"
        )
    )

    certificate.update({
        "certificate_id": CERTIFICATE_ID,
        "record_id": RECORD_ID,
        "asset_id": ASSET_ID,
        "asset_version": 1,
        "context_id": CONTEXT_ID,

        "evaluation_mode": "standard",
        "evaluation_basis": "simulation",

        "evaluation_profile":
            "empirical-default-v0.1",

        "formula_profile":
            "vqs-weighted-v0.1",

        "formula_version": "0.1.0",

        "policy_id": POLICY_ID,
        "policy_version": POLICY_VERSION,

        "validation_status": "verified",
        "metabolic_status": "dormant",

        "evaluated_state_revision": 3,

        "evaluated_at":
            "2026-12-16T01:19:00Z",

        "issued_at":
            "2026-12-16T01:20:00Z",

        "experimental": True,
    })

    certificate["hard_gates"] = {
        "structural_integrity": "pass",
        "mandatory_assumptions": "pass",
        "required_dependencies": "pass",
        "reuse_permission": "pass",
        "required_evidence": "pass",
        "required_observations": "pass",
        "blocking_restriction": "pass",
        "critical_falsification": False,
        "mandatory_review_pending": False,
    }

    certificate["scores"] = {
        "reproducibility": 0.84,
        "falsification_resistance": 0.78,
        "evidence_quality": 0.90,
        "usage_reliability": 0.88,
        "verification_quality_score": 0.842,
        "context_compatibility": 0.95,
        "current_validity_score": 0.7999,
        "bootstrap_verification_quality_score": None,
        "bootstrap_current_validity_score": None,
    }

    certificate["observations"] = {
        "reproduction_trials": 100,
        "successful_reproductions": 84,
        "falsification_trials": 100,
        "survived_falsification_trials": 78,
        "successful_usage": 88,
        "failed_usage": 12,
        "unknown_usage": 0,
        "rejected_usage": 0,
    }

    certificate["review"] = {
        "review_required": False,
        "last_verified_at":
            "2026-12-16T01:20:00Z",
        "review_due_at":
            "2027-12-16T01:20:00Z",
    }

    certificate["decision"] = {
        "verification_result": "pass",
        "status": "eligible",
        "authorized_reuse_mode": "normal",

        "scope": {
            "scope_type": "context",
            "context_id": CONTEXT_ID,
            "component_refs": [],
            "description":
                "Isolated synthetic full-asset coverage.",
        },

        "reason_codes": [
            "SYNTHETIC_UNIT_TEST"
        ],

        "recommended_validation_status":
            "verified",

        "recommended_metabolic_status":
            "dormant",
    }

    certificate["applicability"].update({
        "context_id": CONTEXT_ID,
        "component_refs": [],
        "excluded_contexts": [],
    })

    certificate["provenance"][
        "observation_population"
    ] = {
        "population_id":
            "POP-UNIT-TEST-001",

        "population_complete": False,

        "usage_population_known_empty":
            False,

        "synthetic": True,
    }

    certificate["metadata"] = {
        "synthetic": True,
        "fixture_type":
            "isolated-reuse-unit-test",

        "observations_materialized":
            False,

        "operational_authorization_allowed":
            False,
    }

    return certificate


def build_runtime(
    record_id: str = RECORD_ID,
    revision: int = 5,
    context_id: str = CONTEXT_ID,
) -> RuntimeAssessment:

    return RuntimeAssessment(
        record_id=record_id,
        context_id=context_id,
        state_revision=revision,
        assessed_at=NOW,

        mandatory_assumptions="pass",

        dependency_status="pass",

        context_compatibility=Decimal(
            "0.95"
        ),

        structural_integrity="pass",

        evidence_sufficiency="pass",

        observation_integrity="pass",

        current_policy_resolved=True,

        certificate_history_resolved=True,

        certificate_current=True,

        critical_falsification=False,

        restrictions_complete=True,

        open_restrictions=[],

        component_graph_resolved=True,

        component_graph=copy.deepcopy(
            COMPONENT_GRAPH
        ),

        bootstrap_cohort_current=True,

        evaluation_scope_authorized=True,

        evaluation_budget_available=True,

        evaluation_stop_condition_reached=False,
    )


def build_bootstrap_certificate() -> dict:

    certificate = build_test_certificate()

    certificate["evaluation_mode"] = (
        "bootstrap"
    )

    certificate["formula_profile"] = (
        "vqs-bootstrap-v0.1"
    )

    certificate["validation_status"] = (
        "verified"
    )

    certificate["metabolic_status"] = (
        "dormant"
    )

    certificate["observations"].update({
        "successful_usage": 0,
        "failed_usage": 0,
        "unknown_usage": 0,
        "rejected_usage": 0,
    })

    certificate["scores"].update({
        "usage_reliability": None,

        "verification_quality_score":
            None,

        "current_validity_score":
            None,

        "bootstrap_verification_quality_score":
            0.8325,

        "bootstrap_current_validity_score":
            0.790875,
    })

    certificate["decision"][
        "authorized_reuse_mode"
    ] = "evaluation"

    certificate["provenance"][
        "observation_population"
    ][
        "usage_population_known_empty"
    ] = True

    return certificate


# ============================================================
# Shared test case
# ============================================================

class ReuseTestCase(unittest.TestCase):

    def setUp(self):

        self.asset = build_test_asset()

        self.certificate = (
            build_test_certificate()
        )

        self.runtime = build_runtime()

        self.index = RepositoryIndex(
            assets={
                RECORD_ID: self.asset
            },

            certificates={
                CERTIFICATE_ID:
                    self.certificate
            },

            metabolism_events={},
        )

        self.runtime_assessments = {
            RECORD_ID: self.runtime
        }

        self.request = ReuseRequest(
            record_id=RECORD_ID,
            context_id=CONTEXT_ID,
            reuse_mode="normal",
            environment="simulation",
            expected_state_revision=5,
            evaluation_at=NOW,
        )

        self.assertFalse(
            validate_reasoning_object(
                self.asset
            ),
            "Synthetic asset baseline is invalid.",
        )

        self.assertFalse(
            validate_certificate(
                self.certificate
            ),
            "Synthetic certificate baseline is invalid.",
        )

    def evaluate(
        self,
        request=None,
        runtime_assessments=None,
    ) -> ReuseDecision:

        return evaluate_reuse(
            request=(
                self.request
                if request is None
                else request
            ),

            index=self.index,

            runtime_assessments=(
                self.runtime_assessments
                if runtime_assessments is None
                else runtime_assessments
            ),
        )

    def assert_reason(
        self,
        decision: ReuseDecision,
        expected: str,
    ):

        codes = {
            finding.code
            for finding in decision.findings
        }

        self.assertIn(
            expected,
            codes,
            f"Detected reason codes: {sorted(codes)}",
        )

    def assert_eligible(
        self,
        decision: ReuseDecision,
        reuse_type: str = "full",
    ):

        self.assertEqual(
            decision.decision_status,
            "eligible",
            decision.to_dict(),
        )

        self.assertEqual(
            decision.reuse_type,
            reuse_type,
        )

        self.assertIs(
            decision.to_dict()[
                "operational_execution_authorized"
            ],
            False,
        )

    def assert_rejected(
        self,
        decision: ReuseDecision,
        reason: str,
    ):

        self.assertEqual(
            decision.decision_status,
            "rejected",
            decision.to_dict(),
        )

        self.assert_reason(
            decision,
            reason,
        )

    def assert_deferred(
        self,
        decision: ReuseDecision,
        reason: str,
    ):

        self.assertEqual(
            decision.decision_status,
            "deferred",
            decision.to_dict(),
        )

        self.assert_reason(
            decision,
            reason,
        )

    def add_dependency(self):

        dependency = copy.deepcopy(
            self.asset
        )

        dependency.update({
            "record_id":
                DEPENDENCY_RECORD_ID,

            "asset_id":
                DEPENDENCY_ASSET_ID,

            "relationships": [],

            "verification_certificate_refs": [
                DEPENDENCY_CERTIFICATE_ID
            ],
        })

        certificate = copy.deepcopy(
            self.certificate
        )

        certificate.update({
            "record_id":
                DEPENDENCY_RECORD_ID,

            "asset_id":
                DEPENDENCY_ASSET_ID,

            "certificate_id":
                DEPENDENCY_CERTIFICATE_ID,
        })

        self.index.assets[
            DEPENDENCY_RECORD_ID
        ] = dependency

        self.index.certificates[
            DEPENDENCY_CERTIFICATE_ID
        ] = certificate

        self.runtime_assessments[
            DEPENDENCY_RECORD_ID
        ] = build_runtime(
            record_id=DEPENDENCY_RECORD_ID
        )

        self.asset["relationships"].append({
            "relation": "depends_on",

            "target_record_id":
                DEPENDENCY_RECORD_ID,
        })

        return dependency


# ============================================================
# 1. Full reuse
# ============================================================

class TestFullReuse(ReuseTestCase):

    def test_full_reuse_is_eligible_in_simulation(self):

        decision = self.evaluate()

        self.assert_eligible(decision)

        self.assertEqual(
            decision.resolved_components,
            list(range(1, 9)),
        )

    def test_full_reuse_preserves_attribution(self):

        decision = self.evaluate()

        self.assertIs(
            decision.attribution_required,
            True,
        )

    def test_full_reuse_does_not_execute_asset(self):

        output = self.evaluate().to_dict()

        self.assertIs(
            output["execution_performed"],
            False,
        )

        self.assertEqual(
            output["outcome"],
            "unknown",
        )

    def test_evaluation_does_not_mutate_inputs(self):

        before_asset = copy.deepcopy(
            self.asset
        )

        before_certificate = copy.deepcopy(
            self.certificate
        )

        before_runtime = copy.deepcopy(
            self.runtime
        )

        self.evaluate()

        self.assertEqual(
            self.asset,
            before_asset,
        )

        self.assertEqual(
            self.certificate,
            before_certificate,
        )

        self.assertEqual(
            self.runtime,
            before_runtime,
        )

    def test_decision_output_is_json_serializable(self):

        output = self.evaluate().to_dict()

        encoded = json.dumps(
            output,
            allow_nan=False,
        )

        self.assertEqual(
            json.loads(encoded),
            output,
        )


# ============================================================
# 2. Partial reuse and component closure
# ============================================================

class TestPartialReuse(ReuseTestCase):

    def test_partial_reuse_resolves_dependency_closure(self):

        request = replace(
            self.request,
            component_refs=(4,),
        )

        decision = self.evaluate(
            request=request
        )

        self.assert_eligible(
            decision,
            reuse_type="partial",
        )

        self.assertEqual(
            decision.resolved_components,
            [1, 2, 3, 4],
        )

    def test_partial_reuse_permission_denied(self):

        self.asset["permissions"][
            "partial_reuse"
        ] = False

        decision = self.evaluate(
            request=replace(
                self.request,
                component_refs=(4,),
            )
        )

        self.assert_rejected(
            decision,
            "PARTIAL_REUSE_PERMISSION_DENIED",
        )

    def test_unknown_component_is_rejected(self):

        decision = self.evaluate(
            request=replace(
                self.request,
                component_refs=(999,),
            )
        )

        self.assert_rejected(
            decision,
            "UNKNOWN_REQUESTED_COMPONENT",
        )

    def test_unknown_component_graph_defers_reuse(self):

        self.runtime.component_graph_resolved = False

        decision = self.evaluate(
            request=replace(
                self.request,
                component_refs=(4,),
            )
        )

        self.assert_deferred(
            decision,
            "COMPONENT_DEPENDENCY_GRAPH_UNRESOLVED",
        )

    def test_incomplete_graph_defers_partial_reuse(self):

        del self.runtime.component_graph[1]

        decision = self.evaluate(
            request=replace(
                self.request,
                component_refs=(4,),
            )
        )

        self.assert_deferred(
            decision,
            "COMPONENT_CLOSURE_UNRESOLVED",
        )

    def test_component_cycle_is_detected(self):

        graph = copy.deepcopy(
            COMPONENT_GRAPH
        )

        graph[1] = [4]

        with self.assertRaises(
            DependencyResolutionError
        ):

            resolve_component_closure(
                (4,),
                self.asset,
                graph,
            )

    def test_shared_dependencies_are_deduplicated(self):

        closure = resolve_component_closure(
            (3, 4),
            self.asset,
            COMPONENT_GRAPH,
        )

        self.assertEqual(
            closure,
            [1, 2, 3, 4],
        )

    def test_transitive_component_closure(self):

        closure = resolve_component_closure(
            (8,),
            self.asset,
            COMPONENT_GRAPH,
        )

        self.assertEqual(
            closure,
            list(range(1, 9)),
        )

    def test_component_certificate_blocks_full_reuse(self):

        self.certificate["decision"]["scope"] = {
            "scope_type": "component",
            "context_id": CONTEXT_ID,
            "component_refs": [1, 2, 3, 4],
            "description": "Component test scope.",
        }

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "COMPONENT_CERTIFICATE_FULL_REUSE_FORBIDDEN",
        )

    def test_component_scope_must_cover_entire_closure(self):

        self.certificate["decision"]["scope"] = {
            "scope_type": "component",
            "context_id": CONTEXT_ID,
            "component_refs": [4],
            "description": "Insufficient component scope.",
        }

        decision = self.evaluate(
            request=replace(
                self.request,
                component_refs=(4,),
            )
        )

        self.assert_rejected(
            decision,
            "CERTIFICATE_COMPONENT_SCOPE_EXCEEDED",
        )

    def test_component_scope_can_cover_partial_reuse(self):

        self.certificate["decision"]["scope"] = {
            "scope_type": "component",
            "context_id": CONTEXT_ID,
            "component_refs": [1, 2, 3, 4],
            "description": "Complete component closure.",
        }

        decision = self.evaluate(
            request=replace(
                self.request,
                component_refs=(4,),
            )
        )

        self.assert_eligible(
            decision,
            reuse_type="partial",
        )


# ============================================================
# 3. Asset state and permissions
# ============================================================

class TestAssetState(ReuseTestCase):

    def test_normal_permission_denial(self):

        self.asset["permissions"][
            "normal_reuse"
        ] = False

        self.assert_rejected(
            self.evaluate(),
            "NORMAL_REUSE_PERMISSION_DENIED",
        )

    def test_dormant_asset_requires_activation(self):

        self.asset["metabolic_status"] = (
            "dormant"
        )

        self.assert_deferred(
            self.evaluate(),
            "ACTIVATION_REQUIRED",
        )

    def test_stale_asset_requires_reevaluation(self):

        self.asset["metabolic_status"] = (
            "stale"
        )

        self.assert_deferred(
            self.evaluate(),
            "ASSET_REEVALUATION_REQUIRED",
        )

    def test_inactive_prohibited_states(self):

        for state in (
            "deprecated",
            "archived",
            "obsolete",
        ):

            with self.subTest(state=state):

                self.asset[
                    "metabolic_status"
                ] = state

                self.assert_rejected(
                    self.evaluate(),
                    "METABOLIC_STATE_BLOCKS_REUSE",
                )

    def test_rejected_validation_blocks_reuse(self):

        self.asset["validation_status"] = (
            "rejected"
        )

        self.asset["metabolic_status"] = (
            "dormant"
        )

        self.assert_rejected(
            self.evaluate(),
            "ASSET_VALIDATION_REJECTED",
        )

    def test_pending_review_defers_reuse(self):

        self.asset["metabolic_status"] = (
            "stale"
        )

        self.asset["review"][
            "review_required"
        ] = True

        self.assert_deferred(
            self.evaluate(),
            "MANDATORY_REVIEW_PENDING",
        )

    def test_revision_mismatch_is_rejected(self):

        request = replace(
            self.request,
            expected_state_revision=4,
        )

        self.assert_rejected(
            self.evaluate(request=request),
            "STATE_REVISION_MISMATCH",
        )

    def test_excluded_context_is_rejected(self):

        self.asset["applicability"][
            "excluded_contexts"
        ] = [CONTEXT_ID]

        self.assert_rejected(
            self.evaluate(),
            "CONTEXT_EXPLICITLY_EXCLUDED",
        )

    def test_unknown_context_defers_reuse(self):

        request = replace(
            self.request,
            context_id="CTX-UNKNOWN",
        )

        decision = self.evaluate(
            request=request
        )

        self.assert_deferred(
            decision,
            "CONTEXT_APPLICABILITY_UNRESOLVED",
        )


# ============================================================
# 4. Certificate eligibility
# ============================================================

class TestCertificateEligibility(ReuseTestCase):

    def test_missing_certificate_reference(self):

        self.index.certificates.clear()

        self.assert_deferred(
            self.evaluate(),
            "CERTIFICATE_REFERENCE_UNRESOLVED",
        )

    def test_certificate_record_mismatch(self):

        self.certificate["record_id"] = (
            DEPENDENCY_RECORD_ID
        )

        self.assert_rejected(
            self.evaluate(),
            "CERTIFICATE_ASSET_IDENTITY_MISMATCH",
        )

    def test_certificate_version_mismatch(self):

        self.certificate["asset_version"] = 2

        self.assert_rejected(
            self.evaluate(),
            "CERTIFICATE_ASSET_IDENTITY_MISMATCH",
        )

    def test_certificate_future_revision(self):

        self.certificate[
            "evaluated_state_revision"
        ] = 6

        self.assert_rejected(
            self.evaluate(),
            "CERTIFICATE_FUTURE_REVISION",
        )

    def test_historical_revision_can_remain_applicable(self):

        self.assertLess(
            self.certificate[
                "evaluated_state_revision"
            ],
            self.asset["state_revision"],
        )

        self.assert_eligible(
            self.evaluate()
        )

    def test_certificate_deadline_is_inclusive(self):

        self.certificate["review"][
            "review_due_at"
        ] = NOW.isoformat()

        self.assert_rejected(
            self.evaluate(),
            "CERTIFICATE_EXPIRED",
        )

    def test_asset_deadline_is_inclusive(self):

        self.asset["review"][
            "review_due_at"
        ] = NOW.isoformat()

        self.assert_rejected(
            self.evaluate(),
            "ASSET_REVIEW_DEADLINE_REACHED",
        )

    def test_certificate_issued_in_future_is_not_selected(self):

        self.certificate["issued_at"] = (
            NOW + timedelta(hours=1)
        ).isoformat()

        self.assert_deferred(
            self.evaluate(),
            "APPLICABLE_CERTIFICATE_UNAVAILABLE",
        )

    def test_incorrect_score_is_rejected(self):

        self.certificate["scores"][
            "current_validity_score"
        ] = 0.99

        self.assert_rejected(
            self.evaluate(),
            "CERTIFICATE_INTEGRITY_FAILED",
        )

    def test_newer_rejection_prevents_certificate_fallback(self):

        newer = copy.deepcopy(
            self.certificate
        )

        newer["certificate_id"] = (
            "VGS-UNIT-TEST-NEWER-REJECTED"
        )

        newer["evaluated_at"] = (
            "2026-12-16T01:29:00Z"
        )

        newer["issued_at"] = (
            "2026-12-16T01:30:00Z"
        )

        newer["decision"].update({
            "verification_result": "fail",
            "status": "rejected",
            "authorized_reuse_mode": "none",
        })

        self.index.certificates[
            newer["certificate_id"]
        ] = newer

        self.asset[
            "verification_certificate_refs"
        ].append(
            newer["certificate_id"]
        )

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "CERTIFICATE_REJECTED",
        )

        self.assertEqual(
            decision.certificate[
                "certificate_id"
            ],
            newer["certificate_id"],
        )

    def test_ambiguous_latest_certificate_defers_reuse(self):

        another = copy.deepcopy(
            self.certificate
        )

        another["certificate_id"] = (
            "VGS-UNIT-TEST-SAME-TIME"
        )

        self.index.certificates[
            another["certificate_id"]
        ] = another

        self.asset[
            "verification_certificate_refs"
        ].append(
            another["certificate_id"]
        )

        self.assert_deferred(
            self.evaluate(),
            "CERTIFICATE_SELECTION_AMBIGUOUS",
        )


# ============================================================
# 5. Current runtime assessment
# ============================================================

class TestRuntimeAssessment(ReuseTestCase):

    def test_missing_runtime_assessment_defers_reuse(self):

        decision = self.evaluate(
            runtime_assessments={}
        )

        self.assert_deferred(
            decision,
            "RUNTIME_ASSESSMENT_UNAVAILABLE",
        )

    def test_stale_runtime_revision_defers_reuse(self):

        self.runtime.state_revision = 4

        self.assert_deferred(
            self.evaluate(),
            "RUNTIME_ASSESSMENT_IDENTITY_MISMATCH",
        )

    def test_runtime_timestamp_mismatch(self):

        self.runtime.assessed_at = (
            NOW - timedelta(seconds=1)
        )

        self.assert_deferred(
            self.evaluate(),
            "RUNTIME_SNAPSHOT_NOT_CURRENT",
        )

    def test_unknown_mandatory_assumption(self):

        self.runtime.mandatory_assumptions = (
            "unknown"
        )

        self.assert_deferred(
            self.evaluate(),
            "CURRENT_HARD_GATE_UNKNOWN",
        )

    def test_failed_mandatory_assumption(self):

        self.runtime.mandatory_assumptions = (
            "fail"
        )

        self.assert_rejected(
            self.evaluate(),
            "CURRENT_HARD_GATE_FAILED",
        )

    def test_unresolved_policy(self):

        self.runtime.current_policy_resolved = (
            False
        )

        self.assert_deferred(
            self.evaluate(),
            "CURRENT_POLICY_UNRESOLVED",
        )

    def test_unresolved_certificate_history(self):

        self.runtime.certificate_history_resolved = (
            False
        )

        self.assert_deferred(
            self.evaluate(),
            "CERTIFICATE_HISTORY_UNRESOLVED",
        )

    def test_revoked_certificate(self):

        self.runtime.certificate_current = False

        self.assert_rejected(
            self.evaluate(),
            "CERTIFICATE_NO_LONGER_CURRENT",
        )

    def test_unknown_current_context(self):

        self.runtime.context_compatibility = None

        self.assert_deferred(
            self.evaluate(),
            "CURRENT_CONTEXT_COMPATIBILITY_UNKNOWN",
        )

    def test_current_context_reduces_validity(self):

        self.runtime.context_compatibility = (
            Decimal("0.65")
        )

        self.assert_rejected(
            self.evaluate(),
            "CURRENT_VALIDITY_BELOW_THRESHOLD",
        )

    def test_critical_finding_overrides_high_scores(self):

        self.runtime.critical_falsification = True

        self.assert_rejected(
            self.evaluate(),
            "CURRENT_CRITICAL_FALSIFICATION",
        )

    def test_unknown_criticality_defers_reuse(self):

        self.runtime.critical_falsification = None

        self.assert_deferred(
            self.evaluate(),
            "CURRENT_CRITICALITY_UNKNOWN",
        )

    def test_rejection_precedes_information_shortage(self):

        self.runtime.critical_falsification = True

        self.runtime.context_compatibility = None

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "CURRENT_CRITICAL_FALSIFICATION",
        )

        self.assert_reason(
            decision,
            "CURRENT_CONTEXT_COMPATIBILITY_UNKNOWN",
        )


# ============================================================
# 6. Restriction scope
# ============================================================

class TestRestrictions(ReuseTestCase):

    def set_restriction(
        self,
        scope_type,
        context_id=None,
        components=None,
    ):

        self.runtime.open_restrictions = [{
            "restriction_id": "RST-UNIT-TEST-001",

            "scope": {
                "scope_type": scope_type,

                "context_id": context_id,

                "component_refs": (
                    components
                    if components is not None
                    else []
                ),

                "description":
                    "Synthetic restriction test.",
            },
        }]

    def test_incomplete_restriction_population(self):

        self.runtime.restrictions_complete = (
            False
        )

        self.assert_deferred(
            self.evaluate(),
            "RESTRICTION_POPULATION_UNRESOLVED",
        )

    def test_asset_wide_restriction(self):

        self.set_restriction(
            "asset-wide"
        )

        self.assert_rejected(
            self.evaluate(),
            "ACTIVE_RESTRICTION",
        )

    def test_unresolved_scope_blocks_reuse(self):

        self.set_restriction(
            "unresolved"
        )

        self.assert_rejected(
            self.evaluate(),
            "ACTIVE_RESTRICTION",
        )

    def test_matching_context_restriction(self):

        self.set_restriction(
            "context",
            context_id=CONTEXT_ID,
        )

        self.assert_rejected(
            self.evaluate(),
            "ACTIVE_RESTRICTION",
        )

    def test_nonmatching_context_does_not_block(self):

        self.set_restriction(
            "context",
            context_id="CTX-002",
        )

        self.assert_eligible(
            self.evaluate()
        )

    def test_partial_reuse_cannot_bypass_dependency_block(self):

        self.set_restriction(
            "component",
            context_id=CONTEXT_ID,
            components=[1],
        )

        decision = self.evaluate(
            request=replace(
                self.request,
                component_refs=(4,),
            )
        )

        self.assert_rejected(
            decision,
            "ACTIVE_RESTRICTION",
        )

    def test_unrelated_component_does_not_block_partial_reuse(self):

        self.set_restriction(
            "component",
            context_id=CONTEXT_ID,
            components=[8],
        )

        decision = self.evaluate(
            request=replace(
                self.request,
                component_refs=(4,),
            )
        )

        self.assert_eligible(
            decision,
            reuse_type="partial",
        )

    def test_component_restriction_blocks_full_reuse(self):

        self.set_restriction(
            "component",
            context_id=CONTEXT_ID,
            components=[8],
        )

        self.assert_rejected(
            self.evaluate(),
            "ACTIVE_RESTRICTION",
        )

    def test_malformed_restriction_fails_closed(self):

        self.assertTrue(
            restriction_overlaps(
                restriction={},
                context_id=CONTEXT_ID,
                components=[1],
                full_reuse=False,
            )
        )


# ============================================================
# 7. Bootstrap evaluation boundaries
# ============================================================

class TestBootstrapReuse(ReuseTestCase):

    def setUp(self):

        super().setUp()

        self.certificate = (
            build_bootstrap_certificate()
        )

        self.index.certificates[
            CERTIFICATE_ID
        ] = self.certificate

        self.asset["metabolic_status"] = (
            "dormant"
        )

        self.asset["permissions"][
            "normal_reuse"
        ] = False

        self.request = replace(
            self.request,
            reuse_mode="evaluation",
        )

        self.assertFalse(
            validate_certificate(
                self.certificate
            )
        )

    def test_bootstrap_controlled_evaluation(self):

        decision = self.evaluate()

        self.assert_eligible(
            decision
        )

        self.assertEqual(
            decision.request.reuse_mode,
            "evaluation",
        )

    def test_bootstrap_cannot_authorize_normal_reuse(self):

        request = replace(
            self.request,
            reuse_mode="normal",
        )

        decision = self.evaluate(
            request=request
        )

        self.assert_rejected(
            decision,
            "BOOTSTRAP_NORMAL_REUSE_FORBIDDEN",
        )

    def test_bootstrap_partial_reuse_is_not_supported(self):

        request = replace(
            self.request,
            component_refs=(4,),
        )

        self.assert_rejected(
            self.evaluate(request=request),
            "BOOTSTRAP_PARTIAL_REUSE_FORBIDDEN",
        )

    def test_unknown_evaluation_budget_defers_reuse(self):

        self.runtime.evaluation_budget_available = (
            None
        )

        self.assert_deferred(
            self.evaluate(),
            "EVALUATION_BUDGET_UNKNOWN",
        )

    def test_exhausted_evaluation_budget_blocks_reuse(self):

        self.runtime.evaluation_budget_available = (
            False
        )

        self.assert_rejected(
            self.evaluate(),
            "EVALUATION_BUDGET_FAILED",
        )

    def test_bootstrap_stop_condition_blocks_reuse(self):

        self.runtime.evaluation_stop_condition_reached = (
            True
        )

        self.assert_rejected(
            self.evaluate(),
            "EVALUATION_STOP_CONDITION_REACHED",
        )

    def test_bootstrap_cohort_must_remain_current(self):

        self.runtime.bootstrap_cohort_current = (
            False
        )

        self.assert_rejected(
            self.evaluate(),
            "BOOTSTRAP_COHORT_TERMINATED",
        )

    def test_unknown_cohort_defers_reuse(self):

        self.runtime.bootstrap_cohort_current = (
            None
        )

        self.assert_deferred(
            self.evaluate(),
            "BOOTSTRAP_COHORT_UNRESOLVED",
        )

    def test_bootstrap_requires_known_empty_initial_population(self):

        self.certificate["provenance"][
            "observation_population"
        ][
            "usage_population_known_empty"
        ] = False

        self.assert_rejected(
            self.evaluate(),
            "CERTIFICATE_INTEGRITY_FAILED",
        )

    def test_bootstrap_score_is_separate_from_standard_score(self):

        numeric = certificate_numeric_assessment(
            self.certificate
        )

        self.assertIsNone(
            numeric["ur"]
        )

        self.assertEqual(
            numeric["quality"],
            Fraction("0.8325"),
        )

        self.assertEqual(
            numeric["validity"],
            Fraction("0.790875"),
        )

        self.assertIsNone(
            self.certificate["scores"][
                "current_validity_score"
            ]
        )


# ============================================================
# 8. Runtime dependency integrity
# ============================================================

class TestDependencies(ReuseTestCase):

    def test_eligible_dependency_allows_reuse(self):

        self.add_dependency()

        decision = self.evaluate()

        self.assert_eligible(
            decision
        )

        self.assertIn(
            DEPENDENCY_RECORD_ID,
            decision.resolved_dependencies,
        )

    def test_missing_dependency_defers_reuse(self):

        self.asset["relationships"].append({
            "relation": "depends_on",

            "target_record_id":
                DEPENDENCY_RECORD_ID,
        })

        self.assert_deferred(
            self.evaluate(),
            "REQUIRED_DEPENDENCY_UNRESOLVED",
        )

    def test_obsolete_dependency_blocks_reuse(self):

        dependency = self.add_dependency()

        dependency["metabolic_status"] = (
            "obsolete"
        )

        self.assert_rejected(
            self.evaluate(),
            "METABOLIC_STATE_BLOCKS_REUSE",
        )

    def test_dependency_runtime_assessment_is_required(self):

        self.add_dependency()

        del self.runtime_assessments[
            DEPENDENCY_RECORD_ID
        ]

        self.assert_deferred(
            self.evaluate(),
            "RUNTIME_ASSESSMENT_UNAVAILABLE",
        )

    def test_dependency_restriction_blocks_parent(self):

        self.add_dependency()

        runtime = self.runtime_assessments[
            DEPENDENCY_RECORD_ID
        ]

        runtime.open_restrictions = [{
            "restriction_id":
                "RST-DEPENDENCY-001",

            "scope": {
                "scope_type": "asset-wide",
                "context_id": None,
                "component_refs": [],
            },
        }]

        self.assert_rejected(
            self.evaluate(),
            "ACTIVE_RESTRICTION",
        )

    def test_dependency_cycle_defers_reuse(self):

        dependency = self.add_dependency()

        dependency["relationships"].append({
            "relation": "depends_on",
            "target_record_id": RECORD_ID,
        })

        self.assert_deferred(
            self.evaluate(),
            "DEPENDENCY_CLOSURE_UNRESOLVED",
        )

    def test_derived_from_is_not_runtime_dependency(self):

        self.asset["relationships"].append({
            "relation": "derived_from",

            "target_record_id":
                DEPENDENCY_RECORD_ID,
        })

        decision = self.evaluate()

        self.assert_eligible(
            decision
        )

        self.assertEqual(
            decision.resolved_dependencies,
            [],
        )


# ============================================================
# 9. Numerical and threshold tests
# ============================================================

class TestNumericalEligibility(ReuseTestCase):

    def test_standard_score_calculation(self):

        numeric = certificate_numeric_assessment(
            self.certificate
        )

        self.assertEqual(
            numeric["rs"],
            Fraction("0.84"),
        )

        self.assertEqual(
            numeric["fr"],
            Fraction("0.78"),
        )

        self.assertEqual(
            numeric["ur"],
            Fraction("0.88"),
        )

        self.assertEqual(
            numeric["quality"],
            Fraction("0.842"),
        )

        self.assertEqual(
            numeric["validity"],
            Fraction("0.7999"),
        )

    def test_exact_threshold_is_inclusive(self):

        self.certificate["observations"].update({
            "successful_reproductions": 75,
            "survived_falsification_trials": 75,
            "successful_usage": 75,
            "failed_usage": 25,
        })

        self.certificate["scores"].update({
            "reproducibility": 0.75,
            "falsification_resistance": 0.75,
            "evidence_quality": 0.75,
            "usage_reliability": 0.75,
            "verification_quality_score": 0.75,
            "context_compatibility": 1.0,
            "current_validity_score": 0.75,
        })

        self.runtime.context_compatibility = (
            Decimal("1")
        )

        self.assert_eligible(
            self.evaluate()
        )

    def test_unrounded_validity_below_threshold(self):

        self.certificate["observations"].update({
            "successful_reproductions": 75,
            "survived_falsification_trials": 75,
            "successful_usage": 75,
            "failed_usage": 25,
        })

        self.certificate["scores"].update({
            "reproducibility": 0.75,
            "falsification_resistance": 0.75,
            "evidence_quality": 0.75,
            "usage_reliability": 0.75,
            "verification_quality_score": 0.75,
            "context_compatibility": 1.0,
            "current_validity_score": 0.75,
        })

        self.runtime.context_compatibility = (
            Decimal("0.9999999999999")
        )

        self.assert_rejected(
            self.evaluate(),
            "CURRENT_VALIDITY_BELOW_THRESHOLD",
        )

    def test_minimum_observation_count_required(self):

        self.certificate["observations"].update({
            "reproduction_trials": 5,
            "successful_reproductions": 5,
        })

        self.certificate["scores"].update({
            "reproducibility": 1.0,
            "verification_quality_score": 0.89,
            "current_validity_score": 0.8455,
        })

        self.assert_deferred(
            self.evaluate(),
            "INSUFFICIENT_OBSERVATIONS",
        )

    def test_unknown_usage_is_not_failure(self):

        self.certificate["observations"][
            "unknown_usage"
        ] = 500

        numeric = certificate_numeric_assessment(
            self.certificate
        )

        self.assertEqual(
            numeric["ur"],
            Fraction("0.88"),
        )

    def test_rejected_usage_is_not_failure(self):

        self.certificate["observations"][
            "rejected_usage"
        ] = 500

        numeric = certificate_numeric_assessment(
            self.certificate
        )

        self.assertEqual(
            numeric["ur"],
            Fraction("0.88"),
        )


# ============================================================
# 10. Resource efficiency
# ============================================================

class TestResourceEfficiency(unittest.TestCase):

    def test_full_reuse_resource_reduction(self):

        result = evaluate_resource_efficiency(
            baseline_cost=1000,
            actual_cost=250,
            comparable=True,
        )

        self.assertEqual(
            Decimal(
                result["resource_difference"]
            ),
            Decimal("750"),
        )

        self.assertEqual(
            Decimal(
                result["resource_reduction_ratio"]
            ),
            Decimal("0.75"),
        )

    def test_partial_reuse_resource_reduction(self):

        result = evaluate_resource_efficiency(
            baseline_cost=800,
            actual_cost=160,
            comparable=True,
        )

        self.assertEqual(
            Decimal(
                result["resource_difference"]
            ),
            Decimal("640"),
        )

        self.assertEqual(
            Decimal(
                result["resource_reduction_ratio"]
            ),
            Decimal("0.8"),
        )

    def test_reuse_can_cost_more_than_new_reasoning(self):

        result = evaluate_resource_efficiency(
            baseline_cost=100,
            actual_cost=120,
            comparable=True,
        )

        self.assertEqual(
            Decimal(
                result["resource_difference"]
            ),
            Decimal("-20"),
        )

        self.assertEqual(
            Decimal(
                result["resource_reduction_ratio"]
            ),
            Decimal("-0.2"),
        )

    def test_zero_baseline_has_no_reduction_ratio(self):

        result = evaluate_resource_efficiency(
            baseline_cost=0,
            actual_cost=10,
            comparable=True,
        )

        self.assertIsNone(
            result["resource_reduction_ratio"]
        )

    def test_unknown_cost_is_not_zero(self):

        result = evaluate_resource_efficiency(
            baseline_cost=100,
            actual_cost=None,
            comparable=True,
        )

        self.assertIsNone(
            result["resource_difference"]
        )

        self.assertIsNone(
            result["resource_reduction_ratio"]
        )

    def test_noncomparable_costs_are_not_compared(self):

        result = evaluate_resource_efficiency(
            baseline_cost=1000,
            actual_cost=250,
            comparable=False,
        )

        self.assertIsNone(
            result["resource_difference"]
        )

        self.assertIsNone(
            result["resource_reduction_ratio"]
        )

    def test_negative_cost_is_rejected(self):

        with self.assertRaises(
            ReuseEvaluationError
        ):

            evaluate_resource_efficiency(
                baseline_cost=100,
                actual_cost=-1,
                comparable=True,
            )

    def test_net_benefit_requires_lifecycle_costs(self):

        result = evaluate_resource_efficiency(
            baseline_cost=1000,
            actual_cost=250,
            comparable=True,
        )

        self.assertIsNone(
            result["net_resource_benefit"]
        )

    def test_efficiency_cannot_override_eligibility(self):

        result = evaluate_resource_efficiency(
            baseline_cost=1000,
            actual_cost=1,
            comparable=True,
        )

        self.assertIs(
            result["eligibility_override_allowed"],
            False,
        )

    def test_simulated_cost_is_not_empirical_savings(self):

        result = evaluate_resource_efficiency(
            baseline_cost=1000,
            actual_cost=250,
            comparable=True,
            measurement_type="simulation",
        )

        self.assertIs(
            result[
                "empirical_resource_savings_established"
            ],
            False,
        )


# ============================================================
# 11. Operational authorization boundaries
# ============================================================

class TestOperationalBoundary(ReuseTestCase):

    def test_synthetic_asset_cannot_authorize_operations(self):

        request = replace(
            self.request,
            environment="operational",
        )

        decision = self.evaluate(
            request=request
        )

        self.assert_rejected(
            decision,
            "SYNTHETIC_ASSET_OPERATIONAL_REUSE_FORBIDDEN",
        )

    def test_nonempirical_certificate_is_rejected(self):

        request = replace(
            self.request,
            environment="operational",
        )

        decision = self.evaluate(
            request=request
        )

        self.assert_reason(
            decision,
            "NONEMPIRICAL_CERTIFICATE",
        )

    def test_declared_empirical_inputs_still_need_adapter(self):

        self.asset["metadata"][
            "synthetic"
        ] = False

        self.certificate[
            "evaluation_basis"
        ] = "empirical"

        request = replace(
            self.request,
            environment="operational",
        )

        decision = self.evaluate(
            request=request
        )

        self.assert_deferred(
            decision,
            "OPERATIONAL_VERIFICATION_ADAPTER_REQUIRED",
        )

    def test_simulation_eligibility_is_not_authorization(self):

        decision = self.evaluate()

        self.assert_eligible(
            decision
        )

        output = decision.to_dict()

        self.assertIs(
            output[
                "simulation_eligibility_established"
            ],
            True,
        )

        self.assertIs(
            output[
                "operational_execution_authorized"
            ],
            False,
        )


# ============================================================
# 12. Request validation
# ============================================================

class TestReuseRequestValidation(ReuseTestCase):

    def test_duplicate_components_are_invalid(self):

        request = replace(
            self.request,
            component_refs=(1, 1),
        )

        with self.assertRaises(
            ReuseEvaluationError
        ):

            request.validate()

    def test_boolean_component_is_invalid(self):

        request = replace(
            self.request,
            component_refs=(True,),
        )

        with self.assertRaises(
            ReuseEvaluationError
        ):

            request.validate()

    def test_negative_component_is_invalid(self):

        request = replace(
            self.request,
            component_refs=(-1,),
        )

        with self.assertRaises(
            ReuseEvaluationError
        ):

            request.validate()

    def test_negative_revision_is_invalid(self):

        request = replace(
            self.request,
            expected_state_revision=-1,
        )

        with self.assertRaises(
            ReuseEvaluationError
        ):

            request.validate()

    def test_timezone_is_required(self):

        request = replace(
            self.request,

            evaluation_at=NOW.replace(
                tzinfo=None
            ),
        )

        with self.assertRaises(
            ReuseEvaluationError
        ):

            request.validate()

    def test_unknown_policy_defers_reuse(self):

        request = replace(
            self.request,
            policy_id="UNSUPPORTED-POLICY",
        )

        self.assert_deferred(
            self.evaluate(request=request),
            "UNSUPPORTED_POLICY_PROFILE",
        )


# ============================================================
# 13. Existing repository regression tests
# ============================================================

class TestRepositoryRegression(unittest.TestCase):

    def test_existing_deferred_certificate_does_not_authorize_reuse(self):

        asset = load_json(
            EXAMPLE_DIR / "active-asset.json"
        )

        certificate = load_json(
            EXAMPLE_DIR
            / "verification-certificate.json"
        )

        index = RepositoryIndex(
            assets={
                asset["record_id"]: asset
            },

            certificates={
                certificate[
                    "certificate_id"
                ]: certificate
            },

            metabolism_events={},
        )

        request = ReuseRequest(
            record_id=asset["record_id"],
            context_id=CONTEXT_ID,
            environment="simulation",
            evaluation_at=NOW,
        )

        decision = evaluate_reuse(
            request,
            index,
            runtime_assessments={},
        )

        self.assertNotEqual(
            decision.decision_status,
            "eligible",
        )

        self.assertIs(
            decision.to_dict()[
                "operational_execution_authorized"
            ],
            False,
        )

    def test_existing_obsolete_asset_is_rejected(self):

        asset = load_json(
            EXAMPLE_DIR
            / "obsolete-asset.json"
        )

        index = RepositoryIndex(
            assets={
                asset["record_id"]: asset
            },

            certificates={},

            metabolism_events={},
        )

        request = ReuseRequest(
            record_id=asset["record_id"],
            context_id=CONTEXT_ID,
            environment="simulation",

            evaluation_at=(
                NOW + timedelta(days=1)
            ),
        )

        decision = evaluate_reuse(
            request,
            index,
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )


# ============================================================
# Test entry point
# ============================================================

if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )
