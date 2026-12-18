#!/usr/bin/env python3

"""
Reasoning Asset Store (RAS)
Reasoning Metabolism Evaluator

Version: 0.1.0
Organization: Kazene Research Institute

Responsibilities:
    - Evaluate metabolism recommendations.
    - Prioritize protective and corrective operations.
    - Allocate bounded maintenance resources.
    - Construct lifecycle transition candidates.
    - Assess proposed metabolism events.
    - Preserve reasoning content and event history.
    - Calculate maintenance coverage indicators.

Priority classes:
    P0 - Mandatory protective processing
    P1 - Corrective assessment
    P2 - Discretionary resource management

Principles:
    - Protection precedes resource optimization.
    - Unknown mandatory conditions block execution.
    - Ordinary budget exhaustion cannot cancel protection.
    - Inactivity is not semantic invalidity.
    - Bootstrap cannot authorize normal activation.
    - Finalized reasoning content remains immutable.
    - State changes require authorized atomic transactions.

This module is a read-only planning and assessment tool.

It does not commit metabolism events, authenticate authority,
release restrictions, execute reasoning assets, or modify
a PostgreSQL database.
"""

from __future__ import annotations

import argparse
import json
import sys

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

if __package__:
    from .validate import (
        load_json,
        parse_datetime,
        as_decimal,
        lifecycle_violations,
        validate_reasoning_object,
        STATE_COMPATIBILITY,
        VALIDATION_TRANSITIONS,
        METABOLIC_TRANSITIONS,
    )

    from .evaluate_validity import (
        ValidityDecision,
        resolve_protection_scope,
    )

    from .evaluate_gate import score_snapshot

else:
    from validate import (
        load_json,
        parse_datetime,
        as_decimal,
        lifecycle_violations,
        validate_reasoning_object,
        STATE_COMPATIBILITY,
        VALIDATION_TRANSITIONS,
        METABOLIC_TRANSITIONS,
    )

    from evaluate_validity import (
        ValidityDecision,
        resolve_protection_scope,
    )

    from evaluate_gate import score_snapshot


# ============================================================
# Configuration
# ============================================================

VERSION = "0.1.0"

ROOT = Path(__file__).resolve().parents[1]

SCHEMA_DIR = ROOT / "schemas"

DEFAULT_POLICY_ID = "VGS-DEFAULT-001"

DEFAULT_POLICY_VERSION = "0.1.0"

PRIORITY_ORDER = {
    "P0": 0,
    "P1": 1,
    "P2": 2,
}

PROTECTIVE_OPERATIONS = {
    "protective_hold_assessment",
    "critical_invalidation_assessment",
}

CORRECTIVE_OPERATIONS = {
    "review_request",
    "drift_detected",
    "dependency_review",
    "deprecation_assessment",
}

DISCRETIONARY_OPERATIONS = {
    "dormancy_assessment",
    "archival_assessment",
    "activation_assessment",
    "reactivation_assessment",
}

OPERATION_PRIORITY = {
    **{
        operation: "P0"
        for operation in PROTECTIVE_OPERATIONS
    },
    **{
        operation: "P1"
        for operation in CORRECTIVE_OPERATIONS
    },
    **{
        operation: "P2"
        for operation in DISCRETIONARY_OPERATIONS
    },
}


# ============================================================
# Exceptions
# ============================================================

class MetabolismEvaluationError(Exception):
    """Metabolism assessment could not be completed."""


# ============================================================
# Numerical utilities
# ============================================================

def nonnegative_cost(
    value: Any,
) -> Decimal | None:

    if value is None:
        return None

    number = as_decimal(value)

    if number < 0:

        raise MetabolismEvaluationError(
            "Resource cost cannot be negative"
        )

    return number


def valid_count(
    value: Any,
) -> bool:

    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and value >= 0
    )


def decimal_snapshot(
    value: Decimal | None,
) -> str | None:

    if value is None:
        return None

    return format(value, "f")


def calculate_maintenance_cost_ratio(
    maintenance_cost: Any,
    total_resource_cost: Any,
    comparable: bool,
) -> Fraction | None:

    maintenance = nonnegative_cost(
        maintenance_cost
    )

    total = nonnegative_cost(
        total_resource_cost
    )

    if comparable is not True:
        return None

    if maintenance is None or total is None:
        return None

    if maintenance > total:

        raise MetabolismEvaluationError(
            "Maintenance cost exceeds total resource cost"
        )

    if total == 0:
        return None

    return (
        Fraction(maintenance)
        / Fraction(total)
    )


# ============================================================
# Coverage indicators
# ============================================================

def calculate_coverage(
    registered_records: set[str],
    evaluated_records: set[str],
    eligible_records: set[str],
) -> dict:

    """
    ERD: eligible / evaluated
    EC:  evaluated / registered

    The caller must supply a frozen population containing
    one selected version per logical asset.

    Planned or attempted evaluations must not be counted
    as completed evaluations.
    """

    if not evaluated_records.issubset(
        registered_records
    ):

        raise MetabolismEvaluationError(
            "Evaluated population exceeds registered population"
        )

    if not eligible_records.issubset(
        evaluated_records
    ):

        raise MetabolismEvaluationError(
            "Eligible population exceeds evaluated population"
        )

    registered = len(registered_records)
    evaluated = len(evaluated_records)
    eligible = len(eligible_records)

    erd = (
        Fraction(eligible, evaluated)
        if evaluated > 0
        else None
    )

    ec = (
        Fraction(evaluated, registered)
        if registered > 0
        else None
    )

    return {
        "registered_records": registered,
        "evaluated_records": evaluated,
        "eligible_records": eligible,
        "eligible_reasoning_density":
            score_snapshot(erd),
        "evaluation_coverage":
            score_snapshot(ec),
        "population_authentication_performed": False,
        "planned_operations_counted_as_evaluated": False,
    }


# ============================================================
# Maintenance limits
# ============================================================

@dataclass(frozen=True)
class MaintenanceLimits:

    maximum_assets: int = 100

    maximum_ordinary_operations: int = 20

    maximum_protective_findings: int = 100

    def validate(self) -> None:

        for name, value in (
            ("maximum_assets", self.maximum_assets),
            (
                "maximum_ordinary_operations",
                self.maximum_ordinary_operations,
            ),
            (
                "maximum_protective_findings",
                self.maximum_protective_findings,
            ),
        ):

            if not valid_count(value) or value == 0:

                raise MetabolismEvaluationError(
                    f"Invalid maintenance limit: {name}"
                )


DEFAULT_LIMITS = MaintenanceLimits()


# ============================================================
# Resource budget
# ============================================================

@dataclass(frozen=True)
class MaintenanceBudget:

    ordinary_budget: Decimal | None = None

    protective_budget: Decimal | None = None

    resource_unit: str = "virtual-rp"

    measurement_type: str = "simulation"

    budget_approved: bool = False

    def validate(self) -> None:

        nonnegative_cost(
            self.ordinary_budget
        )

        nonnegative_cost(
            self.protective_budget
        )

        if (
            not isinstance(self.resource_unit, str)
            or not self.resource_unit.strip()
        ):

            raise MetabolismEvaluationError(
                "Resource unit is required"
            )

        if self.measurement_type not in {
            "simulation",
            "estimated",
            "measured",
            "unknown",
        }:

            raise MetabolismEvaluationError(
                "Unsupported measurement type"
            )

        if not isinstance(
            self.budget_approved, bool
        ):

            raise MetabolismEvaluationError(
                "Budget approval must be boolean"
            )


@dataclass
class BudgetLedger:

    budget: MaintenanceBudget

    ordinary_reserved: Decimal = Decimal("0")

    protective_reserved: Decimal = Decimal("0")

    @property
    def ordinary_remaining(
        self,
    ) -> Decimal | None:

        if self.budget.ordinary_budget is None:
            return None

        return (
            self.budget.ordinary_budget
            - self.ordinary_reserved
        )

    @property
    def protective_remaining(
        self,
    ) -> Decimal | None:

        if self.budget.protective_budget is None:
            return None

        return (
            self.budget.protective_budget
            - self.protective_reserved
        )

    def reserve(
        self,
        priority: str,
        estimated_cost: Decimal | None,
    ) -> str:

        # The public ledger must reject invalid input even when
        # called directly, outside the maintenance scheduler.
        if not isinstance(priority, str) or priority not in PRIORITY_ORDER:
            raise MetabolismEvaluationError(
                f"Unsupported maintenance priority: {priority!r}"
            )

        # Reject negative, boolean, non-finite and non-numeric
        # costs before changing either reservation counter.
        estimated_cost = nonnegative_cost(estimated_cost)

        if estimated_cost is None:

            return "cost-unresolved"

        # Validate direct budget inputs, including a strictly
        # boolean approval flag, before allowing reservations.
        self.budget.validate()

        if not self.budget.budget_approved:

            return "budget-approval-unresolved"

        if priority == "P0":

            remaining = self.protective_remaining

            if remaining is None:

                return "protective-budget-unresolved"

            if estimated_cost > remaining:

                return "protective-budget-insufficient"

            self.protective_reserved += estimated_cost

            return "planned"

        remaining = self.ordinary_remaining

        if remaining is None:

            return "ordinary-budget-unresolved"

        if estimated_cost > remaining:

            return "ordinary-budget-insufficient"

        self.ordinary_reserved += estimated_cost

        return "planned"

    def to_dict(self) -> dict:

        return {
            "resource_unit":
                self.budget.resource_unit,

            "measurement_type":
                self.budget.measurement_type,

            "budget_approval_declared":
                self.budget.budget_approved,

            "ordinary_budget":
                decimal_snapshot(
                    self.budget.ordinary_budget
                ),

            "ordinary_reserved":
                decimal_snapshot(
                    self.ordinary_reserved
                ),

            "ordinary_remaining":
                decimal_snapshot(
                    self.ordinary_remaining
                ),

            "protective_budget":
                decimal_snapshot(
                    self.budget.protective_budget
                ),

            "protective_reserved":
                decimal_snapshot(
                    self.protective_reserved
                ),

            "protective_remaining":
                decimal_snapshot(
                    self.protective_remaining
                ),

            "actual_resource_consumed": None,

            "reservation_type":
                "hypothetical-planning-reservation",

            "actual_resources_reserved": False,
        }


# ============================================================
# Transition compatibility
# ============================================================

def transition_pair_allowed(
    previous_validation: str,
    new_validation: str,
    previous_metabolic: str,
    new_metabolic: str,
) -> bool:

    if previous_metabolic not in (
        STATE_COMPATIBILITY.get(
            previous_validation,
            set(),
        )
    ):

        return False

    if new_metabolic not in (
        STATE_COMPATIBILITY.get(
            new_validation,
            set(),
        )
    ):

        return False

    if (
        previous_validation != new_validation
        and new_validation not in (
            VALIDATION_TRANSITIONS.get(
                previous_validation,
                set(),
            )
        )
    ):

        return False

    if (
        previous_metabolic != new_metabolic
        and new_metabolic not in (
            METABOLIC_TRANSITIONS.get(
                previous_metabolic,
                set(),
            )
        )
    ):

        return False

    return True


# ============================================================
# Transition candidate
# ============================================================

def build_transition_candidate(
    asset: dict,
    event_type: str,
    new_validation_status: str,
    new_metabolic_status: str,
    review_required: bool | None = None,
    restriction_action: str = "none",
    restriction_scope: dict | None = None,
) -> dict | None:

    previous_validation = asset[
        "validation_status"
    ]

    previous_metabolic = asset[
        "metabolic_status"
    ]

    revision = asset["state_revision"]

    if not transition_pair_allowed(
        previous_validation,
        new_validation_status,
        previous_metabolic,
        new_metabolic_status,
    ):

        return None

    if (
        restriction_action == "block"
        and restriction_scope is None
    ):

        return None

    previous_review = asset.get(
        "review", {}
    )

    permissions = asset.get(
        "permissions", {}
    )

    previous_metadata = {
        "review_required":
            previous_review.get("review_required"),

        "last_verified_at":
            previous_review.get("last_verified_at"),

        "review_due_at":
            previous_review.get("review_due_at"),

        "finalized_at":
            asset.get("finalized_at"),

        "normal_reuse":
            permissions.get("normal_reuse"),

        "evaluation_reuse":
            permissions.get("evaluation_reuse"),

        "partial_reuse":
            permissions.get("partial_reuse"),

        "attribution_required":
            permissions.get("attribution_required"),

        "verification_certificate_refs":
            list(
                asset.get(
                    "verification_certificate_refs",
                    [],
                )
            ),
    }

    new_metadata = dict(
        previous_metadata
    )

    if review_required is not None:

        new_metadata[
            "review_required"
        ] = review_required

    return {
        "document_type":
            "metabolism-transition-candidate",

        "record_id":
            asset["record_id"],

        "asset_id":
            asset["asset_id"],

        "asset_version":
            asset["version"],

        "event_type":
            event_type,

        "previous_validation_status":
            previous_validation,

        "new_validation_status":
            new_validation_status,

        "previous_metabolic_status":
            previous_metabolic,

        "new_metabolic_status":
            new_metabolic_status,

        "previous_state_revision":
            revision,

        "proposed_state_revision":
            revision + 1,

        "previous_metadata":
            previous_metadata,

        "proposed_metadata":
            new_metadata,

        "restriction_action":
            restriction_action,

        "restriction_scope":
            restriction_scope,

        "restriction_id":
            None,

        "authorization_ref":
            None,

        "supporting_validation_event_ref":
            None,

        "authorization_required":
            True,

        "current_revision_recheck_required":
            True,

        "atomic_commit_required":
            True,

        "formal_event_materialized":
            False,

        "schema_conformance_claimed":
            False,

        "content_mutation_allowed":
            False,

        "permission_escalation_allowed":
            False,

        "executable":
            False,
    }


# ============================================================
# Validity assessment input
# ============================================================

def validate_assessment_identity(
    asset: dict,
    validity: dict,
    evaluated_at: datetime,
) -> None:

    expected = (
        asset["record_id"],
        asset["asset_id"],
        asset["version"],
        asset["state_revision"],
    )

    actual = (
        validity.get("record_id"),
        validity.get("asset_id"),
        validity.get("asset_version"),
        validity.get("state_revision"),
    )

    if expected != actual:

        raise MetabolismEvaluationError(
            "Validity assessment identity or revision mismatch"
        )

    if (
        validity.get("validation_status")
        != asset["validation_status"]
        or validity.get("metabolic_status")
        != asset["metabolic_status"]
    ):

        raise MetabolismEvaluationError(
            "Validity assessment state mismatch"
        )

    assessment_at = parse_datetime(
        validity["evaluated_at"]
    )

    if assessment_at != evaluated_at:

        raise MetabolismEvaluationError(
            "Validity assessment timestamp mismatch"
        )

    if (
        parse_datetime(asset["updated_at"])
        > evaluated_at
    ):

        raise MetabolismEvaluationError(
            "Historical state replay is required"
        )

    if validity.get("environment") not in {
        "simulation",
        "operational",
    }:

        raise MetabolismEvaluationError(
            "Unknown assessment environment"
        )

    if (
        validity.get(
            "operational_reuse_authorized"
        ) is True
        or validity.get(
            "state_mutation_performed"
        ) is True
    ):

        raise MetabolismEvaluationError(
            "Unexpected authority or mutation claim"
        )


# ============================================================
# Maintenance task representation
# ============================================================

@dataclass
class MaintenanceTask:

    record_id: str

    asset_id: str

    asset_version: int

    state_revision: int

    priority_class: str

    operation: str

    reason_code: str

    reason: str

    estimated_cost: Decimal | None = None

    protection_scope: dict | None = None

    transition_candidate: dict | None = None

    planning_status: str = "pending"

    protective_hold_required: bool = False

    required_conditions: list[str] = field(
        default_factory=list
    )

    def to_dict(self) -> dict:

        return {
            "record_id":
                self.record_id,

            "asset_id":
                self.asset_id,

            "asset_version":
                self.asset_version,

            "state_revision":
                self.state_revision,

            "priority_class":
                self.priority_class,

            "operation":
                self.operation,

            "reason_code":
                self.reason_code,

            "reason":
                self.reason,

            "estimated_cost":
                decimal_snapshot(
                    self.estimated_cost
                ),

            "protection_scope":
                self.protection_scope,

            "planning_status":
                self.planning_status,

            "protective_hold_required_if_verified":
                self.protective_hold_required,

            "required_conditions":
                self.required_conditions,

            "transition_candidate":
                self.transition_candidate,

            "authorization_required":
                True,

            "execution_authorized":
                False,

            "state_mutation_performed":
                False,
        }


# ============================================================
# Protective task construction
# ============================================================

def configure_protective_task(
    asset: dict,
    task: MaintenanceTask,
) -> None:

    task.protective_hold_required = True

    scope = resolve_protection_scope(
        task.protection_scope
    )

    # A component scope containing nonexistent components
    # is not accepted as a resolved impact boundary.

    if scope["scope_type"] == "component":

        valid_steps = {
            step["step_no"]
            for step in asset.get(
                "reasoning_steps",
                [],
            )
        }

        if not set(
            scope["component_refs"]
        ).issubset(valid_steps):

            scope = resolve_protection_scope(
                None
            )

    task.protection_scope = scope

    validation_status = asset[
        "validation_status"
    ]

    metabolic_status = asset[
        "metabolic_status"
    ]

    task.required_conditions.extend([
        "Independently resolve the critical finding.",
        "Resolve the affected scope conservatively.",
        "Authenticate the protective authority.",
        "Prevent affected reuse while protection is unresolved.",
        "Preserve the original reasoning content.",
        "Commit a confirmed critical finding and its matching "
        "protection atomically.",
        "Recheck required dependent records.",
    ])

    if (
        metabolic_status == "obsolete"
        or validation_status == "draft"
    ):

        # Existing obsolete restrictions require inspection.
        # Draft assets do not need activation suspension.

        return

    new_metabolic = metabolic_status

    scoped = scope["scope_type"] in {
        "context",
        "component",
    }

    if metabolic_status == "active" and not scoped:

        new_metabolic = "stale"

    elif metabolic_status == "dormant" and not scoped:

        if validation_status != "draft":

            new_metabolic = "stale"

    global_review = not (
        metabolic_status == "active"
        and scoped
    )

    # Precautionary protection is not a confirmed
    # full-scope invalidation.

    task.transition_candidate = (
        build_transition_candidate(
            asset=asset,
            event_type="review_request",
            new_validation_status=validation_status,
            new_metabolic_status=new_metabolic,
            review_required=global_review,
            restriction_action="block",
            restriction_scope=scope,
        )
    )

    # An obsolete transition requires independently
    # established full-scope semantic invalidation.
    # This planner never infers it from a score or suspicion.


# ============================================================
# Corrective task construction
# ============================================================

def configure_corrective_task(
    asset: dict,
    task: MaintenanceTask,
) -> None:

    validation_status = asset[
        "validation_status"
    ]

    metabolic_status = asset[
        "metabolic_status"
    ]

    task.required_conditions.extend([
        "Resolve supporting validation observations.",
        "Authenticate the current assessment.",
        "Resolve current assumptions and dependencies.",
        "Resolve applicable restrictions.",
        "Preserve previous verification history.",
    ])

    if metabolic_status in {
        "obsolete",
        "archived",
        "deprecated",
    }:

        # Do not silently recover terminal or inactive
        # states through an ordinary review request.

        task.required_conditions.append(
            "Resolve the existing inactive-state recovery "
            "requirements before proposing a transition."
        )

        return

    if validation_status == "draft":

        task.required_conditions.append(
            "Complete candidate admission before "
            "substantive verification."
        )

        return

    if task.operation == "deprecation_assessment":

        # Deprecation is a review outcome, not an automatic
        # consequence of a low numerical score.

        task.required_conditions.append(
            "An authorized review must establish "
            "that deprecation is appropriate."
        )

        # If currently active, first propose suspension.
        # Do not directly finalize deprecation.

        if metabolic_status == "active":

            task.transition_candidate = (
                build_transition_candidate(
                    asset=asset,
                    event_type="review_request",
                    new_validation_status=validation_status,
                    new_metabolic_status="stale",
                    review_required=True,
                )
            )

        return

    target_metabolic = metabolic_status

    if metabolic_status in {
        "active",
        "dormant",
    }:

        target_metabolic = "stale"

    event_type = (
        "drift_detected"
        if task.operation == "drift_detected"
        else "review_request"
    )

    task.transition_candidate = (
        build_transition_candidate(
            asset=asset,
            event_type=event_type,
            new_validation_status=validation_status,
            new_metabolic_status=target_metabolic,
            review_required=True,
        )
    )


# ============================================================
# Discretionary task construction
# ============================================================

def configure_discretionary_task(
    asset: dict,
    task: MaintenanceTask,
) -> None:

    validation_status = asset[
        "validation_status"
    ]

    metabolic_status = asset[
        "metabolic_status"
    ]

    task.required_conditions.extend([
        "Confirm current demand and maintenance requirements.",
        "Resolve the resource comparison boundary.",
        "Confirm that no higher-priority operation is pending.",
        "Authenticate the required lifecycle authorization.",
    ])

    if task.operation == "dormancy_assessment":

        if metabolic_status == "active":

            task.transition_candidate = (
                build_transition_candidate(
                    asset=asset,
                    event_type="dormancy",
                    new_validation_status=validation_status,
                    new_metabolic_status="dormant",
                )
            )

        return

    if task.operation == "archival_assessment":

        if metabolic_status not in {
            "active",
            "archived",
            "obsolete",
        }:

            task.transition_candidate = (
                build_transition_candidate(
                    asset=asset,
                    event_type="archival",
                    new_validation_status=validation_status,
                    new_metabolic_status="archived",
                )
            )

        task.required_conditions.append(
            "Preserve content, lineage, evidence, "
            "restrictions, and event history."
        )

        return

    if task.operation == "activation_assessment":

        task.required_conditions.extend([
            "Require a verified/dormant asset.",
            "Require normal reuse permission before activation.",
            "Require an eligible current standard certificate.",
            "Require empirical operational verification.",
            "Resolve all mandatory current gates.",
            "Reject expired or evaluation-only certificates.",
            "Require a supporting verification event.",
        ])

        # No activation candidate is produced from
        # resource demand alone.

        return

    if task.operation == "reactivation_assessment":

        task.required_conditions.extend([
            "Resolve the original cause of inactivity.",
            "Resolve all open applicable restrictions.",
            "Require current verification and authorization.",
            "Do not transition directly from stale, deprecated, "
            "archived, or obsolete to active.",
            "For obsolete assets, require exceptional reevaluation "
            "of the original invalidation.",
        ])

        # Recovery may require multiple separate
        # authorized state transitions.

        return


# ============================================================
# Task generation
# ============================================================

def build_maintenance_tasks(
    asset: dict,
    validity: dict,
    operation_costs: dict[str, Any],
    evaluated_at: datetime,
) -> list[MaintenanceTask]:

    validate_assessment_identity(
        asset,
        validity,
        evaluated_at,
    )

    recommendations = validity.get(
        "recommendations",
        [],
    )

    if not isinstance(
        recommendations, list
    ):

        raise MetabolismEvaluationError(
            "Recommendations must be an array"
        )

    recommendations = list(
        recommendations
    )

    # A P0 protection requirement must not disappear
    # merely because its recommendation was omitted.

    if validity.get(
        "protection_required_if_verified"
    ) is True:

        protective_present = any(
            isinstance(item, dict)
            and item.get("operation")
            in PROTECTIVE_OPERATIONS
            for item in recommendations
        )

        if not protective_present:

            recommendations.append({
                "priority_class": "P0",
                "operation": "protective_hold_assessment",
                "reason_code": "CRITICAL_PROTECTION_REQUIRED",
                "reason": (
                    "Protective assessment is required "
                    "before affected reuse."
                ),
                "protection_scope": (
                    resolve_protection_scope(None)
                ),
            })

    tasks = []

    seen = set()

    for recommendation in recommendations:

        if not isinstance(
            recommendation, dict
        ):

            raise MetabolismEvaluationError(
                "Invalid maintenance recommendation"
            )

        operation = recommendation.get(
            "operation"
        )

        expected_priority = OPERATION_PRIORITY.get(
            operation
        )

        if expected_priority is None:

            raise MetabolismEvaluationError(
                f"Unsupported maintenance operation: "
                f"{operation}"
            )

        if (
            recommendation.get("priority_class")
            != expected_priority
        ):

            raise MetabolismEvaluationError(
                "Maintenance priority mismatch"
            )

        reason_code = recommendation.get(
            "reason_code"
        )

        reason = recommendation.get(
            "reason"
        )

        if (
            not isinstance(reason_code, str)
            or not reason_code.strip()
            or not isinstance(reason, str)
            or not reason.strip()
        ):

            raise MetabolismEvaluationError(
                "Recommendation reason is incomplete"
            )

        scope = recommendation.get(
            "protection_scope"
        )

        # Deduplicate identical recommendations without
        # merging different protection scopes.

        identity = (
            operation,
            reason_code,
            json.dumps(
                scope,
                sort_keys=True,
                allow_nan=False,
            ),
        )

        if identity in seen:
            continue

        seen.add(identity)

        task = MaintenanceTask(
            record_id=asset["record_id"],
            asset_id=asset["asset_id"],
            asset_version=asset["version"],
            state_revision=asset["state_revision"],
            priority_class=expected_priority,
            operation=operation,
            reason_code=reason_code,
            reason=reason,
            estimated_cost=nonnegative_cost(
                operation_costs.get(operation)
            ),
            protection_scope=scope,
        )

        if expected_priority == "P0":

            configure_protective_task(
                asset,
                task,
            )

        elif expected_priority == "P1":

            configure_corrective_task(
                asset,
                task,
            )

        else:

            configure_discretionary_task(
                asset,
                task,
            )

        tasks.append(task)

    return tasks


# ============================================================
# Maintenance plan
# ============================================================

@dataclass
class MaintenancePlan:

    evaluated_at: datetime

    environment: str

    ledger: BudgetLedger

    tasks: list[MaintenanceTask] = field(
        default_factory=list
    )

    findings: list[dict] = field(
        default_factory=list
    )

    registered_asset_count: int = 0

    protective_processing_incomplete: bool = False

    ordinary_processing_suspended: bool = False

    def add_finding(
        self,
        code: str,
        severity: str,
        message: str,
    ) -> None:

        self.findings.append({
            "code": code,
            "severity": severity,
            "message": message,
        })

    def to_dict(self) -> dict:

        planned_count = sum(
            task.planning_status == "planned"
            for task in self.tasks
        )

        protective_count = sum(
            task.priority_class == "P0"
            for task in self.tasks
        )

        protective_records = sorted({
            task.record_id
            for task in self.tasks
            if task.priority_class == "P0"
        })

        return {
            "protocol": "RAS",

            "planner_version": VERSION,

            "policy_id": DEFAULT_POLICY_ID,

            "policy_version":
                DEFAULT_POLICY_VERSION,

            "evaluated_at":
                self.evaluated_at.isoformat(),

            "environment":
                self.environment,

            "document_type":
                "reasoning-metabolism-plan",

            "registered_asset_count":
                self.registered_asset_count,

            "maintenance_task_count":
                len(self.tasks),

            "planned_task_count":
                planned_count,

            "protective_task_count":
                protective_count,

            "protective_processing_incomplete":
                self.protective_processing_incomplete,

            "ordinary_processing_suspended":
                self.ordinary_processing_suspended,

            "protective_review_record_ids":
                protective_records,

            "affected_reuse_must_remain_blocked_if_verified":
                protective_count > 0,

            "budget":
                self.ledger.to_dict(),

            "tasks": [
                task.to_dict()
                for task in self.tasks
            ],

            "findings":
                self.findings,

            "executed_task_count":
                0,

            "committed_metabolism_event_count":
                0,

            "completed_evaluation_count":
                0,

            "automatic_activation_allowed":
                False,

            "automatic_restriction_release_allowed":
                False,

            "automatic_content_deletion_allowed":
                False,

            "actual_resource_reservation_performed":
                False,

            "operational_execution_authorized":
                False,

            "state_mutation_performed":
                False,

            "transaction_committed":
                False,
        }


# ============================================================
# Budget allocation and priority scheduling
# ============================================================

def schedule_maintenance(
    plan: MaintenancePlan,
    limits: MaintenanceLimits,
) -> None:

    plan.tasks.sort(
        key=lambda task: (
            PRIORITY_ORDER[
                task.priority_class
            ],
            task.asset_id,
            task.asset_version,
            task.record_id,
            task.operation,
            task.reason_code,
        )
    )

    protective_tasks = [
        task
        for task in plan.tasks
        if task.priority_class == "P0"
    ]

    # P0 findings are retained even when processing
    # capacity is exceeded.

    if len(
        protective_tasks
    ) > limits.maximum_protective_findings:

        plan.add_finding(
            "PROTECTIVE_PROCESSING_LIMIT_REACHED",
            "critical",
            "Protective findings exceed the planning limit. "
            "Retain unresolved protection requirements.",
        )

    if protective_tasks:

        plan.protective_processing_incomplete = True

        # This static planner cannot complete protection.
        # Conservatively suspend ordinary maintenance.

        plan.ordinary_processing_suspended = True

        plan.add_finding(
            "P0_PROTECTION_PRECEDENCE",
            "critical",
            "Protection must be independently resolved "
            "before ordinary maintenance resumes.",
        )

    corrective_records = {
        task.record_id
        for task in plan.tasks
        if task.priority_class == "P1"
    }

    protective_processed = 0

    ordinary_planned = 0

    planned_records = set()

    for task in plan.tasks:

        if task.priority_class == "P0":

            if (
                protective_processed
                >= limits.maximum_protective_findings
            ):

                task.planning_status = (
                    "protective-capacity-escalation"
                )

                continue

            protective_processed += 1

            status = plan.ledger.reserve(
                task.priority_class,
                task.estimated_cost,
            )

            task.planning_status = status

            if status != "planned":

                plan.add_finding(
                    "PROTECTION_RESOURCE_ESCALATION",
                    "critical",
                    f"Protection remains required for "
                    f"{task.record_id}: {status}",
                )

            continue

        if plan.ordinary_processing_suspended:

            task.planning_status = (
                "deferred-by-protection"
            )

            continue

        if (
            task.priority_class == "P2"
            and task.record_id
            in corrective_records
        ):

            task.planning_status = (
                "deferred-by-corrective-review"
            )

            continue

        # Competing state changes must not reserve the
        # same asset revision independently.

        if task.record_id in planned_records:

            task.planning_status = (
                "deferred-by-existing-asset-plan"
            )

            continue

        if (
            ordinary_planned
            >= limits.maximum_ordinary_operations
        ):

            task.planning_status = (
                "ordinary-operation-limit-reached"
            )

            continue

        status = plan.ledger.reserve(
            task.priority_class,
            task.estimated_cost,
        )

        task.planning_status = status

        if status == "planned":

            ordinary_planned += 1

            planned_records.add(
                task.record_id
            )

    if plan.protective_processing_incomplete:

        plan.add_finding(
            "FAIL_CLOSED_REQUIRED",
            "critical",
            "Affected operational reuse must not proceed "
            "while mandatory protection remains unresolved.",
        )

    plan.add_finding(
        "PLANNING_ONLY",
        "info",
        "Planned operations are not executed operations.",
    )


# ============================================================
# Main metabolism evaluator
# ============================================================

def evaluate_metabolism(
    assessments: list[
        tuple[dict, dict | ValidityDecision]
    ],
    budget: MaintenanceBudget,
    operation_costs: dict[str, Any] | None = None,
    evaluated_at: datetime | None = None,
    limits: MaintenanceLimits = DEFAULT_LIMITS,
) -> MaintenancePlan:

    evaluated_at = (
        evaluated_at
        if evaluated_at is not None
        else datetime.now(timezone.utc)
    )

    if evaluated_at.tzinfo is None:

        raise MetabolismEvaluationError(
            "Timezone-aware evaluation time required"
        )

    limits.validate()

    budget.validate()

    operation_costs = operation_costs or {}

    if not isinstance(
        operation_costs, dict
    ):

        raise MetabolismEvaluationError(
            "Operation costs must be an object"
        )

    for operation, cost in operation_costs.items():

        if operation not in OPERATION_PRIORITY:

            raise MetabolismEvaluationError(
                f"Unknown operation cost: {operation}"
            )

        nonnegative_cost(cost)

    if len(assessments) > limits.maximum_assets:

        raise MetabolismEvaluationError(
            "Asset population exceeds the planning limit. "
            "Do not silently truncate protective findings."
        )

    environments = set()

    seen_records = set()

    seen_asset_ids = set()

    normalized = []

    for asset, assessment in assessments:

        errors = validate_reasoning_object(
            asset
        )

        if errors:

            raise MetabolismEvaluationError(
                "Invalid reasoning asset: "
                + "; ".join(errors)
            )

        if asset["record_id"] in seen_records:

            raise MetabolismEvaluationError(
                "Duplicate record in maintenance population"
            )

        if asset["asset_id"] in seen_asset_ids:

            raise MetabolismEvaluationError(
                "Select one content version "
                "per logical asset before planning"
            )

        seen_records.add(
            asset["record_id"]
        )

        seen_asset_ids.add(
            asset["asset_id"]
        )

        validity = (
            assessment.to_dict()
            if isinstance(
                assessment,
                ValidityDecision,
            )
            else assessment
        )

        if not isinstance(validity, dict):

            raise MetabolismEvaluationError(
                "Invalid validity assessment"
            )

        validate_assessment_identity(
            asset,
            validity,
            evaluated_at,
        )

        environments.add(
            validity["environment"]
        )

        normalized.append(
            (asset, validity)
        )

    if len(environments) > 1:

        raise MetabolismEvaluationError(
            "Simulation and operational assessments "
            "must not be mixed"
        )

    environment = (
        next(iter(environments))
        if environments
        else "simulation"
    )

    plan = MaintenancePlan(
        evaluated_at=evaluated_at,
        environment=environment,
        ledger=BudgetLedger(budget),
        registered_asset_count=len(normalized),
    )

    with localcontext() as context:

        context.prec = 50

        for asset, validity in normalized:

            plan.tasks.extend(
                build_maintenance_tasks(
                    asset,
                    validity,
                    operation_costs,
                    evaluated_at,
                )
            )

        schedule_maintenance(
            plan,
            limits,
        )

    if environment == "operational":

        plan.add_finding(
            "OPERATIONAL_ADAPTER_REQUIRED",
            "warning",
            "Operational planning requires authenticated "
            "governance, current state resolution, "
            "resource reservation, and transaction control.",
        )

    if budget.measurement_type == "simulation":

        plan.add_finding(
            "SYNTHETIC_RESOURCE_ACCOUNTING",
            "info",
            "Simulated maintenance costs are not "
            "measured operational consumption.",
        )

    return plan


# ============================================================
# Proposed metabolism event assessment
# ============================================================

def assess_metabolism_event(
    event: dict,
    asset: dict,
) -> dict:

    """
    Independently inspect a proposed event.

    Schema validation and lifecycle validation are both
    performed, including for intentionally invalid fixtures.

    This function does not authenticate supporting references
    or apply any projection changes.
    """

    schema = load_json(
        SCHEMA_DIR
        / "metabolism-event.schema.json"
    )

    Draft202012Validator.check_schema(schema)

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )

    schema_errors = [
        {
            "path": ".".join(
                str(part)
                for part in error.absolute_path
            ) or "$",

            "message": error.message,
        }

        for error in validator.iter_errors(event)
    ]

    violations = []

    try:

        violations.extend(
            {
                "code": code,
                "message": message,
            }

            for code, message
            in lifecycle_violations(event)
        )

    except (
        TypeError,
        ValueError,
        KeyError,
        AttributeError,
    ) as exc:

        violations.append({
            "code": "LIFECYCLE_INPUT_INVALID",
            "message": str(exc),
        })

    identity_checks = (
        (
            "record_id",
            asset["record_id"],
        ),
        (
            "asset_id",
            asset["asset_id"],
        ),
        (
            "asset_version",
            asset["version"],
        ),
        (
            "previous_state_revision",
            asset["state_revision"],
        ),
        (
            "previous_validation_status",
            asset["validation_status"],
        ),
        (
            "previous_metabolic_status",
            asset["metabolic_status"],
        ),
    )

    for key, expected in identity_checks:

        if key in {
            "asset_id",
            "asset_version",
        } and key not in event:

            continue

        if event.get(key) != expected:

            violations.append({
                "code": "CURRENT_STATE_MISMATCH",
                "message": f"Current state mismatch: {key}",
            })

    metadata = event.get(
        "previous_metadata",
        {},
    )

    if not isinstance(metadata, dict):

        violations.append({
            "code": "INVALID_PREVIOUS_METADATA",
            "message": "Previous metadata must be an object.",
        })

        metadata = {}

    current_metadata = {
        **asset.get("permissions", {}),
        **asset.get("review", {}),

        "finalized_at":
            asset.get("finalized_at"),

        "verification_certificate_refs":
            asset.get(
                "verification_certificate_refs",
                [],
            ),
    }

    for key, actual in metadata.items():

        if (
            key in current_metadata
            and current_metadata[key] != actual
        ):

            violations.append({
                "code": "PREVIOUS_METADATA_MISMATCH",
                "message": f"Snapshot mismatch: {key}",
            })

    static_pass = (
        not schema_errors
        and not violations
    )

    return {
        "event_id":
            event.get("event_id"),

        "record_id":
            asset["record_id"],

        "current_state_revision":
            asset["state_revision"],

        "schema_result":
            "fail" if schema_errors else "pass",

        "lifecycle_result":
            "fail" if violations else "pass",

        "static_transition_candidate":
            static_pass,

        "decision_status":
            "deferred"
            if static_pass
            else "rejected",

        "schema_errors":
            schema_errors,

        "lifecycle_violations":
            violations,

        "authorization_authenticated":
            False,

        "certificate_currently_authenticated":
            False,

        "restriction_history_replayed":
            False,

        "idempotency_checked":
            False,

        "transaction_commit_allowed":
            False,

        "state_mutation_performed":
            False,

        "state_revision_increment":
            0,
    }


# ============================================================
# Asset loading
# ============================================================

def load_asset(
    path: Path,
) -> dict:

    asset = load_json(path)

    schema = load_json(
        SCHEMA_DIR
        / "reasoning-object.schema.json"
    )

    Draft202012Validator.check_schema(schema)

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )

    errors = list(
        validator.iter_errors(asset)
    )

    if errors:

        raise MetabolismEvaluationError(
            f"Asset schema error: {errors[0].message}"
        )

    local_errors = validate_reasoning_object(
        asset
    )

    if local_errors:

        raise MetabolismEvaluationError(
            "; ".join(local_errors)
        )

    return asset


# ============================================================
# Human-readable output
# ============================================================

def print_plan(
    plan: MaintenancePlan,
) -> None:

    data = plan.to_dict()

    print("=" * 64)
    print("RAS — REASONING METABOLISM")
    print(f"Version: {VERSION}")
    print("=" * 64)

    print(
        f"Environment: {data['environment']}"
    )

    print(
        f"Assets: {data['registered_asset_count']}"
    )

    print(
        f"Tasks: {data['maintenance_task_count']}"
    )

    print(
        f"Planned: {data['planned_task_count']}"
    )

    print()
    print("RESOURCE BUDGET")
    print("-" * 64)

    for key, value in data["budget"].items():

        print(f"{key:<35}: {value}")

    print()
    print("MAINTENANCE TASKS")
    print("-" * 64)

    for task in plan.tasks:

        print(
            f"[{task.priority_class}] "
            f"{task.operation}"
        )

        print(
            f"  Record: {task.record_id}"
        )

        print(
            f"  Status: {task.planning_status}"
        )

        print(
            f"  Cost: {task.estimated_cost}"
        )

        print(
            f"  Reason: {task.reason}"
        )

        if task.transition_candidate:

            candidate = task.transition_candidate

            print(
                "  Proposed transition: "
                f"{candidate['previous_metabolic_status']}"
                " -> "
                f"{candidate['new_metabolic_status']}"
            )

        print()

    print("FINDINGS")
    print("-" * 64)

    for finding in plan.findings:

        print(
            f"[{finding['severity'].upper()}] "
            f"{finding['code']}"
        )

        print(
            f"  {finding['message']}"
        )

    print()
    print("Operational authorization: FALSE")
    print("State mutation performed: FALSE")


# ============================================================
# Command-line interface
# ============================================================

def parse_arguments() -> argparse.Namespace:

    parser = argparse.ArgumentParser(
        description=(
            "Plan reasoning metabolism without "
            "executing lifecycle transitions."
        )
    )

    parser.add_argument(
        "--asset",
        required=True,
        type=Path,
    )

    inputs = parser.add_mutually_exclusive_group(
        required=True
    )

    inputs.add_argument(
        "--validity",
        type=Path,
        help="Output from evaluate_validity.py",
    )

    inputs.add_argument(
        "--event",
        type=Path,
        help="Proposed metabolism event to inspect",
    )

    parser.add_argument(
        "--ordinary-budget",
        type=Decimal,
        default=None,
    )

    parser.add_argument(
        "--protective-budget",
        type=Decimal,
        default=None,
    )

    parser.add_argument(
        "--resource-unit",
        default="virtual-rp",
    )

    parser.add_argument(
        "--measurement-type",
        choices=(
            "simulation",
            "estimated",
            "measured",
            "unknown",
        ),
        default="simulation",
    )

    parser.add_argument(
        "--budget-approved",
        action="store_true",
        help="Declare hypothetical planning approval",
    )

    parser.add_argument(
        "--costs",
        type=Path,
        default=None,
        help="Operation cost estimates JSON file",
    )

    parser.add_argument(
        "--at",
        default=None,
    )

    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"RAS Metabolism Evaluator {VERSION}",
    )

    return parser.parse_args()


def main() -> int:

    args = parse_arguments()

    try:

        asset = load_asset(
            args.asset
        )

        if args.event is not None:

            result = assess_metabolism_event(
                load_json(args.event),
                asset,
            )

            print(
                json.dumps(
                    result,
                    ensure_ascii=False,
                    indent=2,
                    allow_nan=False,
                )
            )

            return (
                1
                if result["decision_status"]
                == "rejected"
                else 2
            )

        validity = load_json(
            args.validity
        )

        evaluated_at = (
            parse_datetime(args.at)
            if args.at is not None
            else parse_datetime(
                validity["evaluated_at"]
            )
        )

        operation_costs = (
            load_json(args.costs)
            if args.costs is not None
            else {}
        )

        budget = MaintenanceBudget(
            ordinary_budget=args.ordinary_budget,
            protective_budget=args.protective_budget,
            resource_unit=args.resource_unit,
            measurement_type=args.measurement_type,
            budget_approved=args.budget_approved,
        )

        plan = evaluate_metabolism(
            assessments=[
                (asset, validity)
            ],
            budget=budget,
            operation_costs=operation_costs,
            evaluated_at=evaluated_at,
        )

        if args.json_output:

            print(
                json.dumps(
                    plan.to_dict(),
                    ensure_ascii=False,
                    indent=2,
                    allow_nan=False,
                )
            )

        else:

            print_plan(plan)

        if plan.protective_processing_incomplete:

            return 2

        if any(
            task.planning_status != "planned"
            for task in plan.tasks
        ):

            return 2

        return 0

    except (
        MetabolismEvaluationError,
        OSError,
        ValueError,
        TypeError,
        KeyError,
        ArithmeticError,
    ) as exc:

        print(
            f"[ERROR] {exc}",
            file=sys.stderr,
        )

        return 3

    except Exception as exc:

        print(
            f"[ERROR] Metabolism evaluation failed: {exc}",
            file=sys.stderr,
        )

        return 3


if __name__ == "__main__":

    sys.exit(main())
