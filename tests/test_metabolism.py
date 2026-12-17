#!/usr/bin/env python3

"""
Reasoning Asset Store (RAS)
Reasoning Metabolism Tests

Version: 0.1.0
Organization: Kazene Research Institute

Coverage:
    - Maintenance budget validation
    - Protective processing precedence
    - Corrective processing precedence
    - Ordinary resource allocation
    - Lifecycle transition compatibility
    - Transition candidate construction
    - Dormancy and archival assessments
    - Activation and reactivation boundaries
    - Processing limits
    - Assessment identity and freshness
    - Population coverage indicators
    - Maintenance resource accounting
    - Validity-to-metabolism integration
    - Metabolism event assessment
    - State and content immutability

Principles:
    - Protection precedes optimization.
    - Budget exhaustion cannot cancel protection.
    - Unknown resource costs are not zero.
    - Inactivity is not semantic invalidity.
    - Planning does not authorize execution.
    - State changes require atomic authorized events.
    - Finalized content and historical records are preserved.

All resource allocations and positive lifecycle scenarios
are synthetic or hypothetical.

These tests do not modify repository files, commit
database transactions, or authorize operational execution.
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
from uuid import UUID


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
    validate_reasoning_object,
)

from scripts.evaluate_validity import (
    evaluate_validity,
)

from scripts.evaluate_metabolism import (
    DEFAULT_LIMITS,
    MaintenanceLimits,
    MaintenanceBudget,
    BudgetLedger,
    MaintenanceTask,
    MaintenancePlan,
    MetabolismEvaluationError,
    nonnegative_cost,
    valid_count,
    calculate_coverage,
    calculate_maintenance_cost_ratio,
    transition_pair_allowed,
    build_transition_candidate,
    validate_assessment_identity,
    build_maintenance_tasks,
    schedule_maintenance,
    evaluate_metabolism,
    assess_metabolism_event,
)

from test_reuse import (
    build_test_asset,
    build_test_certificate,
    NOW,
    CONTEXT_ID,
)

from test_validity import (
    build_current_assessment,
    REVIEW_DEADLINE,
)


# ============================================================
# Synthetic resource configuration
# ============================================================

DEFAULT_COSTS = {
    "protective_hold_assessment": 80,
    "critical_invalidation_assessment": 120,
    "review_request": 150,
    "drift_detected": 100,
    "dependency_review": 60,
    "deprecation_assessment": 100,
    "dormancy_assessment": 20,
    "archival_assessment": 30,
    "activation_assessment": 80,
    "reactivation_assessment": 120,
}


DEFAULT_BUDGET = MaintenanceBudget(
    ordinary_budget=Decimal("1000"),
    protective_budget=Decimal("200"),
    resource_unit="virtual-rp",
    measurement_type="simulation",
    budget_approved=True,
)


OPERATION_PRIORITIES = {
    "protective_hold_assessment": "P0",
    "critical_invalidation_assessment": "P0",
    "review_request": "P1",
    "drift_detected": "P1",
    "dependency_review": "P1",
    "deprecation_assessment": "P1",
    "dormancy_assessment": "P2",
    "archival_assessment": "P2",
    "activation_assessment": "P2",
    "reactivation_assessment": "P2",
}


# ============================================================
# Synthetic fixture utilities
# ============================================================

def build_asset(index: int = 1) -> dict:

    asset = build_test_asset()

    # Deterministic test-only UUIDs.
    # They must not be imported into operational storage.

    asset["record_id"] = str(
        UUID(int=100000 + index)
    )

    asset["asset_id"] = str(
        UUID(int=200000 + index)
    )

    asset["metadata"] = {
        "synthetic": True,
        "fixture_type": "metabolism-unit-test",
        "operational_admission_allowed": False,
    }

    return asset


def build_recommendation(
    operation: str,
    reason_code: str | None = None,
    protection_scope: dict | None = None,
) -> dict:

    return {
        "priority_class":
            OPERATION_PRIORITIES[operation],

        "operation":
            operation,

        "reason_code":
            reason_code or operation.upper(),

        "reason":
            f"Synthetic assessment of {operation}.",

        "protection_scope":
            protection_scope,

        "authorization_required":
            True,

        "metabolism_event_required":
            True,

        "executable_event":
            False,

        "automatically_applied":
            False,
    }


def build_validity_report(
    asset: dict,
    recommendations: list[dict],
    evaluated_at=NOW,
    environment: str = "simulation",
    protection_required: bool = False,
) -> dict:

    return {
        "protocol": "RAS",
        "evaluator_version": "0.1.0",

        "record_id":
            asset["record_id"],

        "asset_id":
            asset["asset_id"],

        "asset_version":
            asset["version"],

        "state_revision":
            asset["state_revision"],

        "validation_status":
            asset["validation_status"],

        "metabolic_status":
            asset["metabolic_status"],

        "context_id":
            CONTEXT_ID,

        "evaluated_at":
            evaluated_at.isoformat(),

        "environment":
            environment,

        "decision_status":
            "deferred",

        "recommendations":
            copy.deepcopy(recommendations),

        "protection_required_if_verified":
            protection_required,

        "current_assessment_authenticated":
            False,

        "operational_reuse_authorized":
            False,

        "state_mutation_performed":
            False,
    }


def asset_wide_scope() -> dict:

    return {
        "scope_type": "asset-wide",
        "context_id": None,
        "component_refs": [],
        "description": "Synthetic global protection.",
    }


def context_scope() -> dict:

    return {
        "scope_type": "context",
        "context_id": CONTEXT_ID,
        "component_refs": [],
        "description": "Synthetic context protection.",
    }


def component_scope(
    components: list[int],
) -> dict:

    return {
        "scope_type": "component",
        "context_id": CONTEXT_ID,
        "component_refs": components,
        "description": "Synthetic component protection.",
    }


# ============================================================
# Shared metabolism test case
# ============================================================

class MetabolismTestCase(unittest.TestCase):

    def setUp(self):

        self.asset = build_asset()

        self.budget = DEFAULT_BUDGET

        self.costs = dict(DEFAULT_COSTS)

        self.assertFalse(
            validate_reasoning_object(self.asset),
            "Synthetic asset baseline is invalid.",
        )

    def report(
        self,
        operations: list[str],
        asset=None,
        protection_required=False,
    ) -> dict:

        asset = (
            self.asset
            if asset is None
            else asset
        )

        return build_validity_report(
            asset=asset,

            recommendations=[
                build_recommendation(operation)
                for operation in operations
            ],

            protection_required=protection_required,
        )

    def plan(
        self,
        operations=None,
        assessments=None,
        budget=None,
        costs=None,
        limits=DEFAULT_LIMITS,
    ) -> MaintenancePlan:

        if assessments is None:

            assessments = [
                (
                    self.asset,
                    self.report(operations or []),
                )
            ]

        return evaluate_metabolism(
            assessments=assessments,

            budget=(
                self.budget
                if budget is None
                else budget
            ),

            operation_costs=(
                self.costs
                if costs is None
                else costs
            ),

            evaluated_at=NOW,

            limits=limits,
        )

    def find_task(
        self,
        plan: MaintenancePlan,
        operation: str,
    ) -> MaintenanceTask:

        tasks = [
            task
            for task in plan.tasks
            if task.operation == operation
        ]

        self.assertEqual(
            len(tasks),
            1,
            plan.to_dict(),
        )

        return tasks[0]

    def assert_finding(
        self,
        plan: MaintenancePlan,
        expected: str,
    ):

        codes = {
            finding["code"]
            for finding in plan.findings
        }

        self.assertIn(
            expected,
            codes,
            f"Detected findings: {sorted(codes)}",
        )

    def assert_no_execution(
        self,
        plan: MaintenancePlan,
    ):

        output = plan.to_dict()

        for key in (
            "automatic_activation_allowed",
            "automatic_restriction_release_allowed",
            "automatic_content_deletion_allowed",
            "actual_resource_reservation_performed",
            "operational_execution_authorized",
            "state_mutation_performed",
            "transaction_committed",
        ):

            with self.subTest(field=key):

                self.assertIs(
                    output[key],
                    False,
                )

        for key in (
            "executed_task_count",
            "committed_metabolism_event_count",
            "completed_evaluation_count",
        ):

            self.assertEqual(
                output[key],
                0,
            )

        for task in output["tasks"]:

            self.assertIs(
                task["execution_authorized"],
                False,
            )


# ============================================================
# 1. Resource input validation
# ============================================================

class TestResourceValidation(unittest.TestCase):

    def test_zero_cost_is_valid(self):

        self.assertEqual(
            nonnegative_cost(0),
            Decimal("0"),
        )

    def test_unknown_cost_is_not_zero(self):

        self.assertIsNone(
            nonnegative_cost(None)
        )

    def test_fractional_cost_preserved(self):

        self.assertEqual(
            nonnegative_cost(
                Decimal("0.125")
            ),
            Decimal("0.125"),
        )

    def test_negative_cost_rejected(self):

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            nonnegative_cost(-1)

    def test_nonfinite_cost_rejected(self):

        for value in (
            Decimal("NaN"),
            Decimal("Infinity"),
            Decimal("-Infinity"),
        ):

            with self.subTest(value=value):

                with self.assertRaises(
                    (
                        ValueError,
                        ArithmeticError,
                        MetabolismEvaluationError,
                    )
                ):

                    nonnegative_cost(value)

    def test_valid_counts(self):

        for value in (0, 1, 100):

            with self.subTest(value=value):

                self.assertTrue(
                    valid_count(value)
                )

    def test_invalid_counts(self):

        for value in (
            -1,
            True,
            False,
            1.5,
            None,
            "10",
        ):

            with self.subTest(value=value):

                self.assertFalse(
                    valid_count(value)
                )


# ============================================================
# 2. Budget validation
# ============================================================

class TestMaintenanceBudget(unittest.TestCase):

    def test_default_budget_is_valid(self):

        DEFAULT_BUDGET.validate()

    def test_negative_ordinary_budget_rejected(self):

        budget = replace(
            DEFAULT_BUDGET,
            ordinary_budget=Decimal("-1"),
        )

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            budget.validate()

    def test_negative_protective_budget_rejected(self):

        budget = replace(
            DEFAULT_BUDGET,
            protective_budget=Decimal("-1"),
        )

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            budget.validate()

    def test_unknown_budget_is_preserved(self):

        budget = replace(
            DEFAULT_BUDGET,
            ordinary_budget=None,
            protective_budget=None,
        )

        budget.validate()

        ledger = BudgetLedger(budget)

        self.assertIsNone(
            ledger.ordinary_remaining
        )

        self.assertIsNone(
            ledger.protective_remaining
        )

    def test_empty_resource_unit_rejected(self):

        budget = replace(
            DEFAULT_BUDGET,
            resource_unit="",
        )

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            budget.validate()

    def test_invalid_measurement_type_rejected(self):

        budget = replace(
            DEFAULT_BUDGET,
            measurement_type="unregistered",
        )

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            budget.validate()


# ============================================================
# 3. Budget ledger
# ============================================================

class TestBudgetLedger(unittest.TestCase):

    def test_ordinary_reservation(self):

        ledger = BudgetLedger(
            DEFAULT_BUDGET
        )

        result = ledger.reserve(
            "P1",
            Decimal("150"),
        )

        self.assertEqual(
            result,
            "planned",
        )

        self.assertEqual(
            ledger.ordinary_reserved,
            Decimal("150"),
        )

        self.assertEqual(
            ledger.ordinary_remaining,
            Decimal("850"),
        )

    def test_protective_reservation_is_independent(self):

        ledger = BudgetLedger(
            DEFAULT_BUDGET
        )

        ledger.reserve(
            "P0",
            Decimal("80"),
        )

        self.assertEqual(
            ledger.protective_reserved,
            Decimal("80"),
        )

        self.assertEqual(
            ledger.protective_remaining,
            Decimal("120"),
        )

        self.assertEqual(
            ledger.ordinary_reserved,
            Decimal("0"),
        )

    def test_exact_budget_boundary(self):

        ledger = BudgetLedger(
            DEFAULT_BUDGET
        )

        result = ledger.reserve(
            "P1",
            Decimal("1000"),
        )

        self.assertEqual(
            result,
            "planned",
        )

        self.assertEqual(
            ledger.ordinary_remaining,
            Decimal("0"),
        )

    def test_ordinary_budget_overrun_is_rejected(self):

        ledger = BudgetLedger(
            DEFAULT_BUDGET
        )

        result = ledger.reserve(
            "P1",
            Decimal("1001"),
        )

        self.assertEqual(
            result,
            "ordinary-budget-insufficient",
        )

        self.assertEqual(
            ledger.ordinary_reserved,
            Decimal("0"),
        )

    def test_unknown_cost_is_not_reserved(self):

        ledger = BudgetLedger(
            DEFAULT_BUDGET
        )

        self.assertEqual(
            ledger.reserve("P1", None),
            "cost-unresolved",
        )

        self.assertEqual(
            ledger.ordinary_reserved,
            Decimal("0"),
        )

    def test_unapproved_budget_cannot_be_reserved(self):

        budget = replace(
            DEFAULT_BUDGET,
            budget_approved=False,
        )

        ledger = BudgetLedger(budget)

        self.assertEqual(
            ledger.reserve(
                "P1",
                Decimal("100"),
            ),
            "budget-approval-unresolved",
        )

    def test_unknown_ordinary_budget_defers_reservation(self):

        budget = replace(
            DEFAULT_BUDGET,
            ordinary_budget=None,
        )

        ledger = BudgetLedger(budget)

        self.assertEqual(
            ledger.reserve(
                "P1",
                Decimal("100"),
            ),
            "ordinary-budget-unresolved",
        )

    def test_unknown_protective_budget_defers_reservation(self):

        budget = replace(
            DEFAULT_BUDGET,
            protective_budget=None,
        )

        ledger = BudgetLedger(budget)

        self.assertEqual(
            ledger.reserve(
                "P0",
                Decimal("80"),
            ),
            "protective-budget-unresolved",
        )

    def test_planning_reservation_is_not_actual_consumption(self):

        ledger = BudgetLedger(
            DEFAULT_BUDGET
        )

        ledger.reserve(
            "P1",
            Decimal("150"),
        )

        output = ledger.to_dict()

        self.assertIsNone(
            output["actual_resource_consumed"]
        )

        self.assertIs(
            output["actual_resources_reserved"],
            False,
        )

    def test_direct_negative_reservation_cannot_increase_budget(self):

        ledger = BudgetLedger(
            DEFAULT_BUDGET
        )

        try:

            result = ledger.reserve(
                "P1",
                Decimal("-10"),
            )

        except (
            ValueError,
            ArithmeticError,
            MetabolismEvaluationError,
        ):

            result = "rejected"

        self.assertNotEqual(
            result,
            "planned",
        )

        self.assertEqual(
            ledger.ordinary_reserved,
            Decimal("0"),
        )

        self.assertEqual(
            ledger.ordinary_remaining,
            Decimal("1000"),
        )


# ============================================================
# 4. P0 protective processing
# ============================================================

class TestProtectiveProcessing(MetabolismTestCase):

    def test_p0_protection_is_preserved(self):

        plan = self.plan([
            "protective_hold_assessment",
        ])

        task = self.find_task(
            plan,
            "protective_hold_assessment",
        )

        self.assertEqual(
            task.priority_class,
            "P0",
        )

        self.assertTrue(
            task.protective_hold_required
        )

        self.assertTrue(
            plan.protective_processing_incomplete
        )

        self.assert_finding(
            plan,
            "FAIL_CLOSED_REQUIRED",
        )

    def test_zero_ordinary_budget_does_not_cancel_protection(self):

        budget = replace(
            DEFAULT_BUDGET,
            ordinary_budget=Decimal("0"),
        )

        plan = self.plan(
            operations=[
                "protective_hold_assessment",
            ],
            budget=budget,
        )

        task = self.find_task(
            plan,
            "protective_hold_assessment",
        )

        self.assertEqual(
            task.planning_status,
            "planned",
        )

        self.assertTrue(
            task.protective_hold_required
        )

    def test_zero_protective_budget_preserves_requirement(self):

        budget = replace(
            DEFAULT_BUDGET,
            protective_budget=Decimal("0"),
        )

        plan = self.plan(
            operations=[
                "protective_hold_assessment",
            ],
            budget=budget,
        )

        task = self.find_task(
            plan,
            "protective_hold_assessment",
        )

        self.assertEqual(
            task.planning_status,
            "protective-budget-insufficient",
        )

        self.assertTrue(
            task.protective_hold_required
        )

        self.assert_finding(
            plan,
            "PROTECTION_RESOURCE_ESCALATION",
        )

        self.assert_finding(
            plan,
            "FAIL_CLOSED_REQUIRED",
        )

    def test_unknown_protective_cost_preserves_requirement(self):

        plan = self.plan(
            operations=[
                "protective_hold_assessment",
            ],
            costs={},
        )

        task = self.find_task(
            plan,
            "protective_hold_assessment",
        )

        self.assertEqual(
            task.planning_status,
            "cost-unresolved",
        )

        self.assertTrue(
            task.protective_hold_required
        )

    def test_missing_recommendation_does_not_erase_p0(self):

        report = build_validity_report(
            asset=self.asset,
            recommendations=[],
            protection_required=True,
        )

        plan = self.plan(
            assessments=[
                (self.asset, report),
            ]
        )

        task = self.find_task(
            plan,
            "protective_hold_assessment",
        )

        self.assertEqual(
            task.priority_class,
            "P0",
        )

        self.assertTrue(
            task.protective_hold_required
        )

        self.assertEqual(
            task.protection_scope["scope_type"],
            "unresolved",
        )

    def test_p0_is_not_considered_completed_by_reservation(self):

        plan = self.plan([
            "protective_hold_assessment",
        ])

        self.assertTrue(
            plan.protective_processing_incomplete
        )

        self.assertEqual(
            plan.to_dict()["executed_task_count"],
            0,
        )

        self.assert_no_execution(plan)


# ============================================================
# 5. Priority scheduling
# ============================================================

class TestPriorityScheduling(MetabolismTestCase):

    def test_p0_precedes_p1_and_p2(self):

        plan = self.plan([
            "dormancy_assessment",
            "review_request",
            "protective_hold_assessment",
        ])

        self.assertEqual(
            [
                task.priority_class
                for task in plan.tasks
            ],
            ["P0", "P1", "P2"],
        )

        self.assertTrue(
            plan.ordinary_processing_suspended
        )

        for task in plan.tasks:

            if task.priority_class != "P0":

                self.assertEqual(
                    task.planning_status,
                    "deferred-by-protection",
                )

    def test_p1_precedes_p2_for_same_asset(self):

        plan = self.plan([
            "dormancy_assessment",
            "review_request",
        ])

        review = self.find_task(
            plan,
            "review_request",
        )

        dormancy = self.find_task(
            plan,
            "dormancy_assessment",
        )

        self.assertEqual(
            review.planning_status,
            "planned",
        )

        self.assertEqual(
            dormancy.planning_status,
            "deferred-by-corrective-review",
        )

    def test_unfunded_p1_cannot_be_bypassed_by_p2(self):

        budget = replace(
            DEFAULT_BUDGET,
            ordinary_budget=Decimal("20"),
        )

        plan = self.plan(
            operations=[
                "review_request",
                "dormancy_assessment",
            ],
            budget=budget,
        )

        self.assertEqual(
            self.find_task(
                plan,
                "review_request",
            ).planning_status,
            "ordinary-budget-insufficient",
        )

        self.assertEqual(
            self.find_task(
                plan,
                "dormancy_assessment",
            ).planning_status,
            "deferred-by-corrective-review",
        )

        self.assertEqual(
            plan.ledger.ordinary_reserved,
            Decimal("0"),
        )

    def test_p0_suspends_other_assets_in_same_batch(self):

        second = build_asset(2)

        assessments = [
            (
                self.asset,
                self.report([
                    "review_request",
                ]),
            ),
            (
                second,
                self.report(
                    ["protective_hold_assessment"],
                    asset=second,
                ),
            ),
        ]

        plan = self.plan(
            assessments=assessments
        )

        self.assertTrue(
            plan.ordinary_processing_suspended
        )

        self.assertEqual(
            self.find_task(
                plan,
                "review_request",
            ).planning_status,
            "deferred-by-protection",
        )

    def test_same_revision_has_only_one_ordinary_plan(self):

        plan = self.plan([
            "review_request",
            "dependency_review",
        ])

        planned = [
            task
            for task in plan.tasks
            if task.planning_status == "planned"
        ]

        self.assertEqual(
            len(planned),
            1,
        )

        deferred = [
            task
            for task in plan.tasks
            if task.planning_status
            == "deferred-by-existing-asset-plan"
        ]

        self.assertEqual(
            len(deferred),
            1,
        )

    def test_priority_mismatch_rejected(self):

        recommendation = build_recommendation(
            "protective_hold_assessment"
        )

        recommendation["priority_class"] = "P2"

        report = build_validity_report(
            self.asset,
            [recommendation],
        )

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                assessments=[
                    (self.asset, report),
                ]
            )

    def test_duplicate_recommendations_are_deduplicated(self):

        recommendation = build_recommendation(
            "review_request"
        )

        report = build_validity_report(
            self.asset,
            [
                recommendation,
                copy.deepcopy(recommendation),
            ],
        )

        plan = self.plan(
            assessments=[
                (self.asset, report),
            ]
        )

        self.assertEqual(
            len(plan.tasks),
            1,
        )


# ============================================================
# 6. Ordinary budget control
# ============================================================

class TestOrdinaryProcessing(MetabolismTestCase):

    def test_review_budget_reservation(self):

        plan = self.plan([
            "review_request",
        ])

        self.assertEqual(
            plan.ledger.ordinary_reserved,
            Decimal("150"),
        )

        self.assertEqual(
            plan.ledger.ordinary_remaining,
            Decimal("850"),
        )

    def test_insufficient_budget_defers_review(self):

        budget = replace(
            DEFAULT_BUDGET,
            ordinary_budget=Decimal("149"),
        )

        plan = self.plan(
            operations=["review_request"],
            budget=budget,
        )

        self.assertEqual(
            self.find_task(
                plan,
                "review_request",
            ).planning_status,
            "ordinary-budget-insufficient",
        )

    def test_exact_budget_allows_review_plan(self):

        budget = replace(
            DEFAULT_BUDGET,
            ordinary_budget=Decimal("150"),
        )

        plan = self.plan(
            operations=["review_request"],
            budget=budget,
        )

        self.assertEqual(
            self.find_task(
                plan,
                "review_request",
            ).planning_status,
            "planned",
        )

        self.assertEqual(
            plan.ledger.ordinary_remaining,
            Decimal("0"),
        )

    def test_multiple_assets_share_budget(self):

        second = build_asset(2)

        budget = replace(
            DEFAULT_BUDGET,
            ordinary_budget=Decimal("200"),
        )

        plan = self.plan(
            assessments=[
                (
                    self.asset,
                    self.report(["review_request"]),
                ),
                (
                    second,
                    self.report(
                        ["review_request"],
                        asset=second,
                    ),
                ),
            ],
            budget=budget,
        )

        statuses = [
            task.planning_status
            for task in plan.tasks
        ]

        self.assertEqual(
            statuses.count("planned"),
            1,
        )

        self.assertEqual(
            statuses.count(
                "ordinary-budget-insufficient"
            ),
            1,
        )

        self.assertEqual(
            plan.ledger.ordinary_remaining,
            Decimal("50"),
        )

    def test_unknown_operation_cost_defers_plan(self):

        plan = self.plan(
            operations=["review_request"],
            costs={},
        )

        self.assertEqual(
            self.find_task(
                plan,
                "review_request",
            ).planning_status,
            "cost-unresolved",
        )

    def test_negative_operation_cost_is_rejected(self):

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                operations=["review_request"],
                costs={
                    "review_request": -1,
                },
            )

    def test_unknown_cost_operation_is_rejected(self):

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                operations=["review_request"],
                costs={
                    "undefined-operation": 100,
                },
            )


# ============================================================
# 7. Lifecycle transition compatibility
# ============================================================

class TestTransitionCompatibility(unittest.TestCase):

    def test_verified_active_to_dormant(self):

        self.assertTrue(
            transition_pair_allowed(
                "verified",
                "verified",
                "active",
                "dormant",
            )
        )

    def test_verified_dormant_to_active(self):

        self.assertTrue(
            transition_pair_allowed(
                "verified",
                "verified",
                "dormant",
                "active",
            )
        )

        # Pair compatibility alone does not authorize
        # activation or verify certificate eligibility.

    def test_verified_active_to_stale(self):

        self.assertTrue(
            transition_pair_allowed(
                "verified",
                "verified",
                "active",
                "stale",
            )
        )

    def test_candidate_cannot_be_active(self):

        self.assertFalse(
            transition_pair_allowed(
                "candidate",
                "candidate",
                "dormant",
                "active",
            )
        )

    def test_direct_stale_to_active_rejected(self):

        self.assertFalse(
            transition_pair_allowed(
                "verified",
                "verified",
                "stale",
                "active",
            )
        )

    def test_direct_deprecated_to_active_rejected(self):

        self.assertFalse(
            transition_pair_allowed(
                "verified",
                "verified",
                "deprecated",
                "active",
            )
        )

    def test_direct_archived_to_active_rejected(self):

        self.assertFalse(
            transition_pair_allowed(
                "verified",
                "verified",
                "archived",
                "active",
            )
        )

    def test_direct_obsolete_to_active_rejected(self):

        self.assertFalse(
            transition_pair_allowed(
                "verified",
                "verified",
                "obsolete",
                "active",
            )
        )

    def test_draft_cannot_skip_candidate_admission(self):

        self.assertFalse(
            transition_pair_allowed(
                "draft",
                "verified",
                "dormant",
                "dormant",
            )
        )

    def test_obsolete_to_stale_is_only_pair_compatible(self):

        self.assertTrue(
            transition_pair_allowed(
                "rejected",
                "review",
                "obsolete",
                "stale",
            )
        )

        # Exceptional authorization, reevaluation evidence,
        # and retained restrictions must still be checked.


# ============================================================
# 8. Transition candidate construction
# ============================================================

class TestTransitionCandidates(MetabolismTestCase):

    def test_dormancy_candidate_preserves_content_version(self):

        candidate = build_transition_candidate(
            asset=self.asset,
            event_type="dormancy",
            new_validation_status="verified",
            new_metabolic_status="dormant",
        )

        self.assertIsNotNone(candidate)

        self.assertEqual(
            candidate["asset_version"],
            self.asset["version"],
        )

        self.assertEqual(
            candidate["record_id"],
            self.asset["record_id"],
        )

    def test_candidate_revision_is_incremented_by_one(self):

        candidate = build_transition_candidate(
            asset=self.asset,
            event_type="dormancy",
            new_validation_status="verified",
            new_metabolic_status="dormant",
        )

        self.assertEqual(
            candidate["proposed_state_revision"],
            self.asset["state_revision"] + 1,
        )

    def test_candidate_does_not_modify_original_revision(self):

        before = copy.deepcopy(
            self.asset
        )

        build_transition_candidate(
            asset=self.asset,
            event_type="dormancy",
            new_validation_status="verified",
            new_metabolic_status="dormant",
        )

        self.assertEqual(
            self.asset,
            before,
        )

    def test_candidate_is_not_executable_event(self):

        candidate = build_transition_candidate(
            asset=self.asset,
            event_type="dormancy",
            new_validation_status="verified",
            new_metabolic_status="dormant",
        )

        self.assertFalse(
            candidate["executable"]
        )

        self.assertFalse(
            candidate["formal_event_materialized"]
        )

        self.assertTrue(
            candidate["atomic_commit_required"]
        )

        self.assertIsNone(
            candidate["authorization_ref"]
        )

    def test_illegal_transition_returns_no_candidate(self):

        self.asset["metabolic_status"] = "stale"

        candidate = build_transition_candidate(
            asset=self.asset,
            event_type="activation",
            new_validation_status="verified",
            new_metabolic_status="active",
        )

        self.assertIsNone(candidate)

    def test_block_requires_protection_scope(self):

        candidate = build_transition_candidate(
            asset=self.asset,
            event_type="review_request",
            new_validation_status="verified",
            new_metabolic_status="stale",
            review_required=True,
            restriction_action="block",
            restriction_scope=None,
        )

        self.assertIsNone(candidate)

    def test_candidate_preserves_previous_verification_dates(self):

        candidate = build_transition_candidate(
            asset=self.asset,
            event_type="review_request",
            new_validation_status="verified",
            new_metabolic_status="stale",
            review_required=True,
        )

        for key in (
            "last_verified_at",
            "review_due_at",
            "finalized_at",
            "verification_certificate_refs",
        ):

            self.assertEqual(
                candidate["previous_metadata"][key],
                candidate["proposed_metadata"][key],
            )

    def test_candidate_does_not_escalate_permissions(self):

        candidate = build_transition_candidate(
            asset=self.asset,
            event_type="dormancy",
            new_validation_status="verified",
            new_metabolic_status="dormant",
        )

        for key in (
            "normal_reuse",
            "evaluation_reuse",
            "partial_reuse",
            "attribution_required",
        ):

            self.assertEqual(
                candidate["previous_metadata"][key],
                candidate["proposed_metadata"][key],
            )

        self.assertFalse(
            candidate["permission_escalation_allowed"]
        )


# ============================================================
# 9. Protective scope planning
# ============================================================

class TestProtectiveScope(MetabolismTestCase):

    def plan_with_scope(
        self,
        scope,
    ) -> MaintenanceTask:

        recommendation = build_recommendation(
            "protective_hold_assessment",
            protection_scope=scope,
        )

        report = build_validity_report(
            self.asset,
            [recommendation],
            protection_required=True,
        )

        plan = self.plan(
            assessments=[
                (self.asset, report),
            ]
        )

        return self.find_task(
            plan,
            "protective_hold_assessment",
        )

    def test_global_protection_suspends_active_state(self):

        task = self.plan_with_scope(
            asset_wide_scope()
        )

        candidate = task.transition_candidate

        self.assertIsNotNone(candidate)

        self.assertEqual(
            candidate["new_metabolic_status"],
            "stale",
        )

        self.assertEqual(
            candidate["restriction_action"],
            "block",
        )

        self.assertTrue(
            candidate["proposed_metadata"][
                "review_required"
            ]
        )

    def test_context_protection_can_preserve_active_state(self):

        task = self.plan_with_scope(
            context_scope()
        )

        candidate = task.transition_candidate

        self.assertEqual(
            candidate["new_metabolic_status"],
            "active",
        )

        self.assertFalse(
            candidate["proposed_metadata"][
                "review_required"
            ]
        )

        self.assertEqual(
            candidate["restriction_action"],
            "block",
        )

    def test_component_protection_preserves_scope(self):

        task = self.plan_with_scope(
            component_scope([4])
        )

        self.assertEqual(
            task.protection_scope["scope_type"],
            "component",
        )

        self.assertEqual(
            task.protection_scope["component_refs"],
            [4],
        )

    def test_unknown_component_scope_fails_conservatively(self):

        task = self.plan_with_scope(
            component_scope([999999])
        )

        self.assertEqual(
            task.protection_scope["scope_type"],
            "unresolved",
        )

        self.assertTrue(
            task.protective_hold_required
        )

    def test_unresolved_scope_suspends_active_state(self):

        task = self.plan_with_scope(None)

        self.assertEqual(
            task.protection_scope["scope_type"],
            "unresolved",
        )

        self.assertEqual(
            task.transition_candidate[
                "new_metabolic_status"
            ],
            "stale",
        )

    def test_protection_does_not_automatically_invalidate_asset(self):

        task = self.plan_with_scope(
            asset_wide_scope()
        )

        self.assertNotEqual(
            task.transition_candidate[
                "new_metabolic_status"
            ],
            "obsolete",
        )

        self.assertNotEqual(
            task.transition_candidate[
                "event_type"
            ],
            "invalidation",
        )

    def test_distinct_protection_scopes_are_not_merged(self):

        report = build_validity_report(
            self.asset,
            [
                build_recommendation(
                    "protective_hold_assessment",
                    protection_scope=component_scope([1]),
                ),
                build_recommendation(
                    "protective_hold_assessment",
                    protection_scope=component_scope([4]),
                ),
            ],
            protection_required=True,
        )

        plan = self.plan(
            assessments=[
                (self.asset, report),
            ]
        )

        self.assertEqual(
            len(plan.tasks),
            2,
        )

        scopes = {
            tuple(task.protection_scope["component_refs"])
            for task in plan.tasks
        }

        self.assertEqual(
            scopes,
            {(1,), (4,)},
        )


# ============================================================
# 10. Corrective metabolism
# ============================================================

class TestCorrectiveMetabolism(MetabolismTestCase):

    def test_review_request_generates_stale_candidate(self):

        plan = self.plan(["review_request"])

        task = self.find_task(
            plan,
            "review_request",
        )

        self.assertEqual(
            task.transition_candidate[
                "event_type"
            ],
            "review_request",
        )

        self.assertEqual(
            task.transition_candidate[
                "new_metabolic_status"
            ],
            "stale",
        )

    def test_context_drift_generates_review_candidate(self):

        plan = self.plan(["drift_detected"])

        task = self.find_task(
            plan,
            "drift_detected",
        )

        self.assertEqual(
            task.transition_candidate[
                "event_type"
            ],
            "drift_detected",
        )

        self.assertTrue(
            task.transition_candidate[
                "proposed_metadata"
            ]["review_required"]
        )

    def test_dependency_review_requires_reevaluation(self):

        plan = self.plan(["dependency_review"])

        task = self.find_task(
            plan,
            "dependency_review",
        )

        self.assertEqual(
            task.priority_class,
            "P1",
        )

        self.assertEqual(
            task.transition_candidate[
                "new_metabolic_status"
            ],
            "stale",
        )

    def test_low_validity_does_not_directly_finalize_deprecation(self):

        plan = self.plan([
            "deprecation_assessment",
        ])

        task = self.find_task(
            plan,
            "deprecation_assessment",
        )

        self.assertEqual(
            task.transition_candidate[
                "new_metabolic_status"
            ],
            "stale",
        )

        self.assertNotEqual(
            task.transition_candidate[
                "new_metabolic_status"
            ],
            "deprecated",
        )

    def test_ordinary_review_does_not_recover_obsolete_asset(self):

        self.asset["validation_status"] = "rejected"
        self.asset["metabolic_status"] = "obsolete"

        plan = self.plan(["review_request"])

        task = self.find_task(
            plan,
            "review_request",
        )

        self.assertIsNone(
            task.transition_candidate
        )

    def test_review_does_not_modify_content(self):

        before = copy.deepcopy(
            self.asset
        )

        self.plan(["review_request"])

        self.assertEqual(
            self.asset,
            before,
        )


# ============================================================
# 11. Discretionary metabolism
# ============================================================

class TestDiscretionaryMetabolism(MetabolismTestCase):

    def test_dormancy_candidate_for_active_asset(self):

        plan = self.plan([
            "dormancy_assessment",
        ])

        task = self.find_task(
            plan,
            "dormancy_assessment",
        )

        self.assertEqual(
            task.transition_candidate[
                "new_metabolic_status"
            ],
            "dormant",
        )

    def test_dormant_asset_does_not_need_another_dormancy_transition(self):

        self.asset["metabolic_status"] = "dormant"

        plan = self.plan([
            "dormancy_assessment",
        ])

        self.assertIsNone(
            self.find_task(
                plan,
                "dormancy_assessment",
            ).transition_candidate
        )

    def test_archival_candidate_for_dormant_asset(self):

        self.asset["metabolic_status"] = "dormant"

        plan = self.plan([
            "archival_assessment",
        ])

        candidate = self.find_task(
            plan,
            "archival_assessment",
        ).transition_candidate

        self.assertEqual(
            candidate["new_metabolic_status"],
            "archived",
        )

    def test_active_asset_is_not_directly_archived_by_planner(self):

        plan = self.plan([
            "archival_assessment",
        ])

        self.assertIsNone(
            self.find_task(
                plan,
                "archival_assessment",
            ).transition_candidate
        )

    def test_obsolete_asset_is_not_deleted(self):

        self.asset["validation_status"] = "rejected"
        self.asset["metabolic_status"] = "obsolete"

        plan = self.plan([
            "archival_assessment",
        ])

        self.assertIsNone(
            self.find_task(
                plan,
                "archival_assessment",
            ).transition_candidate
        )

        self.assertFalse(
            plan.to_dict()[
                "automatic_content_deletion_allowed"
            ]
        )

    def test_archival_candidate_preserves_content(self):

        self.asset["metabolic_status"] = "dormant"

        plan = self.plan([
            "archival_assessment",
        ])

        candidate = self.find_task(
            plan,
            "archival_assessment",
        ).transition_candidate

        self.assertFalse(
            candidate["content_mutation_allowed"]
        )


# ============================================================
# 12. Activation and reactivation boundaries
# ============================================================

class TestActivationBoundary(MetabolismTestCase):

    def test_resource_demand_does_not_authorize_activation(self):

        self.asset["metabolic_status"] = "dormant"

        plan = self.plan([
            "activation_assessment",
        ])

        task = self.find_task(
            plan,
            "activation_assessment",
        )

        self.assertIsNone(
            task.transition_candidate
        )

        self.assert_no_execution(plan)

    def test_activation_requires_current_standard_certificate(self):

        self.asset["metabolic_status"] = "dormant"

        task = self.find_task(
            self.plan(["activation_assessment"]),
            "activation_assessment",
        )

        self.assertIn(
            "Require an eligible current standard certificate.",
            task.required_conditions,
        )

    def test_bootstrap_demand_cannot_activate_asset(self):

        self.asset["metabolic_status"] = "dormant"

        self.asset["permissions"][
            "normal_reuse"
        ] = False

        plan = self.plan([
            "activation_assessment",
        ])

        self.assertIsNone(
            self.find_task(
                plan,
                "activation_assessment",
            ).transition_candidate
        )

        self.assertFalse(
            plan.to_dict()[
                "automatic_activation_allowed"
            ]
        )

    def test_stale_asset_requires_separate_reactivation_assessment(self):

        self.asset["metabolic_status"] = "stale"

        plan = self.plan([
            "reactivation_assessment",
        ])

        task = self.find_task(
            plan,
            "reactivation_assessment",
        )

        self.assertIsNone(
            task.transition_candidate
        )

    def test_obsolete_recovery_requires_exceptional_reevaluation(self):

        self.asset["validation_status"] = "rejected"
        self.asset["metabolic_status"] = "obsolete"

        task = self.find_task(
            self.plan(["reactivation_assessment"]),
            "reactivation_assessment",
        )

        self.assertTrue(
            any(
                "exceptional reevaluation" in condition
                for condition in task.required_conditions
            )
        )

    def test_reactivation_does_not_release_restrictions(self):

        plan = self.plan([
            "reactivation_assessment",
        ])

        self.assertFalse(
            plan.to_dict()[
                "automatic_restriction_release_allowed"
            ]
        )


# ============================================================
# 13. Processing limits
# ============================================================

class TestProcessingLimits(MetabolismTestCase):

    def test_default_maintenance_limits(self):

        self.assertEqual(
            DEFAULT_LIMITS.maximum_assets,
            100,
        )

        self.assertEqual(
            DEFAULT_LIMITS.maximum_ordinary_operations,
            20,
        )

        self.assertEqual(
            DEFAULT_LIMITS.maximum_protective_findings,
            100,
        )

    def test_invalid_limit_rejected(self):

        limits = MaintenanceLimits(
            maximum_assets=0
        )

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            limits.validate()

    def test_population_limit_is_enforced(self):

        second = build_asset(2)

        limits = MaintenanceLimits(
            maximum_assets=1
        )

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                assessments=[
                    (
                        self.asset,
                        self.report(["review_request"]),
                    ),
                    (
                        second,
                        self.report(
                            ["review_request"],
                            asset=second,
                        ),
                    ),
                ],
                limits=limits,
            )

    def test_ordinary_operation_limit_is_enforced(self):

        second = build_asset(2)

        plan = self.plan(
            assessments=[
                (
                    self.asset,
                    self.report(["review_request"]),
                ),
                (
                    second,
                    self.report(
                        ["review_request"],
                        asset=second,
                    ),
                ),
            ],
            limits=MaintenanceLimits(
                maximum_ordinary_operations=1
            ),
        )

        statuses = [
            task.planning_status
            for task in plan.tasks
        ]

        self.assertEqual(
            statuses.count("planned"),
            1,
        )

        self.assertEqual(
            statuses.count(
                "ordinary-operation-limit-reached"
            ),
            1,
        )

    def test_protective_limit_does_not_discard_findings(self):

        second = build_asset(2)

        plan = self.plan(
            assessments=[
                (
                    self.asset,
                    self.report([
                        "protective_hold_assessment",
                    ]),
                ),
                (
                    second,
                    self.report(
                        ["protective_hold_assessment"],
                        asset=second,
                    ),
                ),
            ],
            limits=MaintenanceLimits(
                maximum_protective_findings=1
            ),
        )

        self.assertEqual(
            len(plan.tasks),
            2,
        )

        self.assertTrue(
            all(
                task.protective_hold_required
                for task in plan.tasks
            )
        )

        self.assertTrue(
            any(
                task.planning_status
                == "protective-capacity-escalation"
                for task in plan.tasks
            )
        )

        self.assert_finding(
            plan,
            "PROTECTIVE_PROCESSING_LIMIT_REACHED",
        )

        self.assert_finding(
            plan,
            "FAIL_CLOSED_REQUIRED",
        )


# ============================================================
# 14. Assessment identity and freshness
# ============================================================

class TestAssessmentIdentity(MetabolismTestCase):

    def test_record_identity_mismatch(self):

        report = self.report([
            "review_request",
        ])

        report["record_id"] = str(
            UUID(int=999999)
        )

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                assessments=[
                    (self.asset, report),
                ]
            )

    def test_asset_version_mismatch(self):

        report = self.report([
            "review_request",
        ])

        report["asset_version"] = 2

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                assessments=[
                    (self.asset, report),
                ]
            )

    def test_old_state_revision_rejected(self):

        report = self.report([
            "review_request",
        ])

        report["state_revision"] -= 1

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                assessments=[
                    (self.asset, report),
                ]
            )

    def test_state_mismatch_rejected(self):

        report = self.report([
            "review_request",
        ])

        report["metabolic_status"] = "dormant"

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                assessments=[
                    (self.asset, report),
                ]
            )

    def test_assessment_timestamp_mismatch(self):

        report = self.report([
            "review_request",
        ])

        report["evaluated_at"] = (
            NOW - timedelta(seconds=1)
        ).isoformat()

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                assessments=[
                    (self.asset, report),
                ]
            )

    def test_future_asset_snapshot_rejected(self):

        self.asset["updated_at"] = (
            NOW + timedelta(seconds=1)
        ).isoformat()

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(["review_request"])

    def test_unexpected_authorization_claim_rejected(self):

        report = self.report([
            "review_request",
        ])

        report["operational_reuse_authorized"] = True

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                assessments=[
                    (self.asset, report),
                ]
            )

    def test_unexpected_state_mutation_claim_rejected(self):

        report = self.report([
            "review_request",
        ])

        report["state_mutation_performed"] = True

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                assessments=[
                    (self.asset, report),
                ]
            )


# ============================================================
# 15. Frozen asset population
# ============================================================

class TestMaintenancePopulation(MetabolismTestCase):

    def test_duplicate_record_rejected(self):

        report = self.report([
            "review_request",
        ])

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                assessments=[
                    (self.asset, report),
                    (self.asset, report),
                ]
            )

    def test_multiple_versions_of_same_asset_rejected(self):

        second = copy.deepcopy(
            self.asset
        )

        second["record_id"] = str(
            UUID(int=100099)
        )

        second["version"] = 2

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                assessments=[
                    (
                        self.asset,
                        self.report(["review_request"]),
                    ),
                    (
                        second,
                        self.report(
                            ["review_request"],
                            asset=second,
                        ),
                    ),
                ]
            )

    def test_simulation_and_operational_population_cannot_mix(self):

        second = build_asset(2)

        second_report = build_validity_report(
            second,
            [
                build_recommendation(
                    "review_request"
                )
            ],
            environment="operational",
        )

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            self.plan(
                assessments=[
                    (
                        self.asset,
                        self.report(["review_request"]),
                    ),
                    (
                        second,
                        second_report,
                    ),
                ]
            )

    def test_empty_population_does_not_create_tasks(self):

        plan = self.plan(
            assessments=[]
        )

        self.assertEqual(
            len(plan.tasks),
            0,
        )

        self.assertEqual(
            plan.registered_asset_count,
            0,
        )


# ============================================================
# 16. ERD and EC indicators
# ============================================================

class TestCoverageIndicators(unittest.TestCase):

    def test_standard_population_coverage(self):

        registered = {
            f"asset-{i}"
            for i in range(100)
        }

        evaluated = {
            f"asset-{i}"
            for i in range(60)
        }

        eligible = {
            f"asset-{i}"
            for i in range(45)
        }

        result = calculate_coverage(
            registered,
            evaluated,
            eligible,
        )

        self.assertEqual(
            result["eligible_reasoning_density"],
            0.75,
        )

        self.assertEqual(
            result["evaluation_coverage"],
            0.60,
        )

    def test_empty_evaluated_population_has_unknown_erd(self):

        result = calculate_coverage(
            {"A", "B"},
            set(),
            set(),
        )

        self.assertIsNone(
            result["eligible_reasoning_density"]
        )

        self.assertEqual(
            result["evaluation_coverage"],
            0,
        )

    def test_empty_registered_population_has_unknown_ec(self):

        result = calculate_coverage(
            set(),
            set(),
            set(),
        )

        self.assertIsNone(
            result["evaluation_coverage"]
        )

        self.assertIsNone(
            result["eligible_reasoning_density"]
        )

    def test_evaluated_population_cannot_exceed_registered(self):

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            calculate_coverage(
                {"A"},
                {"A", "B"},
                set(),
            )

    def test_eligible_population_must_be_evaluated(self):

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            calculate_coverage(
                {"A", "B"},
                {"A"},
                {"B"},
            )

    def test_complete_coverage_does_not_imply_eligibility(self):

        result = calculate_coverage(
            {"A", "B"},
            {"A", "B"},
            set(),
        )

        self.assertEqual(
            result["evaluation_coverage"],
            1,
        )

        self.assertEqual(
            result["eligible_reasoning_density"],
            0,
        )

    def test_planned_operations_are_not_completed_evaluations(self):

        result = calculate_coverage(
            {"A"},
            set(),
            set(),
        )

        self.assertFalse(
            result[
                "planned_operations_counted_as_evaluated"
            ]
        )

    def test_population_authentication_is_not_claimed(self):

        result = calculate_coverage(
            {"A"},
            {"A"},
            {"A"},
        )

        self.assertFalse(
            result[
                "population_authentication_performed"
            ]
        )


# ============================================================
# 17. Maintenance Cost Ratio
# ============================================================

class TestMaintenanceCostRatio(unittest.TestCase):

    def test_standard_maintenance_cost_ratio(self):

        result = calculate_maintenance_cost_ratio(
            maintenance_cost=200,
            total_resource_cost=1000,
            comparable=True,
        )

        self.assertEqual(
            result,
            Fraction("0.20"),
        )

    def test_zero_maintenance_cost(self):

        result = calculate_maintenance_cost_ratio(
            maintenance_cost=0,
            total_resource_cost=1000,
            comparable=True,
        )

        self.assertEqual(
            result,
            Fraction(0),
        )

    def test_all_resources_used_for_maintenance(self):

        result = calculate_maintenance_cost_ratio(
            maintenance_cost=1000,
            total_resource_cost=1000,
            comparable=True,
        )

        self.assertEqual(
            result,
            Fraction(1),
        )

    def test_zero_denominator_returns_null(self):

        self.assertIsNone(
            calculate_maintenance_cost_ratio(
                maintenance_cost=0,
                total_resource_cost=0,
                comparable=True,
            )
        )

    def test_unknown_maintenance_cost_returns_null(self):

        self.assertIsNone(
            calculate_maintenance_cost_ratio(
                maintenance_cost=None,
                total_resource_cost=1000,
                comparable=True,
            )
        )

    def test_unknown_total_cost_returns_null(self):

        self.assertIsNone(
            calculate_maintenance_cost_ratio(
                maintenance_cost=200,
                total_resource_cost=None,
                comparable=True,
            )
        )

    def test_noncomparable_costs_return_null(self):

        self.assertIsNone(
            calculate_maintenance_cost_ratio(
                maintenance_cost=200,
                total_resource_cost=1000,
                comparable=False,
            )
        )

    def test_maintenance_cost_cannot_exceed_total(self):

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            calculate_maintenance_cost_ratio(
                maintenance_cost=1200,
                total_resource_cost=1000,
                comparable=True,
            )

    def test_negative_maintenance_cost_rejected(self):

        with self.assertRaises(
            MetabolismEvaluationError
        ):

            calculate_maintenance_cost_ratio(
                maintenance_cost=-1,
                total_resource_cost=1000,
                comparable=True,
            )


# ============================================================
# 18. Validity-to-metabolism integration
# ============================================================

class TestValidityIntegration(unittest.TestCase):

    def setUp(self):

        self.asset = build_test_asset()

        self.certificate = build_test_certificate()

        self.assessment = build_current_assessment(
            self.asset,
            self.certificate,
        )

    def evaluate_and_plan(
        self,
        assessment,
        evaluated_at=NOW,
        budget=DEFAULT_BUDGET,
    ):

        validity = evaluate_validity(
            asset=self.asset,
            certificate=self.certificate,
            context_id=CONTEXT_ID,
            assessment=assessment,
            evaluated_at=evaluated_at,
            environment="simulation",
        )

        plan = evaluate_metabolism(
            assessments=[
                (self.asset, validity),
            ],

            budget=budget,

            operation_costs=DEFAULT_COSTS,

            evaluated_at=evaluated_at,
        )

        return validity, plan

    def test_sufficient_validity_does_not_create_unnecessary_work(self):

        validity, plan = self.evaluate_and_plan(
            self.assessment
        )

        self.assertEqual(
            validity.current_validity,
            Fraction("0.7999"),
        )

        self.assertEqual(
            len(plan.tasks),
            0,
        )

    def test_context_drift_produces_corrective_plan(self):

        assessment = replace(
            self.assessment,
            material_context_drift=True,
        )

        validity, plan = self.evaluate_and_plan(
            assessment
        )

        self.assertIsNone(
            validity.current_validity
        )

        self.assertTrue(
            any(
                task.operation == "drift_detected"
                and task.priority_class == "P1"
                for task in plan.tasks
            )
        )

    def test_low_validity_produces_review_plan(self):

        assessment = replace(
            self.assessment,
            context_compatibility=Fraction("0.80"),
        )

        validity, plan = self.evaluate_and_plan(
            assessment
        )

        self.assertEqual(
            validity.current_validity,
            Fraction("0.6736"),
        )

        self.assertTrue(
            any(
                task.operation == "review_request"
                for task in plan.tasks
            )
        )

    def test_very_low_validity_produces_deprecation_assessment(self):

        assessment = replace(
            self.assessment,
            context_compatibility=Fraction("0.65"),
        )

        validity, plan = self.evaluate_and_plan(
            assessment
        )

        self.assertEqual(
            validity.validity_band,
            "deprecation-candidate",
        )

        self.assertTrue(
            any(
                task.operation == "deprecation_assessment"
                for task in plan.tasks
            )
        )

    def test_deadline_expiration_produces_p1_plan(self):

        validity, plan = self.evaluate_and_plan(
            assessment=None,
            evaluated_at=REVIEW_DEADLINE,
        )

        self.assertTrue(
            validity.review_due
        )

        self.assertEqual(
            validity.decision_status,
            "rejected",
        )

        self.assertTrue(
            any(
                task.priority_class == "P1"
                and task.operation == "review_request"
                for task in plan.tasks
            )
        )

    def test_critical_finding_produces_p0_plan_despite_zero_budget(self):

        assessment = replace(
            self.assessment,
            critical_falsification=True,
        )

        budget = replace(
            DEFAULT_BUDGET,
            ordinary_budget=Decimal("0"),
            protective_budget=Decimal("0"),
        )

        validity, plan = self.evaluate_and_plan(
            assessment,
            budget=budget,
        )

        self.assertTrue(
            validity.protection_required
        )

        self.assertTrue(
            plan.protective_processing_incomplete
        )

        self.assertTrue(
            plan.ordinary_processing_suspended
        )

        self.assertTrue(
            any(
                task.priority_class == "P0"
                and task.protective_hold_required
                for task in plan.tasks
            )
        )

    def test_pipeline_does_not_mutate_asset_or_certificate(self):

        before_asset = copy.deepcopy(
            self.asset
        )

        before_certificate = copy.deepcopy(
            self.certificate
        )

        assessment = replace(
            self.assessment,
            critical_falsification=True,
        )

        self.evaluate_and_plan(assessment)

        self.assertEqual(
            self.asset,
            before_asset,
        )

        self.assertEqual(
            self.certificate,
            before_certificate,
        )


# ============================================================
# 19. Proposed metabolism event assessment
# ============================================================

class TestMetabolismEvents(unittest.TestCase):

    def test_existing_scoped_event_is_static_candidate(self):

        asset = load_json(
            EXAMPLE_DIR / "active-asset.json"
        )

        event = load_json(
            EXAMPLE_DIR / "metabolism-event.json"
        )

        result = assess_metabolism_event(
            event,
            asset,
        )

        self.assertEqual(
            result["schema_result"],
            "pass",
            result,
        )

        self.assertEqual(
            result["lifecycle_result"],
            "pass",
            result,
        )

        self.assertTrue(
            result["static_transition_candidate"]
        )

        self.assertEqual(
            result["decision_status"],
            "deferred",
        )

        self.assertFalse(
            result["transaction_commit_allowed"]
        )

    def test_invalid_transition_is_rejected(self):

        event = load_json(
            EXAMPLE_DIR / "invalid-transition.json"
        )

        asset = load_json(
            EXAMPLE_DIR / "active-asset.json"
        )

        result = assess_metabolism_event(
            event,
            asset,
        )

        self.assertEqual(
            result["decision_status"],
            "rejected",
        )

        self.assertFalse(
            result["static_transition_candidate"]
        )

        self.assertFalse(
            result["transaction_commit_allowed"]
        )

        self.assertEqual(
            result["state_revision_increment"],
            0,
        )

    def test_invalid_revision_increment_is_detected(self):

        asset = load_json(
            EXAMPLE_DIR / "active-asset.json"
        )

        event = load_json(
            EXAMPLE_DIR / "metabolism-event.json"
        )

        baseline = assess_metabolism_event(
            event,
            asset,
        )

        self.assertTrue(
            baseline["static_transition_candidate"],
            baseline,
        )

        event["new_state_revision"] += 1

        result = assess_metabolism_event(
            event,
            asset,
        )

        self.assertEqual(
            result["decision_status"],
            "rejected",
        )

        codes = {
            item["code"]
            for item in result["lifecycle_violations"]
        }

        self.assertIn(
            "REVISION_INCREMENT_INVALID",
            codes,
        )

    def test_stale_previous_revision_is_detected(self):

        asset = load_json(
            EXAMPLE_DIR / "active-asset.json"
        )

        event = load_json(
            EXAMPLE_DIR / "metabolism-event.json"
        )

        baseline = assess_metabolism_event(
            event,
            asset,
        )

        self.assertTrue(
            baseline["static_transition_candidate"],
            baseline,
        )

        event["previous_state_revision"] -= 1

        event["new_state_revision"] -= 1

        result = assess_metabolism_event(
            event,
            asset,
        )

        codes = {
            item["code"]
            for item in result["lifecycle_violations"]
        }

        self.assertIn(
            "CURRENT_STATE_MISMATCH",
            codes,
        )

    def test_previous_metadata_mismatch_is_detected(self):

        asset = load_json(
            EXAMPLE_DIR / "active-asset.json"
        )

        event = load_json(
            EXAMPLE_DIR / "metabolism-event.json"
        )

        event["previous_metadata"][
            "normal_reuse"
        ] = False

        result = assess_metabolism_event(
            event,
            asset,
        )

        codes = {
            item["code"]
            for item in result["lifecycle_violations"]
        }

        self.assertIn(
            "PREVIOUS_METADATA_MISMATCH",
            codes,
        )

    def test_asset_wide_block_cannot_leave_asset_active(self):

        asset = load_json(
            EXAMPLE_DIR / "active-asset.json"
        )

        event = load_json(
            EXAMPLE_DIR / "metabolism-event.json"
        )

        event["payload"][
            "restriction_scope"
        ] = asset_wide_scope()

        result = assess_metabolism_event(
            event,
            asset,
        )

        self.assertEqual(
            result["decision_status"],
            "rejected",
        )

        codes = {
            item["code"]
            for item in result["lifecycle_violations"]
        }

        self.assertIn(
            "GLOBAL_BLOCK_ACTIVE_CONFLICT",
            codes,
        )

    def test_event_assessment_does_not_apply_projection(self):

        asset = load_json(
            EXAMPLE_DIR / "active-asset.json"
        )

        event = load_json(
            EXAMPLE_DIR / "metabolism-event.json"
        )

        before = copy.deepcopy(asset)

        result = assess_metabolism_event(
            event,
            asset,
        )

        self.assertEqual(
            asset,
            before,
        )

        self.assertFalse(
            result["state_mutation_performed"]
        )


# ============================================================
# 20. Planning determinism and immutability
# ============================================================

class TestPlanningIntegrity(MetabolismTestCase):

    def test_deterministic_order_for_same_population(self):

        second = build_asset(2)

        assessments = [
            (
                self.asset,
                self.report(["review_request"]),
            ),
            (
                second,
                self.report(
                    ["review_request"],
                    asset=second,
                ),
            ),
        ]

        first = self.plan(
            assessments=assessments
        )

        second_plan = self.plan(
            assessments=list(
                reversed(assessments)
            )
        )

        self.assertEqual(
            first.to_dict(),
            second_plan.to_dict(),
        )

    def test_plan_does_not_modify_asset(self):

        before = copy.deepcopy(
            self.asset
        )

        self.plan([
            "review_request",
            "dormancy_assessment",
        ])

        self.assertEqual(
            self.asset,
            before,
        )

    def test_plan_does_not_modify_validity_report(self):

        report = self.report([
            "protective_hold_assessment",
            "review_request",
        ])

        before = copy.deepcopy(report)

        self.plan(
            assessments=[
                (self.asset, report),
            ]
        )

        self.assertEqual(
            report,
            before,
        )

    def test_planning_does_not_mutate_budget_configuration(self):

        before = copy.deepcopy(
            self.budget
        )

        self.plan(["review_request"])

        self.assertEqual(
            self.budget,
            before,
        )

    def test_planned_task_is_not_executed_task(self):

        plan = self.plan([
            "review_request",
        ])

        output = plan.to_dict()

        self.assertEqual(
            output["planned_task_count"],
            1,
        )

        self.assertEqual(
            output["executed_task_count"],
            0,
        )

        self.assert_no_execution(plan)

    def test_plan_is_json_serializable(self):

        plan = self.plan([
            "review_request",
        ])

        output = plan.to_dict()

        encoded = json.dumps(
            output,
            allow_nan=False,
        )

        self.assertEqual(
            json.loads(encoded),
            output,
        )

    def test_operational_plan_remains_unauthorized(self):

        report = build_validity_report(
            self.asset,
            [
                build_recommendation(
                    "review_request"
                )
            ],
            environment="operational",
        )

        plan = self.plan(
            assessments=[
                (self.asset, report),
            ]
        )

        self.assert_finding(
            plan,
            "OPERATIONAL_ADAPTER_REQUIRED",
        )

        self.assert_no_execution(plan)


# ============================================================
# Test entry point
# ============================================================

if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )
