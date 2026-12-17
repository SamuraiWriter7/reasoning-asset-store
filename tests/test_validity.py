#!/usr/bin/env python3

"""
Reasoning Asset Store (RAS)
Current Validity Evaluation Tests

Version: 0.1.0
Organization: Kazene Research Institute

Coverage:
    - Historical verification quality
    - Current contextual compatibility
    - Current validity calculations
    - Exact validity thresholds
    - Review deadlines
    - Review age indicators
    - Calendar-based inactivity
    - Context and dependency drift
    - Critical falsification precedence
    - Current assessment identity
    - Metabolism recommendations
    - Bootstrap validity separation
    - Operational authorization boundaries
    - State immutability

Principles:
    - Historical verification is not current eligibility.
    - Time alone does not invalidate reasoning.
    - Unknown values must remain unknown.
    - Inactivity is not semantic invalidity.
    - Critical findings override numerical scores.
    - Recommendations do not commit state transitions.

All positive assessment scenarios use synthetic data.

No test modifies persistent reasoning assets,
issues certificates, or authorizes operational reuse.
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

TEST_DIR = ROOT / "tests"
EXAMPLE_DIR = ROOT / "examples"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

if str(TEST_DIR) not in sys.path:
    sys.path.insert(0, str(TEST_DIR))


from scripts.validate import (
    load_json,
    parse_datetime,
    validate_reasoning_object,
    validate_certificate,
)

from scripts.evaluate_gate import (
    DEFAULT_POLICY,
)

from scripts.evaluate_validity import (
    CurrentAssessment,
    ValidityDecision,
    ValidityEvaluationError,
    MetabolismRecommendation,
    calculate_current_validity,
    calculate_validity_difference,
    calculate_review_age_index,
    classify_validity,
    signed_score_snapshot,
    add_calendar_years,
    elapsed_seconds,
    deadline_reached,
    resolve_protection_scope,
    prioritize_recommendations,
    evaluate_validity,
)

from test_reuse import (
    build_test_asset,
    build_test_certificate,
    build_bootstrap_certificate,
    NOW,
    RECORD_ID,
    ASSET_ID,
    CERTIFICATE_ID,
    CONTEXT_ID,
)


# ============================================================
# Constants
# ============================================================

UTC = timezone.utc

REVIEW_DEADLINE = datetime(
    2027, 12, 16, 1, 20,
    tzinfo=UTC,
)

EXPECTED_HISTORICAL_VQS = Fraction("0.842")

EXPECTED_HISTORICAL_CVS = Fraction("0.7999")

EXPECTED_BOOTSTRAP_VQS = Fraction("0.8325")

EXPECTED_BOOTSTRAP_CVS = Fraction("0.790875")

OTHER_RECORD_ID = (
    "10000000-0000-4000-8000-000000000091"
)

USAGE_EVENT_REF = (
    "40000000-0000-4000-8000-000000000091"
)

ASSESSMENT_EVENT_REF = (
    "70000000-0000-4000-8000-000000000091"
)


# ============================================================
# Synthetic current assessment
# ============================================================

def build_current_assessment(
    asset: dict,
    certificate: dict,
    evaluated_at: datetime = NOW,
) -> CurrentAssessment:

    return CurrentAssessment(
        record_id=asset["record_id"],

        asset_version=asset["version"],

        state_revision=asset["state_revision"],

        context_id=certificate["context_id"],

        certificate_ref=certificate["certificate_id"],

        assessed_at=evaluated_at,

        assessment_basis="simulation",

        structural_integrity="pass",

        mandatory_assumptions="pass",

        required_dependencies="pass",

        evidence_sufficiency="pass",

        observation_integrity="pass",

        current_policy_resolved=True,

        certificate_history_resolved=True,

        certificate_current=True,

        historical_quality_still_applicable=True,

        context_compatibility=Fraction("0.95"),

        material_context_drift=False,

        blocking_restriction=False,

        critical_falsification=False,

        critical_scope=None,

        material_critical_suspicion=False,

        usage_history_complete=True,

        last_qualified_usage_at=(
            evaluated_at - timedelta(minutes=1)
        ),

        usage_history_refs=(
            USAGE_EVENT_REF,
        ),

        assessment_event_refs=(
            ASSESSMENT_EVENT_REF,
        ),
    )


# ============================================================
# Shared test case
# ============================================================

class ValidityTestCase(unittest.TestCase):

    def setUp(self):

        self.asset = build_test_asset()

        self.certificate = build_test_certificate()

        self.assessment = build_current_assessment(
            self.asset,
            self.certificate,
        )

        self.policy = DEFAULT_POLICY

        self.assertFalse(
            validate_reasoning_object(self.asset),
            "Invalid synthetic asset baseline.",
        )

        self.assertFalse(
            validate_certificate(self.certificate),
            "Invalid synthetic certificate baseline.",
        )

    def evaluate(
        self,
        assessment=None,
        evaluated_at=NOW,
        environment="simulation",
    ) -> ValidityDecision:

        current = (
            self.assessment
            if assessment is None
            else assessment
        )

        return evaluate_validity(
            asset=self.asset,
            certificate=self.certificate,
            context_id=CONTEXT_ID,
            assessment=current,
            evaluated_at=evaluated_at,
            policy=self.policy,
            environment=environment,
        )

    def evaluate_without_assessment(
        self,
        evaluated_at=NOW,
    ) -> ValidityDecision:

        return evaluate_validity(
            asset=self.asset,
            certificate=self.certificate,
            context_id=CONTEXT_ID,
            assessment=None,
            evaluated_at=evaluated_at,
            policy=self.policy,
            environment="simulation",
        )

    def assert_reason(
        self,
        decision: ValidityDecision,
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

    def assert_recommendation(
        self,
        decision: ValidityDecision,
        priority: str,
        operation: str,
    ):

        matching = [
            item
            for item in decision.recommendations
            if (
                item.priority_class == priority
                and item.operation == operation
            )
        ]

        self.assertTrue(
            matching,
            decision.to_dict(),
        )

        return matching[0]

    def assert_no_authorization(
        self,
        decision: ValidityDecision,
    ):

        output = decision.to_dict()

        for key in (
            "current_assessment_authenticated",
            "current_validity_independently_established",
            "operational_reuse_authorized",
            "operational_activation_authorized",
            "operational_protection_applied",
            "state_mutation_performed",
            "certificate_modified",
        ):

            with self.subTest(field=key):

                self.assertIs(
                    output[key],
                    False,
                )

        self.assertEqual(
            output["state_revision_increment"],
            0,
        )


# ============================================================
# 1. Current validity arithmetic
# ============================================================

class TestValidityArithmetic(unittest.TestCase):

    def test_standard_current_validity(self):

        result = calculate_current_validity(
            "0.842" if False else Fraction("0.842"),
            Fraction("0.95"),
        )

        self.assertEqual(
            result,
            Fraction("0.7999"),
        )

    def test_reduced_context_compatibility(self):

        result = calculate_current_validity(
            Fraction("0.842"),
            Fraction("0.65"),
        )

        self.assertEqual(
            result,
            Fraction("0.5473"),
        )

    def test_context_compatibility_one_preserves_quality(self):

        result = calculate_current_validity(
            Fraction("0.842"),
            Fraction(1),
        )

        self.assertEqual(
            result,
            Fraction("0.842"),
        )

    def test_zero_context_is_not_unknown(self):

        self.assertEqual(
            calculate_current_validity(
                Fraction("0.842"),
                Fraction(0),
            ),
            Fraction(0),
        )

    def test_unknown_context_produces_null(self):

        self.assertIsNone(
            calculate_current_validity(
                Fraction("0.842"),
                None,
            )
        )

    def test_unknown_quality_produces_null(self):

        self.assertIsNone(
            calculate_current_validity(
                None,
                Fraction("0.95"),
            )
        )

    def test_two_unknown_inputs_remain_unknown(self):

        self.assertIsNone(
            calculate_current_validity(
                None,
                None,
            )
        )

    def test_negative_score_rejected(self):

        with self.assertRaises(
            ValidityEvaluationError
        ):

            calculate_current_validity(
                Fraction("-0.01"),
                Fraction("0.95"),
            )

    def test_score_above_one_rejected(self):

        with self.assertRaises(
            ValidityEvaluationError
        ):

            calculate_current_validity(
                Fraction("0.842"),
                Fraction("1.01"),
            )

    def test_boolean_score_rejected(self):

        with self.assertRaises(
            ValidityEvaluationError
        ):

            calculate_current_validity(
                True,
                Fraction("0.95"),
            )

    def test_validity_difference_can_be_negative(self):

        result = calculate_validity_difference(
            Fraction("0.7999"),
            Fraction("0.5473"),
        )

        self.assertEqual(
            result,
            Fraction("-0.2526"),
        )

    def test_validity_difference_can_be_positive(self):

        result = calculate_validity_difference(
            Fraction("0.7999"),
            Fraction("0.85056"),
        )

        self.assertEqual(
            result,
            Fraction("0.05066"),
        )

    def test_unknown_difference_remains_null(self):

        self.assertIsNone(
            calculate_validity_difference(
                Fraction("0.7999"),
                None,
            )
        )

    def test_signed_score_snapshot(self):

        self.assertEqual(
            signed_score_snapshot(
                Fraction("-0.2526")
            ),
            -0.2526,
        )


# ============================================================
# 2. Exact validity thresholds
# ============================================================

class TestValidityThresholds(unittest.TestCase):

    def test_exact_normal_threshold(self):

        self.assertEqual(
            classify_validity(
                Fraction("0.75")
            ),
            "sufficient",
        )

    def test_below_normal_threshold(self):

        self.assertEqual(
            classify_validity(
                Fraction("0.749999999999925")
            ),
            "review-required",
        )

    def test_above_normal_threshold(self):

        self.assertEqual(
            classify_validity(
                Fraction("0.7500000000001")
            ),
            "sufficient",
        )

    def test_exact_deprecation_threshold(self):

        self.assertEqual(
            classify_validity(
                Fraction("0.60")
            ),
            "review-required",
        )

    def test_below_deprecation_threshold(self):

        self.assertEqual(
            classify_validity(
                Fraction("0.599999999999")
            ),
            "deprecation-candidate",
        )

    def test_zero_validity_is_deprecation_candidate(self):

        self.assertEqual(
            classify_validity(
                Fraction(0)
            ),
            "deprecation-candidate",
        )

    def test_unknown_validity_is_not_deprecation(self):

        self.assertEqual(
            classify_validity(None),
            "unknown",
        )

    def test_bootstrap_threshold_is_separate(self):

        self.assertEqual(
            classify_validity(
                Fraction("0.75"),
                evaluation_mode="bootstrap",
            ),
            "bootstrap-numeric-candidate",
        )

    def test_low_bootstrap_validity_requires_review(self):

        self.assertEqual(
            classify_validity(
                Fraction("0.59"),
                evaluation_mode="bootstrap",
            ),
            "bootstrap-review-required",
        )

    def test_unknown_evaluation_mode_rejected(self):

        with self.assertRaises(
            ValidityEvaluationError
        ):

            classify_validity(
                Fraction("0.80"),
                evaluation_mode="undefined",
            )


# ============================================================
# 3. Review Age Index
# ============================================================

class TestReviewAgeIndex(unittest.TestCase):

    def setUp(self):

        self.verified_at = datetime(
            2026, 1, 1,
            tzinfo=UTC,
        )

        self.deadline = (
            self.verified_at
            + timedelta(days=100)
        )

    def test_review_age_at_verification(self):

        self.assertEqual(
            calculate_review_age_index(
                self.verified_at,
                self.deadline,
                self.verified_at,
            ),
            Fraction(0),
        )

    def test_review_age_at_half_interval(self):

        self.assertEqual(
            calculate_review_age_index(
                self.verified_at,
                self.deadline,
                self.verified_at
                + timedelta(days=50),
            ),
            Fraction("0.5"),
        )

    def test_review_age_at_deadline(self):

        self.assertEqual(
            calculate_review_age_index(
                self.verified_at,
                self.deadline,
                self.deadline,
            ),
            Fraction(1),
        )

    def test_review_age_can_exceed_one(self):

        self.assertEqual(
            calculate_review_age_index(
                self.verified_at,
                self.deadline,
                self.verified_at
                + timedelta(days=120),
            ),
            Fraction("1.2"),
        )

    def test_missing_verification_timestamp(self):

        self.assertIsNone(
            calculate_review_age_index(
                None,
                self.deadline,
                self.deadline,
            )
        )

    def test_missing_review_deadline(self):

        self.assertIsNone(
            calculate_review_age_index(
                self.verified_at,
                None,
                self.deadline,
            )
        )

    def test_zero_review_interval_rejected(self):

        with self.assertRaises(
            ValidityEvaluationError
        ):

            calculate_review_age_index(
                self.verified_at,
                self.verified_at,
                self.verified_at,
            )

    def test_negative_review_interval_rejected(self):

        with self.assertRaises(
            ValidityEvaluationError
        ):

            calculate_review_age_index(
                self.verified_at,
                self.verified_at
                - timedelta(days=1),
                self.verified_at,
            )

    def test_evaluation_before_verification_rejected(self):

        with self.assertRaises(
            ValidityEvaluationError
        ):

            calculate_review_age_index(
                self.verified_at,
                self.deadline,
                self.verified_at
                - timedelta(seconds=1),
            )

    def test_elapsed_time_preserves_microseconds(self):

        self.assertEqual(
            elapsed_seconds(
                self.verified_at,
                self.verified_at
                + timedelta(
                    seconds=1,
                    microseconds=500000,
                ),
            ),
            Fraction("1.5"),
        )


# ============================================================
# 4. Calendar-based temporal calculations
# ============================================================

class TestCalendarCalculations(unittest.TestCase):

    def test_three_calendar_years(self):

        original = datetime(
            2026, 12, 16, 12, 30,
            tzinfo=UTC,
        )

        self.assertEqual(
            add_calendar_years(original, 3),
            datetime(
                2029, 12, 16, 12, 30,
                tzinfo=UTC,
            ),
        )

    def test_leap_day_normalization(self):

        original = datetime(
            2024, 2, 29, 12, 0,
            tzinfo=UTC,
        )

        self.assertEqual(
            add_calendar_years(original, 3),
            datetime(
                2027, 2, 28, 12, 0,
                tzinfo=UTC,
            ),
        )

    def test_leap_day_preserved_in_leap_year(self):

        original = datetime(
            2024, 2, 29, 12, 0,
            tzinfo=UTC,
        )

        self.assertEqual(
            add_calendar_years(original, 4),
            datetime(
                2028, 2, 29, 12, 0,
                tzinfo=UTC,
            ),
        )

    def test_calendar_calculation_uses_utc(self):

        jst = timezone(
            timedelta(hours=9)
        )

        original = datetime(
            2024, 3, 1, 1, 0,
            tzinfo=jst,
        )

        expected = datetime(
            2027, 2, 28, 16, 0,
            tzinfo=UTC,
        )

        self.assertEqual(
            add_calendar_years(original, 3),
            expected,
        )

    def test_naive_timestamp_rejected(self):

        with self.assertRaises(
            ValidityEvaluationError
        ):

            add_calendar_years(
                datetime(2026, 1, 1),
                3,
            )

    def test_negative_years_rejected(self):

        with self.assertRaises(
            ValidityEvaluationError
        ):

            add_calendar_years(
                NOW,
                -1,
            )

    def test_boolean_years_rejected(self):

        with self.assertRaises(
            ValidityEvaluationError
        ):

            add_calendar_years(
                NOW,
                True,
            )


# ============================================================
# 5. Historical and current score separation
# ============================================================

class TestHistoricalQuality(ValidityTestCase):

    def test_historical_quality_preserved(self):

        decision = self.evaluate()

        self.assertEqual(
            decision.historical_quality,
            EXPECTED_HISTORICAL_VQS,
        )

        self.assertEqual(
            decision.historical_validity,
            EXPECTED_HISTORICAL_CVS,
        )

    def test_current_validity_with_unchanged_context(self):

        decision = self.evaluate()

        self.assertEqual(
            decision.current_validity,
            Fraction("0.7999"),
        )

        self.assertEqual(
            decision.validity_difference,
            Fraction(0),
        )

        self.assertEqual(
            decision.validity_band,
            "sufficient",
        )

    def test_current_context_does_not_rewrite_historical_vqs(self):

        assessment = replace(
            self.assessment,
            context_compatibility=Fraction("0.65"),
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.historical_quality,
            Fraction("0.842"),
        )

        self.assertEqual(
            decision.historical_validity,
            Fraction("0.7999"),
        )

        self.assertEqual(
            decision.current_validity,
            Fraction("0.5473"),
        )

    def test_unknown_current_context_preserves_historical_quality(self):

        assessment = replace(
            self.assessment,
            context_compatibility=None,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.historical_quality,
            Fraction("0.842"),
        )

        self.assertIsNone(
            decision.current_validity
        )

    def test_historical_quality_requires_current_applicability(self):

        assessment = replace(
            self.assessment,
            historical_quality_still_applicable=None,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "HISTORICAL_QUALITY_NOT_REESTABLISHED",
        )

    def test_missing_current_assessment_does_not_inherit_cvs(self):

        decision = self.evaluate_without_assessment()

        self.assertEqual(
            decision.historical_validity,
            Fraction("0.7999"),
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "CURRENT_ASSESSMENT_MISSING",
        )


# ============================================================
# 6. Review deadline enforcement
# ============================================================

class TestReviewDeadline(ValidityTestCase):

    def test_deadline_helper_before_boundary(self):

        self.assertIs(
            deadline_reached(
                REVIEW_DEADLINE,
                REVIEW_DEADLINE
                - timedelta(microseconds=1),
            ),
            False,
        )

    def test_deadline_helper_at_boundary(self):

        self.assertIs(
            deadline_reached(
                REVIEW_DEADLINE,
                REVIEW_DEADLINE,
            ),
            True,
        )

    def test_unknown_deadline_remains_unknown(self):

        self.assertIsNone(
            deadline_reached(
                None,
                NOW,
            )
        )

    def test_review_deadline_not_reached(self):

        decision = self.evaluate()

        self.assertIs(
            decision.review_due,
            False,
        )

    def test_review_deadline_blocks_current_validity(self):

        assessment = replace(
            self.assessment,
            assessed_at=REVIEW_DEADLINE,
        )

        decision = self.evaluate(
            assessment=assessment,
            evaluated_at=REVIEW_DEADLINE,
        )

        self.assertIs(
            decision.review_due,
            True,
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assert_reason(
            decision,
            "REVIEW_DEADLINE_REACHED",
        )

    def test_review_deadline_generates_p1_recommendation(self):

        decision = self.evaluate_without_assessment(
            evaluated_at=REVIEW_DEADLINE,
        )

        recommendation = self.assert_recommendation(
            decision,
            "P1",
            "review_request",
        )

        self.assertEqual(
            recommendation.recommended_metabolic_status,
            "stale",
        )

    def test_earlier_asset_deadline_takes_precedence(self):

        self.asset["review"]["review_due_at"] = (
            NOW.isoformat()
        )

        decision = self.evaluate()

        self.assertIs(
            decision.review_due,
            True,
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

    def test_earlier_certificate_deadline_takes_precedence(self):

        self.certificate["review"]["review_due_at"] = (
            NOW.isoformat()
        )

        decision = self.evaluate()

        self.assertIs(
            decision.review_due,
            True,
        )

        self.assertIsNone(
            decision.current_validity
        )

    def test_expiration_does_not_modify_stored_state(self):

        before = copy.deepcopy(
            self.asset
        )

        self.evaluate_without_assessment(
            evaluated_at=REVIEW_DEADLINE
        )

        self.assertEqual(
            self.asset,
            before,
        )

        self.assertEqual(
            self.asset["metabolic_status"],
            "active",
        )

    def test_expiration_is_not_new_metabolic_enum(self):

        decision = self.evaluate_without_assessment(
            evaluated_at=REVIEW_DEADLINE
        )

        output = decision.to_dict()

        self.assertIs(
            output["review_due"],
            True,
        )

        self.assertNotEqual(
            output["metabolic_status"],
            "expired",
        )


# ============================================================
# 7. No automatic time decay
# ============================================================

class TestNoAutomaticTimeDecay(ValidityTestCase):

    def test_time_does_not_reduce_historical_quality(self):

        later = NOW + timedelta(days=180)

        first = self.evaluate_without_assessment(
            evaluated_at=NOW
        )

        second = self.evaluate_without_assessment(
            evaluated_at=later
        )

        self.assertEqual(
            first.historical_quality,
            second.historical_quality,
        )

        self.assertGreater(
            second.review_age_index,
            first.review_age_index,
        )

    def test_equal_current_conditions_preserve_validity(self):

        first = self.evaluate()

        later = NOW + timedelta(days=180)

        assessment = replace(
            self.assessment,
            assessed_at=later,
        )

        second = self.evaluate(
            assessment=assessment,
            evaluated_at=later,
        )

        self.assertEqual(
            first.current_validity,
            second.current_validity,
        )

    def test_review_expiration_preserves_historical_scores(self):

        decision = self.evaluate_without_assessment(
            evaluated_at=REVIEW_DEADLINE
        )

        self.assertEqual(
            decision.historical_quality,
            Fraction("0.842"),
        )

        self.assertEqual(
            decision.historical_validity,
            Fraction("0.7999"),
        )

        self.assertIsNone(
            decision.current_validity
        )

    def test_no_time_decay_flag(self):

        output = self.evaluate().to_dict()

        self.assertIs(
            output["automatic_time_decay_applied"],
            False,
        )


# ============================================================
# 8. Current assessment identity
# ============================================================

class TestAssessmentIdentity(ValidityTestCase):

    def test_matching_assessment_is_accepted_for_analysis(self):

        decision = self.evaluate()

        self.assertIs(
            decision.assessment_accepted_for_analysis,
            True,
        )

    def test_record_identity_mismatch(self):

        assessment = replace(
            self.assessment,
            record_id=OTHER_RECORD_ID,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIs(
            decision.assessment_accepted_for_analysis,
            False,
        )

        self.assert_reason(
            decision,
            "ASSESSMENT_IDENTITY_MISMATCH",
        )

    def test_content_version_mismatch(self):

        assessment = replace(
            self.assessment,
            asset_version=2,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "ASSESSMENT_IDENTITY_MISMATCH",
        )

    def test_old_state_revision_is_not_current(self):

        assessment = replace(
            self.assessment,
            state_revision=4,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.decision_status,
            "deferred",
        )

        self.assert_reason(
            decision,
            "ASSESSMENT_IDENTITY_MISMATCH",
        )

    def test_context_identity_mismatch(self):

        assessment = replace(
            self.assessment,
            context_id="CTX-OTHER",
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assert_reason(
            decision,
            "ASSESSMENT_IDENTITY_MISMATCH",
        )

    def test_certificate_reference_mismatch(self):

        assessment = replace(
            self.assessment,
            certificate_ref="VGS-OTHER-001",
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assert_reason(
            decision,
            "ASSESSMENT_IDENTITY_MISMATCH",
        )

    def test_assessment_timestamp_mismatch(self):

        assessment = replace(
            self.assessment,
            assessed_at=(
                NOW - timedelta(seconds=1)
            ),
            last_qualified_usage_at=(
                NOW - timedelta(minutes=1)
            ),
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assert_reason(
            decision,
            "ASSESSMENT_TIMESTAMP_MISMATCH",
        )

        self.assertIsNone(
            decision.current_validity
        )

    def test_assessment_basis_mismatch(self):

        assessment = replace(
            self.assessment,
            assessment_basis="empirical",
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assert_reason(
            decision,
            "ASSESSMENT_BASIS_MISMATCH",
        )


# ============================================================
# 9. Asset and certificate identity
# ============================================================

class TestCertificateIdentity(ValidityTestCase):

    def test_certificate_record_mismatch(self):

        self.certificate["record_id"] = (
            OTHER_RECORD_ID
        )

        with self.assertRaises(
            ValidityEvaluationError
        ):

            self.evaluate()

    def test_certificate_version_mismatch(self):

        self.certificate["asset_version"] = 2

        with self.assertRaises(
            ValidityEvaluationError
        ):

            self.evaluate()

    def test_certificate_future_revision(self):

        self.certificate[
            "evaluated_state_revision"
        ] = 6

        with self.assertRaises(
            ValidityEvaluationError
        ):

            self.evaluate()

    def test_certificate_context_mismatch(self):

        self.certificate["context_id"] = (
            "CTX-OTHER"
        )

        with self.assertRaises(
            ValidityEvaluationError
        ):

            self.evaluate()

    def test_certificate_not_yet_issued(self):

        self.certificate["issued_at"] = (
            NOW + timedelta(hours=1)
        ).isoformat()

        with self.assertRaises(
            ValidityEvaluationError
        ):

            self.evaluate()

    def test_future_asset_snapshot_requires_history_replay(self):

        self.asset["updated_at"] = (
            NOW + timedelta(hours=1)
        ).isoformat()

        with self.assertRaises(
            ValidityEvaluationError
        ):

            self.evaluate()

    def test_certificate_policy_mismatch(self):

        self.certificate["policy_id"] = (
            "UNSUPPORTED-POLICY"
        )

        with self.assertRaises(
            ValidityEvaluationError
        ):

            self.evaluate()


# ============================================================
# 10. Current mandatory conditions
# ============================================================

class TestCurrentConditions(ValidityTestCase):

    def test_failed_mandatory_assumptions(self):

        assessment = replace(
            self.assessment,
            mandatory_assumptions="fail",
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "CURRENT_GATE_FAILED",
        )

    def test_unknown_mandatory_assumptions(self):

        assessment = replace(
            self.assessment,
            mandatory_assumptions="unknown",
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "CURRENT_GATE_UNRESOLVED",
        )

    def test_dependency_failure_blocks_current_validity(self):

        assessment = replace(
            self.assessment,
            required_dependencies="fail",
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_recommendation(
            decision,
            "P1",
            "dependency_review",
        )

    def test_unknown_dependency_defers_current_validity(self):

        assessment = replace(
            self.assessment,
            required_dependencies="unknown",
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

    def test_evidence_quality_basis_must_be_current(self):

        assessment = replace(
            self.assessment,
            evidence_sufficiency="unknown",
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "CURRENT_QUALITY_BASIS_UNRESOLVED",
        )

    def test_observation_integrity_must_be_current(self):

        assessment = replace(
            self.assessment,
            observation_integrity="unknown",
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

    def test_certificate_revocation_blocks_current_validity(self):

        assessment = replace(
            self.assessment,
            certificate_current=False,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assert_reason(
            decision,
            "CERTIFICATE_NO_LONGER_CURRENT",
        )

    def test_unknown_certificate_history(self):

        assessment = replace(
            self.assessment,
            certificate_history_resolved=False,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "CERTIFICATE_HISTORY_UNRESOLVED",
        )

    def test_unresolved_policy_blocks_current_quality(self):

        assessment = replace(
            self.assessment,
            current_policy_resolved=False,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "CURRENT_POLICY_UNRESOLVED",
        )

    def test_active_restriction_blocks_current_validity(self):

        assessment = replace(
            self.assessment,
            blocking_restriction=True,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "ACTIVE_RESTRICTION",
        )

    def test_unknown_restriction_does_not_establish_validity(self):

        assessment = replace(
            self.assessment,
            blocking_restriction=None,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "RESTRICTION_STATUS_UNRESOLVED",
        )


# ============================================================
# 11. Context drift
# ============================================================

class TestContextDrift(ValidityTestCase):

    def test_material_context_drift_requires_review(self):

        assessment = replace(
            self.assessment,
            material_context_drift=True,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "MATERIAL_CONTEXT_DRIFT",
        )

        self.assert_recommendation(
            decision,
            "P1",
            "drift_detected",
        )

    def test_unknown_drift_does_not_establish_validity(self):

        assessment = replace(
            self.assessment,
            material_context_drift=None,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "CONTEXT_DRIFT_UNRESOLVED",
        )

    def test_drift_does_not_erase_historical_quality(self):

        assessment = replace(
            self.assessment,
            material_context_drift=True,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.historical_quality,
            Fraction("0.842"),
        )

    def test_reduced_compatibility_requires_p1_review(self):

        assessment = replace(
            self.assessment,
            context_compatibility=Fraction("0.80"),
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.current_validity,
            Fraction("0.6736"),
        )

        self.assertEqual(
            decision.validity_band,
            "review-required",
        )

        self.assert_recommendation(
            decision,
            "P1",
            "review_request",
        )

    def test_low_compatibility_generates_deprecation_assessment(self):

        assessment = replace(
            self.assessment,
            context_compatibility=Fraction("0.65"),
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.current_validity,
            Fraction("0.5473"),
        )

        self.assertEqual(
            decision.validity_band,
            "deprecation-candidate",
        )

        self.assert_recommendation(
            decision,
            "P1",
            "deprecation_assessment",
        )

    def test_low_validity_does_not_automatically_deprecate_asset(self):

        assessment = replace(
            self.assessment,
            context_compatibility=Fraction("0.65"),
        )

        before = copy.deepcopy(
            self.asset
        )

        self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            self.asset,
            before,
        )


# ============================================================
# 12. Inactivity assessment
# ============================================================

class TestInactivity(ValidityTestCase):

    def prepare_long_history(self):

        # Extend the synthetic content history without
        # modifying the current verification timestamps.
        #
        # This allows inactivity and review expiration
        # to be tested independently.

        self.asset["created_at"] = (
            "2020-01-01T00:00:00Z"
        )

        self.asset["finalized_at"] = (
            "2020-01-02T00:00:00Z"
        )

        return replace(
            self.assessment,

            last_qualified_usage_at=add_calendar_years(
                NOW,
                0,
            ).replace(
                year=NOW.year - 3
            ),

            usage_history_complete=True,

            usage_history_refs=(
                USAGE_EVENT_REF,
            ),
        )

    def test_recent_use_is_not_inactive(self):

        decision = self.evaluate()

        self.assertIs(
            decision.inactivity_due,
            False,
        )

    def test_incomplete_usage_history_remains_unknown(self):

        assessment = replace(
            self.assessment,
            usage_history_complete=False,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.inactivity_due
        )

    def test_missing_last_usage_remains_unknown(self):

        assessment = replace(
            self.assessment,
            last_qualified_usage_at=None,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.inactivity_due
        )

    def test_unreferenced_last_usage_is_not_accepted(self):

        assessment = replace(
            self.assessment,
            usage_history_refs=(),
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.inactivity_due
        )

        self.assert_reason(
            decision,
            "USAGE_HISTORY_REFERENCES_MISSING",
        )

    def test_exact_three_year_inactivity_boundary(self):

        assessment = self.prepare_long_history()

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIs(
            decision.inactivity_due,
            True,
        )

        self.assertEqual(
            decision.inactivity_deadline,
            NOW,
        )

    def test_inactivity_before_boundary(self):

        assessment = self.prepare_long_history()

        assessment = replace(
            assessment,
            last_qualified_usage_at=(
                assessment.last_qualified_usage_at
                + timedelta(microseconds=1)
            ),
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIs(
            decision.inactivity_due,
            False,
        )

    def test_inactive_active_asset_generates_dormancy_candidate(self):

        assessment = self.prepare_long_history()

        decision = self.evaluate(
            assessment=assessment
        )

        recommendation = self.assert_recommendation(
            decision,
            "P2",
            "dormancy_assessment",
        )

        self.assertEqual(
            recommendation.recommended_metabolic_status,
            "dormant",
        )

    def test_inactive_dormant_asset_generates_archival_candidate(self):

        assessment = self.prepare_long_history()

        self.asset["metabolic_status"] = "dormant"

        decision = self.evaluate(
            assessment=assessment
        )

        recommendation = self.assert_recommendation(
            decision,
            "P2",
            "archival_assessment",
        )

        self.assertEqual(
            recommendation.recommended_metabolic_status,
            "archived",
        )

    def test_inactivity_does_not_reduce_current_validity(self):

        assessment = self.prepare_long_history()

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.current_validity,
            Fraction("0.7999"),
        )

    def test_inactivity_is_not_semantic_invalidation(self):

        assessment = self.prepare_long_history()

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertFalse(
            decision.protection_required
        )

        operations = {
            item.operation
            for item in decision.recommendations
        }

        self.assertNotIn(
            "invalidation",
            operations,
        )

    def test_archived_asset_does_not_require_repeated_archival(self):

        assessment = self.prepare_long_history()

        self.asset["metabolic_status"] = "archived"

        decision = self.evaluate(
            assessment=assessment
        )

        operations = {
            item.operation
            for item in decision.recommendations
        }

        self.assertNotIn(
            "archival_assessment",
            operations,
        )

    def test_usage_timestamp_before_asset_creation(self):

        assessment = replace(
            self.assessment,
            last_qualified_usage_at=datetime(
                2000, 1, 1,
                tzinfo=UTC,
            ),
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.inactivity_due
        )

        self.assert_reason(
            decision,
            "USAGE_TIMESTAMP_BEFORE_CREATION",
        )


# ============================================================
# 13. Critical protection
# ============================================================

class TestCriticalProtection(ValidityTestCase):

    def test_critical_falsification_overrides_high_validity(self):

        assessment = replace(
            self.assessment,
            critical_falsification=True,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assertIs(
            decision.protection_required,
            True,
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_recommendation(
            decision,
            "P0",
            "protective_hold_assessment",
        )

    def test_material_critical_suspicion_requires_protection(self):

        assessment = replace(
            self.assessment,
            material_critical_suspicion=True,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIs(
            decision.protection_required,
            True,
        )

        self.assert_recommendation(
            decision,
            "P0",
            "protective_hold_assessment",
        )

    def test_unknown_criticality_defers_current_validity(self):

        assessment = replace(
            self.assessment,
            critical_falsification=None,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assert_reason(
            decision,
            "CURRENT_CRITICALITY_UNRESOLVED",
        )

    def test_unknown_critical_suspicion_defers_validity(self):

        assessment = replace(
            self.assessment,
            material_critical_suspicion=None,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertIsNone(
            decision.current_validity
        )

    def test_component_critical_scope_is_preserved(self):

        assessment = replace(
            self.assessment,
            critical_falsification=True,

            critical_scope={
                "scope_type": "component",
                "context_id": CONTEXT_ID,
                "component_refs": [4],
                "description":
                    "Synthetic component-specific finding.",
            },
        )

        decision = self.evaluate(
            assessment=assessment
        )

        recommendation = self.assert_recommendation(
            decision,
            "P0",
            "protective_hold_assessment",
        )

        self.assertEqual(
            recommendation.protection_scope[
                "scope_type"
            ],
            "component",
        )

        self.assertEqual(
            recommendation.protection_scope[
                "component_refs"
            ],
            [4],
        )

    def test_unresolved_critical_scope_is_conservative(self):

        assessment = replace(
            self.assessment,
            critical_falsification=True,
            critical_scope=None,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        recommendation = self.assert_recommendation(
            decision,
            "P0",
            "protective_hold_assessment",
        )

        self.assertEqual(
            recommendation.protection_scope[
                "scope_type"
            ],
            "unresolved",
        )

    def test_historical_critical_finding_is_not_erased(self):

        self.certificate["hard_gates"][
            "critical_falsification"
        ] = True

        self.certificate["decision"].update({
            "verification_result": "fail",
            "status": "rejected",
            "authorized_reuse_mode": "none",
        })

        decision = self.evaluate()

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assertTrue(
            decision.protection_required
        )

    def test_protection_is_recommendation_not_applied_action(self):

        assessment = replace(
            self.assessment,
            critical_falsification=True,
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assert_no_authorization(
            decision
        )

    def test_critical_finding_does_not_delete_content(self):

        assessment = replace(
            self.assessment,
            critical_falsification=True,
        )

        before = copy.deepcopy(
            self.asset
        )

        self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            self.asset,
            before,
        )


# ============================================================
# 14. Protection scope validation
# ============================================================

class TestProtectionScope(unittest.TestCase):

    def test_asset_wide_scope(self):

        result = resolve_protection_scope({
            "scope_type": "asset-wide",
            "context_id": None,
            "component_refs": [],
        })

        self.assertEqual(
            result["scope_type"],
            "asset-wide",
        )

    def test_context_scope(self):

        result = resolve_protection_scope({
            "scope_type": "context",
            "context_id": CONTEXT_ID,
            "component_refs": [],
        })

        self.assertEqual(
            result["scope_type"],
            "context",
        )

    def test_component_scope_is_sorted(self):

        result = resolve_protection_scope({
            "scope_type": "component",
            "context_id": CONTEXT_ID,
            "component_refs": [4, 1, 3],
        })

        self.assertEqual(
            result["component_refs"],
            [1, 3, 4],
        )

    def test_duplicate_components_are_unresolved(self):

        result = resolve_protection_scope({
            "scope_type": "component",
            "context_id": CONTEXT_ID,
            "component_refs": [4, 4],
        })

        self.assertEqual(
            result["scope_type"],
            "unresolved",
        )

    def test_boolean_component_is_unresolved(self):

        result = resolve_protection_scope({
            "scope_type": "component",
            "context_id": CONTEXT_ID,
            "component_refs": [True],
        })

        self.assertEqual(
            result["scope_type"],
            "unresolved",
        )

    def test_context_scope_without_context_is_unresolved(self):

        result = resolve_protection_scope({
            "scope_type": "context",
            "context_id": None,
            "component_refs": [],
        })

        self.assertEqual(
            result["scope_type"],
            "unresolved",
        )

    def test_unknown_scope_is_not_assumed_safe(self):

        result = resolve_protection_scope(None)

        self.assertEqual(
            result["scope_type"],
            "unresolved",
        )


# ============================================================
# 15. Bootstrap validity
# ============================================================

class TestBootstrapValidity(ValidityTestCase):

    def setUp(self):

        super().setUp()

        self.certificate = (
            build_bootstrap_certificate()
        )

        self.asset["metabolic_status"] = (
            "dormant"
        )

        self.asset["permissions"][
            "normal_reuse"
        ] = False

        self.asset["permissions"][
            "evaluation_reuse"
        ] = True

        self.assessment = build_current_assessment(
            self.asset,
            self.certificate,
        )

        self.assertFalse(
            validate_certificate(
                self.certificate
            )
        )

    def test_bootstrap_scores_are_separate(self):

        decision = self.evaluate()

        scores = decision.to_dict()["scores"]

        self.assertEqual(
            scores["historical_bvqs"],
            0.8325,
        )

        self.assertEqual(
            scores["historical_bcvs"],
            0.790875,
        )

        self.assertEqual(
            scores["current_bcvs"],
            0.790875,
        )

        self.assertIsNone(
            scores["historical_vqs"]
        )

        self.assertIsNone(
            scores["historical_cvs"]
        )

        self.assertIsNone(
            scores["current_cvs"]
        )

    def test_bootstrap_validity_is_not_normal_eligibility(self):

        decision = self.evaluate()

        self.assertEqual(
            decision.validity_band,
            "bootstrap-numeric-candidate",
        )

        self.assertEqual(
            decision.decision_status,
            "deferred",
        )

        self.assert_reason(
            decision,
            "BOOTSTRAP_NOT_STANDARD_VALIDITY",
        )

        self.assert_no_authorization(
            decision
        )

    def test_low_bootstrap_validity_is_not_standard_deprecation(self):

        assessment = replace(
            self.assessment,
            context_compatibility=Fraction("0.65"),
        )

        decision = self.evaluate(
            assessment=assessment
        )

        self.assertEqual(
            decision.validity_band,
            "bootstrap-review-required",
        )

        self.assertNotEqual(
            decision.validity_band,
            "deprecation-candidate",
        )

    def test_bootstrap_does_not_modify_permissions(self):

        original = copy.deepcopy(
            self.asset["permissions"]
        )

        self.evaluate()

        self.assertEqual(
            self.asset["permissions"],
            original,
        )

        self.assertIs(
            self.asset["permissions"]["normal_reuse"],
            False,
        )


# ============================================================
# 16. Metabolism recommendation priorities
# ============================================================

class TestRecommendationPriority(ValidityTestCase):

    def make_recommendation(
        self,
        priority: str,
        operation: str,
    ) -> MetabolismRecommendation:

        return MetabolismRecommendation(
            priority_class=priority,
            operation=operation,
            reason_code="SYNTHETIC_PRIORITY_TEST",
            reason="Synthetic priority assessment.",
        )

    def test_p0_precedes_p1_and_p2(self):

        decision = ValidityDecision(
            asset=self.asset,
            certificate=self.certificate,
            context_id=CONTEXT_ID,
            evaluated_at=NOW,
            environment="simulation",
        )

        decision.recommendations = [
            self.make_recommendation(
                "P2",
                "archival_assessment",
            ),
            self.make_recommendation(
                "P1",
                "review_request",
            ),
            self.make_recommendation(
                "P0",
                "protective_hold_assessment",
            ),
        ]

        prioritize_recommendations(
            decision
        )

        self.assertEqual(
            len(decision.recommendations),
            1,
        )

        self.assertEqual(
            decision.recommendations[0].priority_class,
            "P0",
        )

    def test_p1_precedes_p2(self):

        decision = ValidityDecision(
            asset=self.asset,
            certificate=self.certificate,
            context_id=CONTEXT_ID,
            evaluated_at=NOW,
            environment="simulation",
        )

        decision.recommendations = [
            self.make_recommendation(
                "P2",
                "dormancy_assessment",
            ),
            self.make_recommendation(
                "P1",
                "review_request",
            ),
        ]

        prioritize_recommendations(
            decision
        )

        self.assertEqual(
            decision.recommendations[0].priority_class,
            "P1",
        )

        self.assertEqual(
            len(decision.recommendations),
            1,
        )

    def test_equal_priority_recommendations_are_retained(self):

        decision = ValidityDecision(
            asset=self.asset,
            certificate=self.certificate,
            context_id=CONTEXT_ID,
            evaluated_at=NOW,
            environment="simulation",
        )

        decision.recommendations = [
            self.make_recommendation(
                "P1",
                "review_request",
            ),
            self.make_recommendation(
                "P1",
                "dependency_review",
            ),
        ]

        prioritize_recommendations(
            decision
        )

        self.assertEqual(
            len(decision.recommendations),
            2,
        )

    def test_identical_recommendation_is_deduplicated(self):

        decision = ValidityDecision(
            asset=self.asset,
            certificate=self.certificate,
            context_id=CONTEXT_ID,
            evaluated_at=NOW,
            environment="simulation",
        )

        recommendation = self.make_recommendation(
            "P1",
            "review_request",
        )

        decision.recommend(recommendation)
        decision.recommend(recommendation)

        self.assertEqual(
            len(decision.recommendations),
            1,
        )

    def test_recommendation_is_not_executable_event(self):

        recommendation = self.make_recommendation(
            "P0",
            "protective_hold_assessment",
        )

        output = recommendation.to_dict()

        self.assertIs(
            output["authorization_required"],
            True,
        )

        self.assertIs(
            output["metabolism_event_required"],
            True,
        )

        self.assertIs(
            output["executable_event"],
            False,
        )

        self.assertIs(
            output["automatically_applied"],
            False,
        )

    def test_criticality_precedes_review_expiration(self):

        assessment = replace(
            self.assessment,
            assessed_at=REVIEW_DEADLINE,
            critical_falsification=True,
        )

        decision = self.evaluate(
            assessment=assessment,
            evaluated_at=REVIEW_DEADLINE,
        )

        self.assert_recommendation(
            decision,
            "P0",
            "protective_hold_assessment",
        )

        self.assertTrue(
            all(
                item.priority_class == "P0"
                for item in decision.recommendations
            )
        )


# ============================================================
# 17. Current assessment input validation
# ============================================================

class TestAssessmentValidation(ValidityTestCase):

    def test_valid_assessment(self):

        self.assessment.validate()

    def test_negative_revision_rejected(self):

        assessment = replace(
            self.assessment,
            state_revision=-1,
        )

        with self.assertRaises(
            ValidityEvaluationError
        ):

            assessment.validate()

    def test_boolean_revision_rejected(self):

        assessment = replace(
            self.assessment,
            state_revision=True,
        )

        with self.assertRaises(
            ValidityEvaluationError
        ):

            assessment.validate()

    def test_invalid_assessment_basis(self):

        assessment = replace(
            self.assessment,
            assessment_basis="verified-by-ai",
        )

        with self.assertRaises(
            ValidityEvaluationError
        ):

            assessment.validate()

    def test_invalid_gate_status(self):

        assessment = replace(
            self.assessment,
            structural_integrity="approved",
        )

        with self.assertRaises(
            ValidityEvaluationError
        ):

            assessment.validate()

    def test_invalid_context_score(self):

        assessment = replace(
            self.assessment,
            context_compatibility=Fraction("1.01"),
        )

        with self.assertRaises(
            ValidityEvaluationError
        ):

            assessment.validate()

    def test_naive_assessment_timestamp_rejected(self):

        assessment = replace(
            self.assessment,
            assessed_at=NOW.replace(
                tzinfo=None
            ),
        )

        with self.assertRaises(
            ValidityEvaluationError
        ):

            assessment.validate()

    def test_future_usage_timestamp_rejected(self):

        assessment = replace(
            self.assessment,
            last_qualified_usage_at=(
                NOW + timedelta(seconds=1)
            ),
        )

        with self.assertRaises(
            ValidityEvaluationError
        ):

            assessment.validate()

    def test_duplicate_usage_references_rejected(self):

        assessment = replace(
            self.assessment,
            usage_history_refs=(
                USAGE_EVENT_REF,
                USAGE_EVENT_REF,
            ),
        )

        with self.assertRaises(
            ValidityEvaluationError
        ):

            assessment.validate()

    def test_duplicate_assessment_references_rejected(self):

        assessment = replace(
            self.assessment,
            assessment_event_refs=(
                ASSESSMENT_EVENT_REF,
                ASSESSMENT_EVENT_REF,
            ),
        )

        with self.assertRaises(
            ValidityEvaluationError
        ):

            assessment.validate()

    def test_assessment_json_conversion(self):

        data = {
            "record_id": RECORD_ID,
            "asset_version": 1,
            "state_revision": 5,
            "context_id": CONTEXT_ID,
            "certificate_ref": CERTIFICATE_ID,

            "assessed_at": NOW.isoformat(),

            "assessment_basis": "simulation",

            "context_compatibility": 0.95,

            "last_qualified_usage_at": (
                NOW - timedelta(minutes=1)
            ).isoformat(),

            "usage_history_refs": [
                USAGE_EVENT_REF,
            ],

            "assessment_event_refs": [
                ASSESSMENT_EVENT_REF,
            ],
        }

        assessment = CurrentAssessment.from_dict(
            data
        )

        self.assertEqual(
            assessment.context_compatibility,
            Fraction("0.95"),
        )

        self.assertEqual(
            assessment.assessed_at,
            NOW,
        )

        self.assertEqual(
            assessment.usage_history_refs,
            (USAGE_EVENT_REF,),
        )


# ============================================================
# 18. Operational authorization and immutability
# ============================================================

class TestOperationalBoundary(ValidityTestCase):

    def test_synthetic_asset_cannot_authorize_operations(self):

        decision = self.evaluate(
            environment="operational"
        )

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assert_reason(
            decision,
            "SYNTHETIC_ASSET",
        )

        self.assert_no_authorization(
            decision
        )

    def test_declared_current_score_is_not_authenticated(self):

        decision = self.evaluate()

        self.assertEqual(
            decision.current_validity,
            Fraction("0.7999"),
        )

        self.assertEqual(
            decision.decision_status,
            "deferred",
        )

        self.assert_no_authorization(
            decision
        )

    def test_empirical_label_does_not_establish_authority(self):

        self.asset["metadata"][
            "synthetic"
        ] = False

        self.certificate[
            "evaluation_basis"
        ] = "empirical"

        assessment = replace(
            self.assessment,
            assessment_basis="empirical",
        )

        decision = self.evaluate(
            assessment=assessment,
            environment="operational",
        )

        self.assertEqual(
            decision.decision_status,
            "deferred",
        )

        self.assert_no_authorization(
            decision
        )

    def test_asset_remains_immutable_after_evaluation(self):

        before = copy.deepcopy(
            self.asset
        )

        self.evaluate()

        self.assertEqual(
            self.asset,
            before,
        )

    def test_certificate_remains_immutable_after_evaluation(self):

        before = copy.deepcopy(
            self.certificate
        )

        self.evaluate()

        self.assertEqual(
            self.certificate,
            before,
        )

    def test_assessment_remains_immutable(self):

        before = copy.deepcopy(
            self.assessment
        )

        self.evaluate()

        self.assertEqual(
            self.assessment,
            before,
        )

    def test_state_revision_does_not_increment(self):

        output = self.evaluate().to_dict()

        self.assertEqual(
            output["state_revision"],
            self.asset["state_revision"],
        )

        self.assertEqual(
            output["state_revision_increment"],
            0,
        )

    def test_output_is_json_serializable(self):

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
# 19. Existing repository regression tests
# ============================================================

class TestRepositoryValidity(unittest.TestCase):

    def test_existing_deferred_certificate_has_no_current_cvs(self):

        asset = load_json(
            EXAMPLE_DIR / "active-asset.json"
        )

        certificate = load_json(
            EXAMPLE_DIR
            / "verification-certificate.json"
        )

        decision = evaluate_validity(
            asset=asset,
            certificate=certificate,
            context_id=CONTEXT_ID,
            assessment=None,
            evaluated_at=NOW,
            environment="simulation",
        )

        self.assertEqual(
            decision.decision_status,
            "deferred",
        )

        self.assertIsNone(
            decision.current_validity
        )

        self.assertFalse(
            decision.to_dict()[
                "operational_reuse_authorized"
            ]
        )

    def test_existing_expired_asset_retains_active_snapshot(self):

        asset = load_json(
            EXAMPLE_DIR / "expired-asset.json"
        )

        deadline = parse_datetime(
            asset["review"]["review_due_at"]
        )

        self.assertTrue(
            deadline_reached(
                deadline,
                deadline,
            )
        )

        self.assertEqual(
            asset["metabolic_status"],
            "active",
        )

        # Expiration is derived.
        # The persisted state changes only through an
        # authorized metabolism event.

    def test_existing_stale_asset_remains_review_required(self):

        asset = load_json(
            EXAMPLE_DIR / "stale-asset.json"
        )

        self.assertEqual(
            asset["metabolic_status"],
            "stale",
        )

        self.assertIs(
            asset["review"]["review_required"],
            True,
        )

    def test_existing_reactivated_asset_requires_current_certificate(self):

        asset = load_json(
            EXAMPLE_DIR / "reactivated-asset.json"
        )

        self.assertEqual(
            asset["validation_status"],
            "verified",
        )

        self.assertEqual(
            asset["metabolic_status"],
            "active",
        )

        self.assertTrue(
            asset["verification_certificate_refs"]
        )

        # This assertion verifies the fixture structure.
        # It does not resolve or authenticate the referenced
        # certificate or authorize reuse.


# ============================================================
# Test entry point
# ============================================================

if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )
