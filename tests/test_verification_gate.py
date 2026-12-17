#!/usr/bin/env python3

"""
Reasoning Asset Store (RAS)
Verification Gate System Tests

Version: 0.1.0
Organization: Kazene Research Institute

Coverage:
    - G1: Structural Integrity
    - G2: Reproducibility
    - G3: Falsification Resistance
    - G4: Evidence Quality
    - G5: Usage Reliability
    - Standard verification
    - Bootstrap verification
    - Exact numerical thresholds
    - Critical falsification precedence
    - Mandatory gate enforcement
    - Evidence and observation shortages
    - Temporal validity
    - Registry identity resolution
    - Certificate candidate construction
    - Operational authorization boundaries

All positive verification scenarios are synthetic.

These tests do not authenticate empirical observations,
issue authoritative certificates, activate reasoning assets,
or modify persistent state.
"""

from __future__ import annotations

import copy
import json
import sys
import unittest

from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


# ============================================================
# Repository configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

TEST_DIR = ROOT / "tests"

EXAMPLE_DIR = ROOT / "examples"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

if str(TEST_DIR) not in sys.path:
    sys.path.insert(0, str(TEST_DIR))


from scripts.validate import (
    load_json,
    validate_certificate,
)

from scripts.evaluate_reuse import (
    certificate_numeric_assessment,
)

from scripts.evaluate_gate import (
    DEFAULT_POLICY,
    VerificationPolicy,
    VerificationDecision,
    GateEvaluationError,
    evaluate_g1,
    evaluate_g2,
    evaluate_g3,
    evaluate_g4,
    evaluate_g5,
    evaluate_standard_g5,
    evaluate_bootstrap_g5,
    evaluate_mandatory_conditions,
    evaluate_critical_protection,
    evaluate_integrated_scores,
    evaluate_temporal_conditions,
    evaluate_population_metadata,
    evaluate_existing_decision,
    evaluate_gate,
    resolve_policy,
    resolve_profiles,
    score_snapshot,
    valid_score,
    is_count,
    build_certificate_candidate,
)

from test_reuse import (
    build_test_certificate,
    build_bootstrap_certificate,
    NOW,
    CERTIFICATE_ID,
)


# ============================================================
# Shared utilities
# ============================================================

def new_assessment(
    certificate: dict,
    policy: VerificationPolicy = DEFAULT_POLICY,
) -> VerificationDecision:

    return VerificationDecision(
        certificate=certificate,
        policy=policy,
        evaluated_at=NOW,
    )


def recalculate_scores(
    certificate: dict,
) -> dict:

    """
    Refresh score snapshots after changing synthetic
    observations.

    This helper does not authenticate observations.
    Independent arithmetic tests verify the expected
    numerical results separately.
    """

    numeric = certificate_numeric_assessment(
        certificate
    )

    scores = certificate["scores"]

    scores["reproducibility"] = score_snapshot(
        numeric["rs"]
    )

    scores["falsification_resistance"] = score_snapshot(
        numeric["fr"]
    )

    if certificate["evaluation_mode"] == "standard":

        scores["usage_reliability"] = score_snapshot(
            numeric["ur"]
        )

        scores["verification_quality_score"] = (
            score_snapshot(numeric["quality"])
        )

        scores["current_validity_score"] = (
            score_snapshot(numeric["validity"])
        )

        scores[
            "bootstrap_verification_quality_score"
        ] = None

        scores[
            "bootstrap_current_validity_score"
        ] = None

    else:

        scores["usage_reliability"] = None

        scores["verification_quality_score"] = None

        scores["current_validity_score"] = None

        scores[
            "bootstrap_verification_quality_score"
        ] = score_snapshot(numeric["quality"])

        scores[
            "bootstrap_current_validity_score"
        ] = score_snapshot(numeric["validity"])

    return certificate


def build_threshold_certificate(
    compatibility: str,
) -> dict:

    certificate = build_test_certificate()

    certificate["observations"].update({
        "reproduction_trials": 100,
        "successful_reproductions": 75,

        "falsification_trials": 100,
        "survived_falsification_trials": 75,

        "successful_usage": 75,
        "failed_usage": 25,
    })

    certificate["scores"].update({
        "evidence_quality": 0.75,
        "context_compatibility": Decimal(
            compatibility
        ),
    })

    return recalculate_scores(
        certificate
    )


def mark_deferred(
    certificate: dict,
) -> dict:

    certificate["decision"].update({
        "status": "deferred",
        "verification_result": "unknown",
        "authorized_reuse_mode": "none",
        "recommended_validation_status": "review",
        "recommended_metabolic_status": "dormant",
    })

    return certificate


def mark_rejected(
    certificate: dict,
) -> dict:

    certificate["decision"].update({
        "status": "rejected",
        "verification_result": "fail",
        "authorized_reuse_mode": "none",
    })

    return certificate


# ============================================================
# Shared test case
# ============================================================

class GateTestCase(unittest.TestCase):

    def setUp(self):

        self.certificate = (
            build_test_certificate()
        )

        self.policy = DEFAULT_POLICY

    def numeric(
        self,
        certificate=None,
    ) -> dict:

        return certificate_numeric_assessment(
            self.certificate
            if certificate is None
            else certificate
        )

    def evaluate(
        self,
        certificate=None,
        evaluated_at=None,
    ) -> VerificationDecision:

        return evaluate_gate(
            certificate=(
                self.certificate
                if certificate is None
                else certificate
            ),

            policy=self.policy,

            evaluated_at=(
                NOW
                if evaluated_at is None
                else evaluated_at
            ),
        )

    def assert_reason(
        self,
        decision: VerificationDecision,
        expected: str,
    ):

        codes = {
            item.code
            for item in decision.findings
        }

        self.assertIn(
            expected,
            codes,
            f"Detected reason codes: {sorted(codes)}",
        )

    def assert_no_authorization(
        self,
        decision: VerificationDecision,
    ):

        output = decision.to_dict()

        self.assertEqual(
            output["authorized_reuse_mode"],
            "none",
        )

        for key in (
            "independent_verification_completed",
            "observation_population_authenticated",
            "current_governance_authenticated",
            "certificate_issuance_authorized",
            "operational_reuse_authorized",
            "operational_activation_authorized",
            "operational_protection_applied",
        ):

            with self.subTest(field=key):

                self.assertIs(
                    output[key],
                    False,
                )


# ============================================================
# 1. Default policy
# ============================================================

class TestVerificationPolicy(unittest.TestCase):

    def test_default_policy_identity(self):

        self.assertEqual(
            DEFAULT_POLICY.policy_id,
            "VGS-DEFAULT-001",
        )

        self.assertEqual(
            DEFAULT_POLICY.policy_version,
            "0.1.0",
        )

    def test_default_observation_thresholds(self):

        self.assertEqual(
            DEFAULT_POLICY.minimum_reproduction_trials,
            10,
        )

        self.assertEqual(
            DEFAULT_POLICY.minimum_falsification_trials,
            10,
        )

        self.assertEqual(
            DEFAULT_POLICY.minimum_resolved_usage,
            10,
        )

    def test_default_numeric_thresholds(self):

        self.assertEqual(
            DEFAULT_POLICY.minimum_reproducibility,
            Fraction("0.70"),
        )

        self.assertEqual(
            DEFAULT_POLICY.minimum_current_validity,
            Fraction("0.75"),
        )

        self.assertEqual(
            DEFAULT_POLICY.minimum_bootstrap_validity,
            Fraction("0.75"),
        )

        self.assertEqual(
            DEFAULT_POLICY.deprecation_reference_threshold,
            Fraction("0.60"),
        )

    def test_default_review_interval(self):

        self.assertEqual(
            DEFAULT_POLICY.review_interval_days,
            365,
        )

    def test_policy_requires_empirical_operations(self):

        self.assertIs(
            DEFAULT_POLICY.operational_empirical_basis_required,
            True,
        )


# ============================================================
# 2. G1 - Structural Integrity
# ============================================================

class TestStructuralIntegrity(GateTestCase):

    def test_declared_structural_integrity_passes(self):

        result = evaluate_g1(
            self.certificate
        )

        self.assertEqual(
            result.gate_id,
            "G1",
        )

        self.assertEqual(
            result.result,
            "pass",
        )

        self.assertIs(
            result.details[
                "independent_asset_validation_completed"
            ],
            False,
        )

    def test_failed_structural_integrity(self):

        self.certificate["hard_gates"][
            "structural_integrity"
        ] = "fail"

        result = evaluate_g1(
            self.certificate
        )

        self.assertEqual(
            result.result,
            "fail",
        )

        self.assertIn(
            "STRUCTURAL_INTEGRITY_FAILED",
            result.reason_codes,
        )

    def test_unknown_structural_integrity(self):

        self.certificate["hard_gates"][
            "structural_integrity"
        ] = "unknown"

        self.assertEqual(
            evaluate_g1(
                self.certificate
            ).result,
            "unknown",
        )

    def test_missing_structural_integrity(self):

        del self.certificate["hard_gates"][
            "structural_integrity"
        ]

        self.assertEqual(
            evaluate_g1(
                self.certificate
            ).result,
            "unknown",
        )

    def test_unrecognized_structural_result(self):

        self.certificate["hard_gates"][
            "structural_integrity"
        ] = "approved"

        self.assertEqual(
            evaluate_g1(
                self.certificate
            ).result,
            "unknown",
        )


# ============================================================
# 3. G2 - Reproducibility
# ============================================================

class TestReproducibility(GateTestCase):

    def evaluate_reproduction(
        self,
        successful,
        trials,
    ):

        self.certificate["observations"].update({
            "reproduction_trials": trials,
            "successful_reproductions": successful,
        })

        return evaluate_g2(
            self.certificate,
            self.numeric(),
            self.policy,
        )

    def test_reproducibility_passes(self):

        result = self.evaluate_reproduction(
            84,
            100,
        )

        self.assertEqual(
            result.result,
            "pass",
        )

        self.assertEqual(
            result.details["reproducibility"],
            0.84,
        )

    def test_reproducibility_exact_threshold(self):

        result = self.evaluate_reproduction(
            7,
            10,
        )

        self.assertEqual(
            result.result,
            "pass",
        )

    def test_reproducibility_below_threshold(self):

        result = self.evaluate_reproduction(
            69,
            100,
        )

        self.assertEqual(
            result.result,
            "fail",
        )

        self.assertIn(
            "REPRODUCIBILITY_BELOW_THRESHOLD",
            result.reason_codes,
        )

    def test_perfect_reproduction_with_insufficient_trials(self):

        result = self.evaluate_reproduction(
            9,
            9,
        )

        self.assertEqual(
            result.result,
            "unknown",
        )

        self.assertIn(
            "INSUFFICIENT_REPRODUCTION_TRIALS",
            result.reason_codes,
        )

    def test_zero_trials_do_not_establish_reproducibility(self):

        result = self.evaluate_reproduction(
            0,
            0,
        )

        self.assertEqual(
            result.result,
            "unknown",
        )

        self.assertIsNone(
            result.details["reproducibility"]
        )

    def test_unknown_trials_remain_unknown(self):

        result = self.evaluate_reproduction(
            None,
            None,
        )

        self.assertEqual(
            result.result,
            "unknown",
        )

    def test_success_count_cannot_exceed_trials(self):

        self.certificate["observations"].update({
            "reproduction_trials": 10,
            "successful_reproductions": 11,
        })

        with self.assertRaises(ValueError):

            self.numeric()


# ============================================================
# 4. G3 - Falsification Resistance
# ============================================================

class TestFalsificationResistance(GateTestCase):

    def evaluate_falsification(
        self,
        survived,
        trials,
        critical,
    ):

        self.certificate["observations"].update({
            "falsification_trials": trials,
            "survived_falsification_trials": survived,
        })

        self.certificate["hard_gates"][
            "critical_falsification"
        ] = critical

        return evaluate_g3(
            self.certificate,
            self.numeric(),
            self.policy,
        )

    def test_falsification_observations_pass(self):

        result = self.evaluate_falsification(
            78,
            100,
            False,
        )

        self.assertEqual(
            result.result,
            "pass",
        )

        self.assertEqual(
            result.details[
                "falsification_resistance"
            ],
            0.78,
        )

    def test_critical_falsification_overrides_high_fr(self):

        result = self.evaluate_falsification(
            99,
            100,
            True,
        )

        self.assertEqual(
            result.result,
            "fail",
        )

        self.assertIn(
            "CRITICAL_FALSIFICATION",
            result.reason_codes,
        )

    def test_criticality_precedes_observation_shortage(self):

        result = self.evaluate_falsification(
            None,
            None,
            True,
        )

        self.assertEqual(
            result.result,
            "fail",
        )

    def test_unknown_criticality_defers_gate(self):

        result = self.evaluate_falsification(
            99,
            100,
            None,
        )

        self.assertEqual(
            result.result,
            "unknown",
        )

        self.assertIn(
            "CRITICALITY_ASSESSMENT_UNRESOLVED",
            result.reason_codes,
        )

    def test_insufficient_falsification_trials(self):

        result = self.evaluate_falsification(
            9,
            9,
            False,
        )

        self.assertEqual(
            result.result,
            "unknown",
        )

    def test_no_standalone_fr_threshold_is_invented(self):

        result = self.evaluate_falsification(
            4,
            10,
            False,
        )

        self.assertEqual(
            result.result,
            "pass",
        )

        self.assertIs(
            result.details[
                "standalone_fr_threshold_applied"
            ],
            False,
        )

        # A passing G3 result does not establish overall
        # eligibility. Low FR still affects VQS and CVS.

    def test_zero_falsification_trials(self):

        result = self.evaluate_falsification(
            0,
            0,
            False,
        )

        self.assertEqual(
            result.result,
            "unknown",
        )


# ============================================================
# 5. G4 - Evidence Quality
# ============================================================

class TestEvidenceQuality(GateTestCase):

    def test_declared_evidence_conditions_pass(self):

        result = evaluate_g4(
            self.certificate
        )

        self.assertEqual(
            result.result,
            "pass",
        )

        self.assertEqual(
            result.details["evidence_quality"],
            0.90,
        )

    def test_insufficient_evidence_fails_gate(self):

        self.certificate["hard_gates"][
            "required_evidence"
        ] = "fail"

        result = evaluate_g4(
            self.certificate
        )

        self.assertEqual(
            result.result,
            "fail",
        )

        self.assertIn(
            "EVIDENCE_REQUIREMENT_UNSATISFIED",
            result.reason_codes,
        )

    def test_unknown_evidence_sufficiency(self):

        self.certificate["hard_gates"][
            "required_evidence"
        ] = "unknown"

        self.assertEqual(
            evaluate_g4(
                self.certificate
            ).result,
            "unknown",
        )

    def test_unknown_evidence_quality(self):

        self.certificate["scores"][
            "evidence_quality"
        ] = None

        result = evaluate_g4(
            self.certificate
        )

        self.assertEqual(
            result.result,
            "unknown",
        )

        self.assertIn(
            "EVIDENCE_QUALITY_UNRESOLVED",
            result.reason_codes,
        )

    def test_invalid_evidence_quality(self):

        for value in (
            -0.01,
            1.01,
            True,
            "0.9",
        ):

            with self.subTest(value=value):

                self.certificate["scores"][
                    "evidence_quality"
                ] = value

                self.assertEqual(
                    evaluate_g4(
                        self.certificate
                    ).result,
                    "fail",
                )

    def test_evidence_level_is_not_automatically_numeric(self):

        result = evaluate_g4(
            self.certificate
        )

        self.assertIs(
            result.details[
                "evidence_level_used_as_numeric_score"
            ],
            False,
        )

    def test_declared_evidence_does_not_prove_independent_review(self):

        result = evaluate_g4(
            self.certificate
        )

        self.assertIs(
            result.details[
                "independent_evidence_review_completed"
            ],
            False,
        )


# ============================================================
# 6. G5 - Standard Usage Reliability
# ============================================================

class TestUsageReliability(GateTestCase):

    def evaluate_usage(
        self,
        successful,
        failed,
        unknown=0,
        rejected=0,
    ):

        self.certificate["observations"].update({
            "successful_usage": successful,
            "failed_usage": failed,
            "unknown_usage": unknown,
            "rejected_usage": rejected,
        })

        return evaluate_standard_g5(
            self.certificate,
            self.numeric(),
            self.policy,
        )

    def test_usage_reliability_passes(self):

        result = self.evaluate_usage(
            88,
            12,
        )

        self.assertEqual(
            result.result,
            "pass",
        )

        self.assertEqual(
            result.details["usage_reliability"],
            0.88,
        )

    def test_minimum_resolved_usage_boundary(self):

        result = self.evaluate_usage(
            8,
            2,
        )

        self.assertEqual(
            result.result,
            "pass",
        )

    def test_insufficient_resolved_usage(self):

        result = self.evaluate_usage(
            9,
            0,
        )

        self.assertEqual(
            result.result,
            "unknown",
        )

        self.assertIn(
            "INSUFFICIENT_USAGE_OBSERVATIONS",
            result.reason_codes,
        )

    def test_unknown_usage_does_not_reduce_ur(self):

        result = self.evaluate_usage(
            8,
            2,
            unknown=100,
        )

        self.assertEqual(
            result.details["usage_reliability"],
            0.8,
        )

        self.assertEqual(
            result.details["resolved_usage_outcomes"],
            10,
        )

    def test_rejected_usage_does_not_reduce_ur(self):

        result = self.evaluate_usage(
            8,
            2,
            rejected=100,
        )

        self.assertEqual(
            result.details["usage_reliability"],
            0.8,
        )

    def test_rejected_requests_do_not_satisfy_minimum_usage(self):

        result = self.evaluate_usage(
            1,
            0,
            rejected=100,
        )

        self.assertEqual(
            result.result,
            "unknown",
        )

    def test_zero_usage_denominator_remains_null(self):

        result = self.evaluate_usage(
            0,
            0,
        )

        self.assertIsNone(
            result.details["usage_reliability"]
        )

        self.assertEqual(
            result.result,
            "unknown",
        )

    def test_unknown_population_is_not_empty_population(self):

        result = self.evaluate_usage(
            None,
            None,
        )

        self.assertEqual(
            result.result,
            "unknown",
        )

        self.assertIn(
            "USAGE_POPULATION_UNRESOLVED",
            result.reason_codes,
        )


# ============================================================
# 7. Bootstrap entry conditions
# ============================================================

class TestBootstrapGate(GateTestCase):

    def setUp(self):

        self.certificate = (
            build_bootstrap_certificate()
        )

        self.policy = DEFAULT_POLICY

    def evaluate_bootstrap(self):

        return evaluate_bootstrap_g5(
            self.certificate,
            self.numeric(),
            self.policy,
        )

    def test_known_empty_usage_population(self):

        result = self.evaluate_bootstrap()

        self.assertEqual(
            result.result,
            "pass",
        )

        self.assertEqual(
            result.details[
                "resolved_usage_outcomes"
            ],
            0,
        )

        self.assertIsNone(
            result.details["usage_reliability"]
        )

    def test_bootstrap_does_not_authorize_normal_reuse(self):

        result = self.evaluate_bootstrap()

        self.assertIs(
            result.details[
                "bootstrap_authorizes_normal_reuse"
            ],
            False,
        )

    def test_unknown_empty_population_defers_bootstrap(self):

        self.certificate["provenance"][
            "observation_population"
        ][
            "usage_population_known_empty"
        ] = None

        result = self.evaluate_bootstrap()

        self.assertEqual(
            result.result,
            "unknown",
        )

    def test_unknown_usage_counts_defer_bootstrap(self):

        self.certificate["observations"].update({
            "successful_usage": None,
            "failed_usage": None,
        })

        result = self.evaluate_bootstrap()

        self.assertEqual(
            result.result,
            "unknown",
        )

    def test_new_bootstrap_is_rejected_after_resolved_usage(self):

        self.certificate["observations"].update({
            "successful_usage": 1,
            "failed_usage": 0,
        })

        result = self.evaluate_bootstrap()

        self.assertEqual(
            result.result,
            "fail",
        )

        self.assertIn(
            "BOOTSTRAP_INITIAL_POPULATION_NOT_EMPTY",
            result.reason_codes,
        )

    def test_bootstrap_requires_verified_state(self):

        self.certificate[
            "validation_status"
        ] = "candidate"

        self.assertEqual(
            self.evaluate_bootstrap().result,
            "fail",
        )

    def test_bootstrap_requires_dormant_state(self):

        self.certificate[
            "metabolic_status"
        ] = "active"

        self.assertEqual(
            self.evaluate_bootstrap().result,
            "fail",
        )

    def test_bootstrap_disabled_by_policy(self):

        self.policy = replace(
            DEFAULT_POLICY,
            bootstrap_enabled=False,
        )

        result = self.evaluate_bootstrap()

        self.assertEqual(
            result.result,
            "fail",
        )

        self.assertIn(
            "BOOTSTRAP_DISABLED_BY_POLICY",
            result.reason_codes,
        )

    def test_bootstrap_standard_scores_remain_null(self):

        self.assertIsNone(
            self.certificate["scores"][
                "verification_quality_score"
            ]
        )

        self.assertIsNone(
            self.certificate["scores"][
                "current_validity_score"
            ]
        )

        self.assertIsNone(
            self.certificate["scores"][
                "usage_reliability"
            ]
        )

    def test_bootstrap_scope_is_initial_issuance(self):

        result = self.evaluate_bootstrap()

        self.assertEqual(
            result.details["assessment_scope"],
            "initial-certificate-issuance",
        )

        # Existing cohort continuation is evaluated
        # separately by evaluate_reuse.py.


# ============================================================
# 8. Gate dispatch
# ============================================================

class TestGateDispatch(GateTestCase):

    def test_standard_g5_dispatch(self):

        result = evaluate_g5(
            self.certificate,
            self.numeric(),
            self.policy,
        )

        self.assertEqual(
            result.gate_name,
            "Usage Reliability",
        )

    def test_bootstrap_g5_dispatch(self):

        certificate = (
            build_bootstrap_certificate()
        )

        result = evaluate_g5(
            certificate,
            self.numeric(certificate),
            self.policy,
        )

        self.assertEqual(
            result.gate_name,
            "Bootstrap Entry",
        )

    def test_unknown_evaluation_mode_rejected(self):

        self.certificate[
            "evaluation_mode"
        ] = "unregistered-mode"

        with self.assertRaises(
            GateEvaluationError
        ):

            evaluate_g5(
                self.certificate,
                self.numeric(),
                self.policy,
            )


# ============================================================
# 9. Numerical verification
# ============================================================

class TestVerificationArithmetic(GateTestCase):

    def test_standard_verification_quality(self):

        numeric = self.numeric()

        self.assertEqual(
            numeric["quality"],
            Fraction("0.842"),
        )

    def test_standard_current_validity(self):

        numeric = self.numeric()

        self.assertEqual(
            numeric["validity"],
            Fraction("0.7999"),
        )

    def test_bootstrap_verification_quality(self):

        certificate = (
            build_bootstrap_certificate()
        )

        numeric = self.numeric(
            certificate
        )

        self.assertEqual(
            numeric["quality"],
            Fraction("0.8325"),
        )

    def test_bootstrap_current_validity(self):

        certificate = (
            build_bootstrap_certificate()
        )

        numeric = self.numeric(
            certificate
        )

        self.assertEqual(
            numeric["validity"],
            Fraction("0.790875"),
        )

    def test_missing_ev_does_not_renormalize_standard_vqs(self):

        self.certificate["scores"][
            "evidence_quality"
        ] = None

        numeric = self.numeric()

        self.assertIsNone(
            numeric["quality"]
        )

        self.assertIsNone(
            numeric["validity"]
        )

    def test_missing_ur_does_not_trigger_automatic_bootstrap(self):

        self.certificate["observations"].update({
            "successful_usage": None,
            "failed_usage": None,
        })

        numeric = self.numeric()

        self.assertIsNone(
            numeric["quality"]
        )

        self.assertEqual(
            self.certificate["evaluation_mode"],
            "standard",
        )

    def test_unknown_compatibility_preserves_vqs(self):

        self.certificate["scores"][
            "context_compatibility"
        ] = None

        numeric = self.numeric()

        self.assertEqual(
            numeric["quality"],
            Fraction("0.842"),
        )

        self.assertIsNone(
            numeric["validity"]
        )

    def test_zero_compatibility_is_not_unknown(self):

        self.certificate["scores"][
            "context_compatibility"
        ] = 0

        numeric = self.numeric()

        self.assertEqual(
            numeric["validity"],
            Fraction(0),
        )

    def test_updated_standard_score_after_bootstrap_cohort(self):

        self.certificate["observations"].update({
            "successful_usage": 8,
            "failed_usage": 2,
        })

        numeric = self.numeric()

        self.assertEqual(
            numeric["ur"],
            Fraction("0.8"),
        )

        self.assertEqual(
            numeric["quality"],
            Fraction("0.826"),
        )

        self.assertEqual(
            numeric["validity"],
            Fraction("0.7847"),
        )

        # Arithmetic only.
        # Standard verification still requires a new
        # independently resolved evaluation.


# ============================================================
# 10. Exact threshold and rounding tests
# ============================================================

class TestExactThresholds(GateTestCase):

    def assess_numeric(
        self,
        certificate,
    ) -> VerificationDecision:

        decision = new_assessment(
            certificate
        )

        evaluate_integrated_scores(
            certificate=certificate,
            numeric=self.numeric(certificate),
            policy=self.policy,
            decision=decision,
        )

        return decision

    def test_exact_cvs_threshold_passes(self):

        certificate = (
            build_threshold_certificate("1")
        )

        decision = self.assess_numeric(
            certificate
        )

        self.assertEqual(
            self.numeric(certificate)["validity"],
            Fraction("0.75"),
        )

        self.assert_reason(
            decision,
            "NUMERIC_VALIDITY_THRESHOLD_SATISFIED",
        )

    def test_rounded_score_cannot_override_exact_threshold(self):

        certificate = build_threshold_certificate(
            "0.9999999999999"
        )

        numeric = self.numeric(
            certificate
        )

        self.assertEqual(
            numeric["validity"],
            Fraction("0.749999999999925"),
        )

        self.assertEqual(
            score_snapshot(
                numeric["validity"]
            ),
            0.75,
        )

        decision = self.assess_numeric(
            certificate
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assert_reason(
            decision,
            "VALIDITY_BELOW_THRESHOLD",
        )

    def test_low_validity_is_deprecation_candidate(self):

        self.certificate["scores"][
            "context_compatibility"
        ] = 0.65

        decision = self.assess_numeric(
            self.certificate
        )

        self.assertEqual(
            decision.scores[
                "current_validity_score"
            ],
            0.5473,
        )

        self.assert_reason(
            decision,
            "DEPRECATION_REVIEW_CANDIDATE",
        )

    def test_exact_deprecation_threshold_is_not_below_threshold(self):

        certificate = (
            build_threshold_certificate("0.8")
        )

        decision = self.assess_numeric(
            certificate
        )

        self.assertEqual(
            self.numeric(certificate)["validity"],
            Fraction("0.60"),
        )

        codes = {
            finding.code
            for finding in decision.findings
        }

        self.assertNotIn(
            "DEPRECATION_REVIEW_CANDIDATE",
            codes,
        )

    def test_half_even_rounding_even_digit(self):

        value = Fraction(
            "0.1234567890125"
        )

        self.assertEqual(
            score_snapshot(value),
            0.123456789012,
        )

    def test_half_even_rounding_odd_digit(self):

        value = Fraction(
            "0.1234567890135"
        )

        self.assertEqual(
            score_snapshot(value),
            0.123456789014,
        )

    def test_null_score_serialization(self):

        self.assertIsNone(
            score_snapshot(None)
        )


# ============================================================
# 11. Numeric input validation
# ============================================================

class TestNumericInput(unittest.TestCase):

    def test_valid_score_values(self):

        for value in (
            0,
            1,
            0.5,
            Decimal("0.84"),
            Fraction(3, 4),
        ):

            with self.subTest(value=value):

                self.assertTrue(
                    valid_score(value)
                )

    def test_invalid_score_values(self):

        for value in (
            -1,
            1.01,
            True,
            False,
            None,
            "0.84",
            float("nan"),
            float("inf"),
            float("-inf"),
        ):

            with self.subTest(value=value):

                self.assertFalse(
                    valid_score(value)
                )

    def test_valid_observation_counts(self):

        for value in (
            0,
            1,
            100,
        ):

            with self.subTest(value=value):

                self.assertTrue(
                    is_count(value)
                )

    def test_invalid_observation_counts(self):

        for value in (
            -1,
            True,
            False,
            1.5,
            "10",
            None,
        ):

            with self.subTest(value=value):

                self.assertFalse(
                    is_count(value)
                )


# ============================================================
# 12. Additional mandatory conditions
# ============================================================

class TestMandatoryConditions(GateTestCase):

    def assess_conditions(
        self,
    ) -> VerificationDecision:

        decision = new_assessment(
            self.certificate
        )

        evaluate_mandatory_conditions(
            self.certificate,
            decision,
        )

        return decision

    def test_failed_mandatory_assumption(self):

        self.certificate["hard_gates"][
            "mandatory_assumptions"
        ] = "fail"

        decision = self.assess_conditions()

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assert_reason(
            decision,
            "MANDATORY_ASSUMPTIONS_FAILED",
        )

    def test_unknown_mandatory_assumption(self):

        self.certificate["hard_gates"][
            "mandatory_assumptions"
        ] = "unknown"

        decision = self.assess_conditions()

        self.assertEqual(
            decision.declared_condition_status,
            "deferred",
        )

        self.assert_reason(
            decision,
            "MANDATORY_ASSUMPTIONS_UNRESOLVED",
        )

    def test_failed_dependency_condition(self):

        self.certificate["hard_gates"][
            "required_dependencies"
        ] = "fail"

        decision = self.assess_conditions()

        self.assert_reason(
            decision,
            "REQUIRED_DEPENDENCIES_FAILED",
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

    def test_active_restriction_blocks_eligibility(self):

        self.certificate["hard_gates"][
            "blocking_restriction"
        ] = "fail"

        decision = self.assess_conditions()

        self.assert_reason(
            decision,
            "BLOCKING_RESTRICTION_FAILED",
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

    def test_permission_denial_prevents_reuse(self):

        self.certificate["hard_gates"][
            "reuse_permission"
        ] = "fail"

        decision = self.assess_conditions()

        self.assertIs(
            decision.normal_reuse_permission_denied,
            True,
        )

        self.assert_reason(
            decision,
            "REUSE_PERMISSION_NOT_GRANTED",
        )

        self.assert_no_authorization(
            decision
        )

    def test_observation_shortage_defers_verification(self):

        self.certificate["hard_gates"][
            "required_observations"
        ] = "fail"

        decision = self.assess_conditions()

        self.assert_reason(
            decision,
            "REQUIRED_OBSERVATIONS_UNSATISFIED",
        )

        self.assertEqual(
            decision.declared_condition_status,
            "deferred",
        )

    def test_pending_review_defers_verification(self):

        self.certificate["hard_gates"][
            "mandatory_review_pending"
        ] = True

        decision = self.assess_conditions()

        self.assert_reason(
            decision,
            "MANDATORY_REVIEW_PENDING",
        )


# ============================================================
# 13. Critical protection
# ============================================================

class TestCriticalProtection(GateTestCase):

    def test_critical_falsification_requires_p0(self):

        self.certificate["hard_gates"][
            "critical_falsification"
        ] = True

        decision = new_assessment(
            self.certificate
        )

        evaluate_critical_protection(
            self.certificate,
            decision,
        )

        self.assertIs(
            decision.protection_required,
            True,
        )

        self.assertEqual(
            decision.to_dict()[
                "protection_priority"
            ],
            "P0",
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

    def test_high_numeric_scores_cannot_override_criticality(self):

        self.certificate["observations"].update({
            "successful_reproductions": 98,
            "survived_falsification_trials": 99,
            "successful_usage": 98,
            "failed_usage": 2,
        })

        self.certificate["scores"].update({
            "evidence_quality": 0.97,
            "context_compatibility": 0.98,
        })

        self.certificate["hard_gates"][
            "critical_falsification"
        ] = True

        recalculate_scores(
            self.certificate
        )

        decision = new_assessment(
            self.certificate
        )

        evaluate_critical_protection(
            self.certificate,
            decision,
        )

        evaluate_integrated_scores(
            self.certificate,
            self.numeric(),
            self.policy,
            decision,
        )

        self.assertEqual(
            decision.scores[
                "verification_quality_score"
            ],
            0.981,
        )

        self.assertEqual(
            decision.scores[
                "current_validity_score"
            ],
            0.96138,
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assert_reason(
            decision,
            "CRITICAL_FALSIFICATION_OVERRIDE",
        )

        self.assertIs(
            decision.protection_required,
            True,
        )

    def test_missing_critical_scope_remains_unresolved(self):

        self.certificate["hard_gates"][
            "critical_falsification"
        ] = True

        self.certificate["metadata"].pop(
            "critical_falsification_scope",
            None,
        )

        decision = new_assessment(
            self.certificate
        )

        evaluate_critical_protection(
            self.certificate,
            decision,
        )

        self.assertEqual(
            decision.protection_scope["scope_type"],
            "unresolved",
        )

    def test_critical_scope_is_not_automatically_asset_wide(self):

        self.certificate["hard_gates"][
            "critical_falsification"
        ] = True

        scope = {
            "scope_type": "component",
            "context_id": "CTX-001",
            "component_refs": [4],
            "description":
                "Synthetic component-specific finding.",
        }

        self.certificate["metadata"][
            "critical_falsification_scope"
        ] = scope

        decision = new_assessment(
            self.certificate
        )

        evaluate_critical_protection(
            self.certificate,
            decision,
        )

        self.assertEqual(
            decision.protection_scope,
            scope,
        )

    def test_critical_protection_is_not_automatic_invalidation(self):

        self.certificate["hard_gates"][
            "critical_falsification"
        ] = True

        before = copy.deepcopy(
            self.certificate
        )

        decision = new_assessment(
            self.certificate
        )

        evaluate_critical_protection(
            self.certificate,
            decision,
        )

        self.assertEqual(
            self.certificate,
            before,
        )

        self.assertIs(
            decision.to_dict()[
                "operational_protection_applied"
            ],
            False,
        )

        self.assert_reason(
            decision,
            "NO_AUTOMATIC_FULL_SCOPE_INVALIDATION",
        )

    def test_rejection_precedes_deferred_findings(self):

        decision = new_assessment(
            self.certificate
        )

        decision.defer(
            "UNKNOWN_EVIDENCE",
            "Synthetic information shortage.",
        )

        decision.reject(
            "CRITICAL_FALSIFICATION",
            "Synthetic critical finding.",
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )


# ============================================================
# 14. Temporal validity
# ============================================================

class TestTemporalValidity(GateTestCase):

    def assess_time(
        self,
        at,
    ) -> VerificationDecision:

        decision = VerificationDecision(
            certificate=self.certificate,
            policy=self.policy,
            evaluated_at=at,
        )

        evaluate_temporal_conditions(
            self.certificate,
            at,
            decision,
        )

        return decision

    def test_review_deadline_before_expiration(self):

        self.certificate["review"][
            "review_due_at"
        ] = (
            NOW + timedelta(microseconds=1)
        ).isoformat()

        decision = self.assess_time(NOW)

        codes = {
            item.code
            for item in decision.findings
        }

        self.assertNotIn(
            "REVIEW_DEADLINE_REACHED",
            codes,
        )

    def test_review_deadline_is_inclusive(self):

        self.certificate["review"][
            "review_due_at"
        ] = NOW.isoformat()

        decision = self.assess_time(NOW)

        self.assert_reason(
            decision,
            "REVIEW_DEADLINE_REACHED",
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

    def test_missing_deadline_defers_verification(self):

        self.certificate["review"][
            "review_due_at"
        ] = None

        decision = self.assess_time(NOW)

        self.assert_reason(
            decision,
            "REVIEW_DEADLINE_UNRESOLVED",
        )

    def test_future_certificate_cannot_be_used(self):

        self.certificate["issued_at"] = (
            NOW + timedelta(hours=1)
        ).isoformat()

        decision = self.assess_time(NOW)

        self.assert_reason(
            decision,
            "CERTIFICATE_NOT_YET_ISSUED",
        )

    def test_evaluation_cannot_follow_issuance(self):

        self.certificate["evaluated_at"] = (
            NOW + timedelta(minutes=1)
        ).isoformat()

        decision = self.assess_time(NOW)

        self.assert_reason(
            decision,
            "CERTIFICATE_TEMPORAL_ORDER_INVALID",
        )

    def test_missing_last_verified_timestamp(self):

        self.certificate["review"][
            "last_verified_at"
        ] = None

        decision = self.assess_time(NOW)

        self.assert_reason(
            decision,
            "LAST_VERIFICATION_TIME_UNRESOLVED",
        )

    def test_timezone_is_required(self):

        with self.assertRaises(
            GateEvaluationError
        ):

            self.assess_time(
                NOW.replace(tzinfo=None)
            )


# ============================================================
# 15. Observation population integrity
# ============================================================

class TestObservationPopulation(GateTestCase):

    def assess_population(
        self,
    ) -> VerificationDecision:

        decision = new_assessment(
            self.certificate
        )

        evaluate_population_metadata(
            self.certificate,
            decision,
        )

        return decision

    def test_duplicate_observation_reference(self):

        reference = (
            "70000000-0000-4000-8000-000000000021"
        )

        self.certificate["provenance"][
            "validation_event_refs"
        ] = [
            reference,
            reference,
        ]

        decision = self.assess_population()

        self.assert_reason(
            decision,
            "DUPLICATE_OBSERVATION_REFERENCES",
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

    def test_cross_population_duplicate_reference(self):

        reference = (
            "70000000-0000-4000-8000-000000000021"
        )

        self.certificate["provenance"][
            "validation_event_refs"
        ] = [reference]

        self.certificate["provenance"][
            "usage_event_refs"
        ] = [reference]

        decision = self.assess_population()

        self.assert_reason(
            decision,
            "DUPLICATE_OBSERVATION_REFERENCES",
        )

    def test_population_cutoff_cannot_follow_evaluation(self):

        self.certificate["provenance"][
            "observation_population"
        ][
            "population_cutoff_at"
        ] = (
            NOW + timedelta(days=1)
        ).isoformat()

        decision = self.assess_population()

        self.assert_reason(
            decision,
            "OBSERVATION_CUTOFF_INVALID",
        )

    def test_declared_complete_population_is_not_authenticated(self):

        self.certificate["provenance"][
            "observation_population"
        ][
            "population_complete"
        ] = True

        decision = self.assess_population()

        self.assertIs(
            decision.to_dict()[
                "observation_population_authenticated"
            ],
            False,
        )

        self.assert_reason(
            decision,
            "POPULATION_COMPLETENESS_NOT_AUTHENTICATED",
        )


# ============================================================
# 16. Existing certificate decisions
# ============================================================

class TestHistoricalDecisionPreservation(GateTestCase):

    def test_rejected_certificate_cannot_be_promoted(self):

        mark_rejected(
            self.certificate
        )

        decision = new_assessment(
            self.certificate
        )

        evaluate_existing_decision(
            self.certificate,
            decision,
        )

        self.assert_reason(
            decision,
            "EXISTING_VERIFICATION_REJECTED",
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

    def test_deferred_certificate_cannot_be_promoted(self):

        mark_deferred(
            self.certificate
        )

        decision = new_assessment(
            self.certificate
        )

        evaluate_existing_decision(
            self.certificate,
            decision,
        )

        self.assert_reason(
            decision,
            "EXISTING_VERIFICATION_DEFERRED",
        )

        self.assertEqual(
            decision.declared_condition_status,
            "deferred",
        )

    def test_bootstrap_normal_authorization_is_invalid(self):

        certificate = (
            build_bootstrap_certificate()
        )

        certificate["decision"][
            "authorized_reuse_mode"
        ] = "normal"

        decision = new_assessment(
            certificate
        )

        evaluate_existing_decision(
            certificate,
            decision,
        )

        self.assert_reason(
            decision,
            "BOOTSTRAP_AUTHORIZATION_MODE_INVALID",
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )


# ============================================================
# 17. Integrated verification gate tests
# ============================================================

class TestIntegratedVerification(GateTestCase):

    def test_synthetic_baseline_integrity(self):

        errors = validate_certificate(
            self.certificate
        )

        self.assertFalse(
            errors,
            errors,
        )

    def test_all_five_gates_are_evaluated(self):

        decision = self.evaluate()

        self.assertEqual(
            [gate.gate_id for gate in decision.gates],
            ["G1", "G2", "G3", "G4", "G5"],
        )

    def test_passing_declared_gates_do_not_authorize_operations(self):

        decision = self.evaluate()

        self.assertTrue(
            all(
                gate.result == "pass"
                for gate in decision.gates
            )
        )

        self.assertEqual(
            decision.declared_condition_status,
            "eligible",
        )

        self.assertEqual(
            decision.decision_status,
            "deferred",
        )

        self.assert_no_authorization(
            decision
        )

    def test_structural_failure_rejects_integrated_verification(self):

        self.certificate["hard_gates"][
            "structural_integrity"
        ] = "fail"

        mark_rejected(
            self.certificate
        )

        decision = self.evaluate()

        self.assert_reason(
            decision,
            "G1_FAILED",
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

    def test_reproduction_failure_rejects_integrated_verification(self):

        self.certificate["observations"].update({
            "reproduction_trials": 100,
            "successful_reproductions": 69,
        })

        recalculate_scores(
            self.certificate
        )

        mark_rejected(
            self.certificate
        )

        decision = self.evaluate()

        self.assert_reason(
            decision,
            "G2_FAILED",
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

    def test_evidence_shortage_is_deferred_not_proof_of_falsity(self):

        self.certificate["hard_gates"][
            "required_evidence"
        ] = "fail"

        self.certificate["scores"][
            "evidence_quality"
        ] = None

        recalculate_scores(
            self.certificate
        )

        mark_deferred(
            self.certificate
        )

        decision = self.evaluate()

        self.assert_reason(
            decision,
            "G4_EVIDENCE_INSUFFICIENT",
        )

        self.assertEqual(
            decision.decision_status,
            "deferred",
        )

        self.assertIsNone(
            decision.scores[
                "verification_quality_score"
            ]
        )

    def test_critical_falsification_rejects_integrated_verification(self):

        self.certificate["hard_gates"][
            "critical_falsification"
        ] = True

        mark_rejected(
            self.certificate
        )

        decision = self.evaluate()

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assertIs(
            decision.protection_required,
            True,
        )

        self.assert_reason(
            decision,
            "CRITICAL_FALSIFICATION_OVERRIDE",
        )

    def test_certificate_arithmetic_tampering_is_detected(self):

        self.certificate["scores"][
            "current_validity_score"
        ] = 0.99

        with self.assertRaises(
            GateEvaluationError
        ):

            self.evaluate()

    def test_mismatched_policy_identity(self):

        self.certificate[
            "policy_id"
        ] = "UNSUPPORTED-POLICY"

        with self.assertRaises(
            GateEvaluationError
        ):

            self.evaluate()

    def test_verification_does_not_modify_certificate(self):

        original = copy.deepcopy(
            self.certificate
        )

        self.evaluate()

        self.assertEqual(
            self.certificate,
            original,
        )

    def test_bootstrap_only_establishes_declared_candidate(self):

        certificate = (
            build_bootstrap_certificate()
        )

        decision = self.evaluate(
            certificate
        )

        self.assertEqual(
            decision.declared_condition_status,
            "eligible",
        )

        self.assertEqual(
            decision.hypothetical_reuse_mode,
            "evaluation",
        )

        self.assertEqual(
            decision.decision_status,
            "deferred",
        )

        self.assert_no_authorization(
            decision
        )


# ============================================================
# 18. Unissued certificate candidates
# ============================================================

class TestCertificateCandidates(GateTestCase):

    def build_candidate(self) -> dict:

        decision = self.evaluate()

        return build_certificate_candidate(
            decision
        )

    def test_candidate_has_new_identity(self):

        result = self.build_candidate()

        candidate = result["candidate"]

        self.assertNotEqual(
            candidate["certificate_id"],
            CERTIFICATE_ID,
        )

        self.assertTrue(
            candidate["certificate_id"].startswith(
                "VGS-CANDIDATE-"
            )
        )

    def test_candidate_preserves_source_reference(self):

        result = self.build_candidate()

        self.assertEqual(
            result["source_certificate_ref"],
            CERTIFICATE_ID,
        )

    def test_candidate_is_not_authoritative_certificate(self):

        result = self.build_candidate()

        self.assertEqual(
            result["document_type"],
            "verification-certificate-candidate",
        )

        self.assertEqual(
            result["candidate_status"],
            "unissued",
        )

        self.assertIs(
            result["authoritative_certificate"],
            False,
        )

        self.assertIs(
            result["schema_conformance_claimed"],
            False,
        )

    def test_unissued_candidate_has_no_issuance_timestamp(self):

        candidate = (
            self.build_candidate()["candidate"]
        )

        self.assertNotIn(
            "issued_at",
            candidate,
        )

    def test_candidate_grants_no_reuse(self):

        candidate = (
            self.build_candidate()["candidate"]
        )

        self.assertEqual(
            candidate["decision"][
                "authorized_reuse_mode"
            ],
            "none",
        )

        self.assertIs(
            candidate["metadata"][
                "candidate_may_authorize_reuse"
            ],
            False,
        )

    def test_candidate_does_not_renew_verification(self):

        candidate = (
            self.build_candidate()["candidate"]
        )

        self.assertEqual(
            candidate["review"][
                "last_verified_at"
            ],
            self.certificate["review"][
                "last_verified_at"
            ],
        )

        self.assertEqual(
            candidate["review"][
                "review_due_at"
            ],
            self.certificate["review"][
                "review_due_at"
            ],
        )

        self.assertIs(
            candidate["review"][
                "review_required"
            ],
            True,
        )

    def test_candidate_does_not_formally_supersede_source(self):

        candidate = (
            self.build_candidate()["candidate"]
        )

        self.assertIs(
            candidate["metadata"][
                "formal_supersession_performed"
            ],
            False,
        )

    def test_candidate_preserves_source_document(self):

        original = copy.deepcopy(
            self.certificate
        )

        self.build_candidate()

        self.assertEqual(
            self.certificate,
            original,
        )

    def test_candidate_is_independent_copy(self):

        result = self.build_candidate()

        result["candidate"]["scores"][
            "evidence_quality"
        ] = 0

        self.assertEqual(
            self.certificate["scores"][
                "evidence_quality"
            ],
            0.9,
        )

    def test_candidate_can_be_serialized(self):

        result = self.build_candidate()

        encoded = json.dumps(
            result,
            allow_nan=False,
        )

        self.assertEqual(
            json.loads(encoded),
            result,
        )


# ============================================================
# 19. Registry resolution
# ============================================================

class TestRegistryResolution(GateTestCase):

    def test_default_policy_resolves(self):

        policy = resolve_policy(
            self.certificate
        )

        self.assertEqual(
            policy,
            DEFAULT_POLICY,
        )

    def test_unknown_policy_version_is_rejected(self):

        self.certificate[
            "policy_version"
        ] = "99.0.0"

        with self.assertRaises(
            GateEvaluationError
        ):

            resolve_policy(
                self.certificate
            )

    def test_standard_profiles_resolve(self):

        resolve_profiles(
            self.certificate
        )

    def test_bootstrap_profiles_resolve(self):

        resolve_profiles(
            build_bootstrap_certificate()
        )

    def test_formula_mode_mismatch_is_rejected(self):

        self.certificate[
            "formula_profile"
        ] = "vqs-bootstrap-v0.1"

        with self.assertRaises(
            GateEvaluationError
        ):

            resolve_profiles(
                self.certificate
            )

    def test_unknown_formula_version_is_rejected(self):

        self.certificate[
            "formula_version"
        ] = "99.0.0"

        with self.assertRaises(
            GateEvaluationError
        ):

            resolve_profiles(
                self.certificate
            )

    def test_research_evidence_profile_is_not_implicitly_enabled(self):

        self.certificate[
            "evidence_profile"
        ] = "formal-reasoning-v0.1"

        with self.assertRaises(
            GateEvaluationError
        ):

            resolve_profiles(
                self.certificate
            )


# ============================================================
# 20. Operational authorization boundary
# ============================================================

class TestOperationalBoundary(GateTestCase):

    def test_simulated_verification_cannot_grant_authority(self):

        decision = self.evaluate()

        self.assert_no_authorization(
            decision
        )

        self.assert_reason(
            decision,
            "NONEMPIRICAL_EVALUATION",
        )

    def test_empirical_label_alone_does_not_grant_authority(self):

        # A fabricated empirical label is used only
        # to test the static evaluator's trust boundary.

        self.certificate[
            "evaluation_basis"
        ] = "empirical"

        decision = self.evaluate()

        self.assertEqual(
            decision.decision_status,
            "deferred",
        )

        self.assert_no_authorization(
            decision
        )

    def test_independent_adapter_is_required(self):

        decision = self.evaluate()

        self.assert_reason(
            decision,
            "AUTHENTICATED_VERIFICATION_ADAPTER_REQUIRED",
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
# 21. Repository regression tests
# ============================================================

class TestRepositoryVerification(unittest.TestCase):

    def evaluate_fixture(
        self,
        filename: str,
    ) -> VerificationDecision:

        certificate = load_json(
            EXAMPLE_DIR / filename
        )

        errors = validate_certificate(
            certificate
        )

        self.assertFalse(
            errors,
            errors,
        )

        from scripts.validate import parse_datetime

        evaluated_at = (
            parse_datetime(
                certificate["issued_at"]
            )
            + timedelta(seconds=1)
        )

        return evaluate_gate(
            certificate=certificate,
            policy=DEFAULT_POLICY,
            evaluated_at=evaluated_at,
        )

    def test_existing_standard_certificate_remains_deferred(self):

        decision = self.evaluate_fixture(
            "verification-certificate.json"
        )

        self.assertEqual(
            decision.decision_status,
            "deferred",
        )

        self.assertIsNone(
            decision.scores[
                "current_validity_score"
            ]
        )

    def test_existing_insufficient_evidence_fixture(self):

        decision = self.evaluate_fixture(
            "insufficient-evidence.json"
        )

        self.assertEqual(
            decision.decision_status,
            "deferred",
        )

        self.assertIsNone(
            decision.scores["evidence_quality"]
        )

        self.assertIsNone(
            decision.scores[
                "verification_quality_score"
            ]
        )

    def test_existing_bootstrap_fixture(self):

        decision = self.evaluate_fixture(
            "bootstrap-evaluation.json"
        )

        self.assertEqual(
            decision.declared_condition_status,
            "eligible",
        )

        self.assertEqual(
            decision.decision_status,
            "deferred",
        )

        self.assertEqual(
            decision.scores[
                "bootstrap_verification_quality_score"
            ],
            0.8325,
        )

        self.assertEqual(
            decision.scores[
                "bootstrap_current_validity_score"
            ],
            0.790875,
        )

        self.assertIsNone(
            decision.scores[
                "current_validity_score"
            ]
        )

        self.assertEqual(
            decision.to_dict()[
                "authorized_reuse_mode"
            ],
            "none",
        )

    def test_existing_critical_falsification_overrides_fr(self):

        event = load_json(
            EXAMPLE_DIR
            / "critical-falsification.json"
        )

        certificate = (
            build_test_certificate()
        )

        certificate["observations"].update({
            "falsification_trials":
                event["valid_trials"],

            "survived_falsification_trials":
                event["successful_trials"],
        })

        certificate["hard_gates"][
            "critical_falsification"
        ] = event["critical_falsification"]

        numeric = certificate_numeric_assessment(
            certificate
        )

        result = evaluate_g3(
            certificate,
            numeric,
            DEFAULT_POLICY,
        )

        self.assertEqual(
            numeric["fr"],
            Fraction("0.99"),
        )

        self.assertEqual(
            result.result,
            "fail",
        )

        self.assertIn(
            "CRITICAL_FALSIFICATION",
            result.reason_codes,
        )

        # This is a gate-level regression test.
        # It does not join unrelated asset identities
        # into a real observation population.


# ============================================================
# Test entry point
# ============================================================

if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )
