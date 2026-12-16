#!/usr/bin/env python3

"""
Reasoning Asset Store (RAS)
Current Validity Evaluator

Version: 0.1.0
Organization: Kazene Research Institute

Responsibilities:
    - Preserve historical verification scores.
    - Evaluate current contextual compatibility.
    - Recalculate current validity.
    - Detect review deadline expiration.
    - Detect contextual and dependency drift.
    - Identify inactivity-based archival candidates.
    - Recommend bounded metabolism operations.
    - Prioritize critical protective requirements.

Principles:
    - Historical verification is not current eligibility.
    - Unknown values remain unknown.
    - Time alone does not invalidate reasoning.
    - Inactivity is not semantic invalidity.
    - Critical falsification overrides numerical scores.
    - Bootstrap validity is not standard validity.
    - Simulation cannot authorize operational mutation.

This module is read-only.

It does not issue certificates, execute reasoning assets,
release restrictions, or commit lifecycle transitions.
"""

from __future__ import annotations

import argparse
import json
import sys

from dataclasses import dataclass, field
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from typing import Any

from jsonschema import (
    Draft202012Validator,
    FormatChecker,
)

if __package__:
    from .validate import (
        load_json,
        parse_datetime,
        validate_reasoning_object,
        validate_certificate,
    )

    from .evaluate_reuse import (
        certificate_numeric_assessment,
    )

    from .evaluate_gate import (
        VerificationPolicy,
        DEFAULT_POLICY,
        resolve_policy,
        resolve_profiles,
        score_snapshot,
        valid_score,
    )
else:
    from validate import (
        load_json,
        parse_datetime,
        validate_reasoning_object,
        validate_certificate,
    )

    from evaluate_reuse import (
        certificate_numeric_assessment,
    )

    from evaluate_gate import (
        VerificationPolicy,
        DEFAULT_POLICY,
        resolve_policy,
        resolve_profiles,
        score_snapshot,
        valid_score,
    )


# ============================================================
# Configuration
# ============================================================

VERSION = "0.1.0"

ROOT = Path(__file__).resolve().parents[1]

SCHEMA_DIR = ROOT / "schemas"

INACTIVITY_REVIEW_YEARS = 3

GATE_RESULTS = {
    "pass",
    "fail",
    "unknown",
}

PRIORITY_ORDER = {
    "P0": 0,
    "P1": 1,
    "P2": 2,
}


# ============================================================
# Exceptions
# ============================================================

class ValidityEvaluationError(Exception):
    """Current validity evaluation could not be completed."""


# ============================================================
# Numerical utilities
# ============================================================

def to_fraction(
    value: Any,
) -> Fraction | None:

    if value is None:
        return None

    if not valid_score(value):

        raise ValidityEvaluationError(
            f"Invalid score: {value!r}"
        )

    return Fraction(str(value))


def calculate_current_validity(
    verification_quality: Any,
    context_compatibility: Any,
) -> Fraction | None:

    quality = to_fraction(
        verification_quality
    )

    compatibility = to_fraction(
        context_compatibility
    )

    if quality is None or compatibility is None:
        return None

    return quality * compatibility


def calculate_validity_difference(
    historical: Any,
    current: Any,
) -> Fraction | None:

    historical_score = to_fraction(
        historical
    )

    current_score = to_fraction(
        current
    )

    if (
        historical_score is None
        or current_score is None
    ):
        return None

    return current_score - historical_score


def signed_score_snapshot(
    value: Fraction | None,
) -> float | None:

    if value is None:
        return None

    sign = -1 if value < 0 else 1

    return sign * score_snapshot(
        abs(value)
    )


def classify_validity(
    score: Fraction | None,
    policy: VerificationPolicy = DEFAULT_POLICY,
    evaluation_mode: str = "standard",
) -> str:

    if score is None:
        return "unknown"

    if evaluation_mode == "bootstrap":

        if score >= policy.minimum_bootstrap_validity:
            return "bootstrap-numeric-candidate"

        return "bootstrap-review-required"

    if evaluation_mode != "standard":

        raise ValidityEvaluationError(
            "Unsupported evaluation mode"
        )

    if score >= policy.minimum_current_validity:
        return "sufficient"

    if score >= policy.deprecation_reference_threshold:
        return "review-required"

    return "deprecation-candidate"


# ============================================================
# Temporal utilities
# ============================================================

def add_calendar_years(
    value: datetime,
    years: int,
) -> datetime:

    """
    Add calendar years in UTC.

    February 29 becomes February 28 when the target
    year is not a leap year.
    """

    if value.tzinfo is None:

        raise ValidityEvaluationError(
            "Timezone-aware timestamp required"
        )

    if (
        isinstance(years, bool)
        or not isinstance(years, int)
        or years < 0
    ):

        raise ValidityEvaluationError(
            "Years must be a nonnegative integer"
        )

    value = value.astimezone(
        timezone.utc
    )

    target_year = value.year + years

    try:

        return value.replace(
            year=target_year
        )

    except ValueError:

        if value.month == 2 and value.day == 29:

            return value.replace(
                year=target_year,
                day=28,
            )

        raise


def elapsed_seconds(
    start: datetime,
    end: datetime,
) -> Fraction:

    delta = end - start

    return (
        Fraction(delta.days * 86400)
        + Fraction(delta.seconds)
        + Fraction(delta.microseconds, 1000000)
    )


def calculate_review_age_index(
    last_verified_at: datetime | None,
    review_due_at: datetime | None,
    evaluated_at: datetime,
) -> Fraction | None:

    """
    Ratio of elapsed review interval.

    0.0 = verification time
    1.0 = review deadline
    >1  = overdue

    This is a temporal indicator, not a quality score.
    """

    if (
        last_verified_at is None
        or review_due_at is None
    ):
        return None

    interval = elapsed_seconds(
        last_verified_at,
        review_due_at,
    )

    elapsed = elapsed_seconds(
        last_verified_at,
        evaluated_at,
    )

    if interval <= 0:

        raise ValidityEvaluationError(
            "Review interval must be positive"
        )

    if elapsed < 0:

        raise ValidityEvaluationError(
            "Evaluation predates verification"
        )

    return elapsed / interval


def deadline_reached(
    deadline: datetime | None,
    evaluated_at: datetime,
) -> bool | None:

    if deadline is None:
        return None

    return evaluated_at >= deadline


# ============================================================
# Current assessment representation
# ============================================================

@dataclass(frozen=True)
class CurrentAssessment:

    """
    Read-only, declared current assessment.

    Its fields are not self-authenticating.

    An operational application must independently resolve
    evidence, identity, authority, and snapshot consistency.
    """

    record_id: str

    asset_version: int

    state_revision: int

    context_id: str

    certificate_ref: str

    assessed_at: datetime

    assessment_basis: str = "unknown"

    structural_integrity: str = "unknown"

    mandatory_assumptions: str = "unknown"

    required_dependencies: str = "unknown"

    evidence_sufficiency: str = "unknown"

    observation_integrity: str = "unknown"

    current_policy_resolved: bool = False

    certificate_history_resolved: bool = False

    certificate_current: bool | None = None

    historical_quality_still_applicable: bool | None = None

    context_compatibility: Fraction | None = None

    material_context_drift: bool | None = None

    blocking_restriction: bool | None = None

    critical_falsification: bool | None = None

    critical_scope: dict | None = None

    material_critical_suspicion: bool | None = None

    usage_history_complete: bool = False

    last_qualified_usage_at: datetime | None = None

    usage_history_refs: tuple[str, ...] = ()

    assessment_event_refs: tuple[str, ...] = ()

    def validate(self) -> None:

        if self.assessment_basis not in {
            "empirical",
            "simulation",
            "unknown",
        }:

            raise ValidityEvaluationError(
                "Unsupported assessment basis"
            )

        if (
            not isinstance(self.record_id, str)
            or not self.record_id.strip()
            or not isinstance(self.context_id, str)
            or not self.context_id.strip()
            or not isinstance(self.certificate_ref, str)
            or not self.certificate_ref.strip()
        ):

            raise ValidityEvaluationError(
                "Assessment identity is incomplete"
            )

        for name, value, minimum in (
            ("asset_version", self.asset_version, 1),
            ("state_revision", self.state_revision, 0),
        ):

            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or value < minimum
            ):

                raise ValidityEvaluationError(
                    f"Invalid {name}"
                )

        if self.assessed_at.tzinfo is None:

            raise ValidityEvaluationError(
                "Assessment timestamp requires timezone"
            )

        for value in (
            self.structural_integrity,
            self.mandatory_assumptions,
            self.required_dependencies,
            self.evidence_sufficiency,
            self.observation_integrity,
        ):

            if value not in GATE_RESULTS:

                raise ValidityEvaluationError(
                    f"Invalid gate result: {value}"
                )

        for value in (
            self.current_policy_resolved,
            self.certificate_history_resolved,
            self.usage_history_complete,
        ):

            if not isinstance(value, bool):

                raise ValidityEvaluationError(
                    "Completeness flags must be boolean"
                )

        for value in (
            self.certificate_current,
            self.historical_quality_still_applicable,
            self.material_context_drift,
            self.blocking_restriction,
            self.critical_falsification,
            self.material_critical_suspicion,
        ):

            if value is not None and not isinstance(
                value, bool
            ):

                raise ValidityEvaluationError(
                    "Assessment flags require boolean or null"
                )

        if self.context_compatibility is not None:

            to_fraction(
                self.context_compatibility
            )

        if self.last_qualified_usage_at is not None:

            if self.last_qualified_usage_at.tzinfo is None:

                raise ValidityEvaluationError(
                    "Usage timestamp requires timezone"
                )

            if (
                self.last_qualified_usage_at
                > self.assessed_at
            ):

                raise ValidityEvaluationError(
                    "Usage observation exceeds assessment time"
                )

        for refs in (
            self.usage_history_refs,
            self.assessment_event_refs,
        ):

            if any(
                not isinstance(ref, str)
                or not ref.strip()
                for ref in refs
            ):

                raise ValidityEvaluationError(
                    "Invalid assessment reference"
                )

            if len(refs) != len(set(refs)):

                raise ValidityEvaluationError(
                    "Duplicate assessment reference"
                )

        if self.critical_scope is not None:

            if not isinstance(
                self.critical_scope, dict
            ):

                raise ValidityEvaluationError(
                    "Critical scope must be an object"
                )

    @classmethod
    def from_dict(
        cls,
        data: dict,
    ) -> CurrentAssessment:

        fields = dict(data)

        fields["assessed_at"] = parse_datetime(
            fields["assessed_at"]
        )

        fields["context_compatibility"] = (
            to_fraction(
                fields.get("context_compatibility")
            )
        )

        last_usage = fields.get(
            "last_qualified_usage_at"
        )

        fields["last_qualified_usage_at"] = (
            parse_datetime(last_usage)
            if last_usage is not None
            else None
        )

        for key in (
            "usage_history_refs",
            "assessment_event_refs",
        ):

            refs = fields.get(key, [])

            if not isinstance(refs, (list, tuple)):

                raise ValidityEvaluationError(
                    f"{key} must be an array"
                )

            fields[key] = tuple(refs)

        assessment = cls(**fields)

        assessment.validate()

        return assessment


# ============================================================
# Findings and recommendations
# ============================================================

@dataclass(frozen=True)
class ValidityFinding:

    code: str

    severity: str

    message: str

    def to_dict(self) -> dict:

        return {
            "code": self.code,
            "severity": self.severity,
            "message": self.message,
        }


@dataclass(frozen=True)
class MetabolismRecommendation:

    priority_class: str

    operation: str

    reason_code: str

    reason: str

    recommended_validation_status: str | None = None

    recommended_metabolic_status: str | None = None

    protection_scope: dict | None = None

    def to_dict(self) -> dict:

        return {
            "priority_class": self.priority_class,
            "operation": self.operation,
            "reason_code": self.reason_code,
            "reason": self.reason,

            "recommended_validation_status":
                self.recommended_validation_status,

            "recommended_metabolic_status":
                self.recommended_metabolic_status,

            "protection_scope":
                self.protection_scope,

            "authorization_required": True,

            "metabolism_event_required": True,

            "executable_event": False,

            "automatically_applied": False,
        }


@dataclass
class ValidityDecision:

    asset: dict

    certificate: dict

    context_id: str

    evaluated_at: datetime

    environment: str

    findings: list[ValidityFinding] = field(
        default_factory=list
    )

    recommendations: list[
        MetabolismRecommendation
    ] = field(
        default_factory=list
    )

    historical_quality: Fraction | None = None

    historical_validity: Fraction | None = None

    current_compatibility: Fraction | None = None

    current_validity: Fraction | None = None

    validity_difference: Fraction | None = None

    validity_band: str = "unknown"

    review_age_index: Fraction | None = None

    review_due: bool | None = None

    inactivity_due: bool | None = None

    inactivity_deadline: datetime | None = None

    protection_required: bool = False

    assessment_accepted_for_analysis: bool = False

    def add(
        self,
        code: str,
        severity: str,
        message: str,
    ) -> None:

        self.findings.append(
            ValidityFinding(
                code,
                severity,
                message,
            )
        )

    def recommend(
        self,
        recommendation: MetabolismRecommendation,
    ) -> None:

        if recommendation not in self.recommendations:

            self.recommendations.append(
                recommendation
            )

    @property
    def declared_condition_status(self) -> str:

        if any(
            item.severity == "block"
            for item in self.findings
        ):
            return "blocked"

        if any(
            item.severity == "review"
            for item in self.findings
        ):
            return "review-required"

        if any(
            item.severity == "unknown"
            for item in self.findings
        ):
            return "unresolved"

        if self.current_validity is None:
            return "unresolved"

        return "numeric-candidate"

    @property
    def decision_status(self) -> str:

        if self.declared_condition_status == "blocked":
            return "rejected"

        # Declared assessments are not authenticated.
        # No operational eligibility can be established.

        return "deferred"

    def to_dict(self) -> dict:

        mode = self.certificate.get(
            "evaluation_mode"
        )

        standard = mode == "standard"

        recommendations = sorted(
            self.recommendations,
            key=lambda item: (
                PRIORITY_ORDER[item.priority_class],
                item.operation,
                item.reason_code,
            ),
        )

        return {
            "protocol": "RAS",
            "evaluator_version": VERSION,

            "record_id": self.asset["record_id"],
            "asset_id": self.asset["asset_id"],
            "asset_version": self.asset["version"],
            "state_revision":
                self.asset["state_revision"],

            "context_id": self.context_id,

            "certificate_ref":
                self.certificate["certificate_id"],

            "evaluation_mode": mode,

            "certificate_basis":
                self.certificate.get("evaluation_basis"),

            "environment": self.environment,

            "evaluated_at":
                self.evaluated_at.isoformat(),

            "validation_status":
                self.asset.get("validation_status"),

            "metabolic_status":
                self.asset.get("metabolic_status"),

            "scores": {
                "historical_vqs":
                    score_snapshot(self.historical_quality)
                    if standard else None,

                "historical_cvs":
                    score_snapshot(self.historical_validity)
                    if standard else None,

                "historical_bvqs":
                    score_snapshot(self.historical_quality)
                    if not standard else None,

                "historical_bcvs":
                    score_snapshot(self.historical_validity)
                    if not standard else None,

                "current_context_compatibility":
                    score_snapshot(self.current_compatibility),

                "current_cvs":
                    score_snapshot(self.current_validity)
                    if standard else None,

                "current_bcvs":
                    score_snapshot(self.current_validity)
                    if not standard else None,

                "validity_difference":
                    signed_score_snapshot(
                        self.validity_difference
                    ),
            },

            "validity_band":
                self.validity_band,

            "review_age_index": (
                score_snapshot(self.review_age_index)
                if self.review_age_index is not None
                else None
            ),

            "review_due":
                self.review_due,

            "inactivity_due":
                self.inactivity_due,

            "inactivity_deadline": (
                self.inactivity_deadline.isoformat()
                if self.inactivity_deadline
                else None
            ),

            "declared_condition_status":
                self.declared_condition_status,

            "decision_status":
                self.decision_status,

            "assessment_accepted_for_analysis":
                self.assessment_accepted_for_analysis,

            "current_assessment_authenticated":
                False,

            "current_validity_independently_established":
                False,

            "protection_required_if_verified":
                self.protection_required,

            "recommendations": [
                item.to_dict()
                for item in recommendations
            ],

            "reason_codes": sorted({
                item.code
                for item in self.findings
            }),

            "findings": [
                item.to_dict()
                for item in self.findings
            ],

            "automatic_time_decay_applied": False,

            "operational_reuse_authorized": False,

            "operational_activation_authorized": False,

            "operational_protection_applied": False,

            "state_mutation_performed": False,

            "certificate_modified": False,

            "state_revision_increment": 0,
        }


# ============================================================
# Document loading
# ============================================================

def load_validated_document(
    path: Path,
    schema_name: str,
) -> dict:

    data = load_json(path)

    schema = load_json(
        SCHEMA_DIR / schema_name
    )

    Draft202012Validator.check_schema(
        schema
    )

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )

    errors = list(
        validator.iter_errors(data)
    )

    if errors:

        raise ValidityEvaluationError(
            f"{path.name}: {errors[0].message}"
        )

    if schema_name == "reasoning-object.schema.json":

        local_errors = validate_reasoning_object(
            data
        )

    elif schema_name == (
        "verification-certificate.schema.json"
    ):

        local_errors = validate_certificate(
            data
        )

    else:

        raise ValidityEvaluationError(
            f"Unsupported schema: {schema_name}"
        )

    if local_errors:

        raise ValidityEvaluationError(
            "; ".join(local_errors)
        )

    return data


# ============================================================
# Asset and certificate identity
# ============================================================

def verify_identity(
    asset: dict,
    certificate: dict,
    context_id: str,
) -> None:

    if (
        certificate.get("record_id")
        != asset.get("record_id")
        or certificate.get("asset_id")
        != asset.get("asset_id")
        or certificate.get("asset_version")
        != asset.get("version")
    ):

        raise ValidityEvaluationError(
            "Asset/certificate identity mismatch"
        )

    if certificate.get("context_id") != context_id:

        raise ValidityEvaluationError(
            "Certificate context mismatch"
        )

    if certificate.get(
        "evaluated_state_revision", -1
    ) > asset.get("state_revision", -1):

        raise ValidityEvaluationError(
            "Certificate refers to a future revision"
        )


# ============================================================
# Historical score extraction
# ============================================================

def evaluate_historical_scores(
    decision: ValidityDecision,
) -> None:

    numeric = certificate_numeric_assessment(
        decision.certificate
    )

    decision.historical_quality = (
        numeric["quality"]
    )

    decision.historical_validity = (
        numeric["validity"]
    )

    if decision.historical_quality is None:

        decision.add(
            "HISTORICAL_QUALITY_UNRESOLVED",
            "unknown",
            "Historical verification quality is unavailable",
        )


# ============================================================
# Stored state assessment
# ============================================================

def evaluate_stored_state(
    decision: ValidityDecision,
) -> None:

    asset = decision.asset

    certificate = decision.certificate

    validation_status = asset.get(
        "validation_status"
    )

    metabolic_status = asset.get(
        "metabolic_status"
    )

    review = asset.get("review", {})

    permissions = asset.get("permissions", {})

    mode = certificate.get(
        "evaluation_mode"
    )

    applicability = asset.get(
        "applicability", {}
    )

    metadata = asset.get(
        "metadata", {}
    )

    if (
        decision.environment == "operational"
        and metadata.get("synthetic") is True
    ):

        decision.add(
            "SYNTHETIC_ASSET",
            "block",
            "Synthetic asset cannot authorize operations",
        )

    if validation_status == "rejected":

        decision.add(
            "ASSET_VALIDATION_REJECTED",
            "block",
            "Asset validation has been rejected",
        )

    elif validation_status != "verified":

        decision.add(
            "ASSET_NOT_VERIFIED",
            "unknown",
            "Asset verification remains unresolved",
        )

    if metabolic_status in {
        "deprecated",
        "obsolete",
        "archived",
    }:

        decision.add(
            "NONREUSABLE_METABOLIC_STATE",
            "block",
            f"Current state: {metabolic_status}",
        )

    elif metabolic_status == "stale":

        decision.add(
            "STALE_ASSET",
            "review",
            "Current reevaluation is required",
        )

    if (
        mode == "standard"
        and permissions.get("normal_reuse") is False
    ):

        decision.add(
            "NORMAL_REUSE_PERMISSION_DENIED",
            "block",
            "Normal reuse permission is disabled",
        )

    if (
        mode == "bootstrap"
        and permissions.get("evaluation_reuse") is not True
    ):

        decision.add(
            "EVALUATION_PERMISSION_NOT_ESTABLISHED",
            "block",
            "Bootstrap evaluation permission is unavailable",
        )

    if review.get("review_required") is True:

        decision.add(
            "MANDATORY_REVIEW_PENDING",
            "review",
            "Asset has a pending mandatory review",
        )

    if decision.context_id in applicability.get(
        "excluded_contexts", []
    ):

        decision.add(
            "CONTEXT_EXPLICITLY_EXCLUDED",
            "block",
            "Requested context is excluded",
        )

    elif decision.context_id not in applicability.get(
        "context_refs", []
    ):

        decision.add(
            "ASSET_CONTEXT_UNRESOLVED",
            "unknown",
            "Requested context is not explicitly established",
        )

    certificate_refs = asset.get(
        "verification_certificate_refs", []
    )

    if certificate["certificate_id"] not in certificate_refs:

        decision.add(
            "CERTIFICATE_NOT_LINKED_TO_ASSET",
            "unknown",
            "Certificate is not listed by the asset snapshot",
        )

    certificate_decision = certificate.get(
        "decision", {}
    )

    if certificate_decision.get("status") == "rejected":

        decision.add(
            "CERTIFICATE_REJECTED",
            "block",
            "Historical certificate records rejection",
        )

    elif certificate_decision.get("status") != "eligible":

        decision.add(
            "CERTIFICATE_NOT_ELIGIBLE",
            "unknown",
            "Historical certificate does not establish eligibility",
        )

    expected_mode = (
        "normal"
        if mode == "standard"
        else "evaluation"
    )

    if certificate_decision.get(
        "authorized_reuse_mode"
    ) != expected_mode:

        decision.add(
            "CERTIFICATE_REUSE_MODE_NOT_ESTABLISHED",
            "unknown",
            "Requested verification mode is not authorized",
        )

    if (
        decision.environment == "operational"
        and certificate.get("evaluation_basis")
        != "empirical"
    ):

        decision.add(
            "NONEMPIRICAL_CERTIFICATE",
            "block",
            "Nonempirical verification cannot authorize operations",
        )

    if (
        decision.environment == "simulation"
        and certificate.get("evaluation_basis")
        != "simulation"
    ):

        decision.add(
            "SIMULATION_BASIS_MISMATCH",
            "block",
            "Simulation requires isolated simulation inputs",
        )

    historical_gates = certificate.get(
        "hard_gates", {}
    )

    for key in (
        "structural_integrity",
        "mandatory_assumptions",
        "required_dependencies",
        "reuse_permission",
        "required_evidence",
        "required_observations",
        "blocking_restriction",
    ):

        if historical_gates.get(key) != "pass":

            decision.add(
                "HISTORICAL_GATE_NOT_SATISFIED",
                "unknown",
                f"Historical gate not satisfied: {key}",
            )


# ============================================================
# Review deadline assessment
# ============================================================

def evaluate_review_deadline(
    decision: ValidityDecision,
) -> None:

    asset_review = decision.asset.get(
        "review", {}
    )

    certificate_review = decision.certificate.get(
        "review", {}
    )

    deadlines = []

    missing_deadline = False

    for label, review in (
        ("asset", asset_review),
        ("certificate", certificate_review),
    ):

        deadline = review.get("review_due_at")

        if deadline is None:

            missing_deadline = True

            decision.add(
                "REVIEW_DEADLINE_UNRESOLVED",
                "unknown",
                f"{label} review deadline is unavailable",
            )

            continue

        deadlines.append(
            parse_datetime(deadline)
        )

    if deadlines:

        effective_deadline = min(deadlines)

        if decision.evaluated_at >= effective_deadline:

            decision.review_due = True

        elif missing_deadline:

            decision.review_due = None

        else:

            decision.review_due = False

    else:

        decision.review_due = None

    last_verified = certificate_review.get(
        "last_verified_at"
    )

    certificate_due = certificate_review.get(
        "review_due_at"
    )

    if last_verified and certificate_due:

        decision.review_age_index = (
            calculate_review_age_index(
                parse_datetime(last_verified),
                parse_datetime(certificate_due),
                decision.evaluated_at,
            )
        )

    if decision.review_due is True:

        decision.add(
            "REVIEW_DEADLINE_REACHED",
            "block",
            "At least one mandatory review deadline has been reached",
        )

        state = decision.asset.get(
            "metabolic_status"
        )

        if state not in {
            "obsolete",
            "archived",
            "deprecated",
        }:

            decision.recommend(
                MetabolismRecommendation(
                    priority_class="P1",

                    operation="review_request",

                    reason_code="REVIEW_DEADLINE_REACHED",

                    reason=(
                        "Request current verification "
                        "before further reuse."
                    ),

                    recommended_metabolic_status="stale",
                )
            )


# ============================================================
# Assessment identity and freshness
# ============================================================

def accept_current_assessment(
    assessment: CurrentAssessment | None,
    decision: ValidityDecision,
) -> bool:

    if assessment is None:

        decision.add(
            "CURRENT_ASSESSMENT_MISSING",
            "unknown",
            "Current validity conditions are unavailable",
        )

        return False

    assessment.validate()

    expected = (
        decision.asset["record_id"],
        decision.asset["version"],
        decision.asset["state_revision"],
        decision.context_id,
        decision.certificate["certificate_id"],
    )

    actual = (
        assessment.record_id,
        assessment.asset_version,
        assessment.state_revision,
        assessment.context_id,
        assessment.certificate_ref,
    )

    if actual != expected:

        decision.add(
            "ASSESSMENT_IDENTITY_MISMATCH",
            "unknown",
            "Assessment does not match the current asset snapshot",
        )

        return False

    if assessment.assessed_at != decision.evaluated_at:

        decision.add(
            "ASSESSMENT_TIMESTAMP_MISMATCH",
            "unknown",
            "Assessment is not bound to the evaluation time",
        )

        return False

    expected_basis = (
        "simulation"
        if decision.environment == "simulation"
        else "empirical"
    )

    if assessment.assessment_basis != expected_basis:

        decision.add(
            "ASSESSMENT_BASIS_MISMATCH",
            "unknown",
            "Assessment basis does not match the environment",
        )

        return False

    decision.assessment_accepted_for_analysis = True

    return True


# ============================================================
# Conservative protection scope
# ============================================================

def resolve_protection_scope(
    scope: dict | None,
) -> dict:

    if isinstance(scope, dict):

        scope_type = scope.get(
            "scope_type"
        )

        context_id = scope.get(
            "context_id"
        )

        components = scope.get(
            "component_refs"
        )

        if (
            scope_type == "asset-wide"
            and context_id is None
            and components == []
        ):

            return {
                "scope_type": "asset-wide",
                "context_id": None,
                "component_refs": [],
                "description": (
                    "Declared asset-wide critical impact."
                ),
            }

        if (
            scope_type == "context"
            and isinstance(context_id, str)
            and context_id.strip()
            and components == []
        ):

            return {
                "scope_type": "context",
                "context_id": context_id,
                "component_refs": [],
                "description": (
                    "Declared context-specific critical impact."
                ),
            }

        if (
            scope_type == "component"
            and (
                context_id is None
                or (
                    isinstance(context_id, str)
                    and context_id.strip()
                )
            )
            and isinstance(components, list)
            and components
            and all(
                isinstance(item, int)
                and not isinstance(item, bool)
                and item > 0
                for item in components
            )
            and len(components) == len(set(components))
        ):

            return {
                "scope_type": "component",
                "context_id": context_id,
                "component_refs": sorted(components),
                "description": (
                    "Declared component-specific critical impact."
                ),
            }

    return {
        "scope_type": "unresolved",
        "context_id": None,
        "component_refs": [],
        "description": (
            "Critical impact requires conservative protection "
            "pending independent scope resolution."
        ),
    }


# ============================================================
# Critical protection assessment
# ============================================================

def evaluate_criticality(
    assessment: CurrentAssessment | None,
    decision: ValidityDecision,
) -> None:

    historical_critical = decision.certificate.get(
        "hard_gates", {}
    ).get(
        "critical_falsification"
    )

    current_critical = (
        assessment.critical_falsification
        if assessment is not None
        else None
    )

    suspected_critical = (
        assessment.material_critical_suspicion
        if assessment is not None
        else None
    )

    if (
        historical_critical is True
        or current_critical is True
        or suspected_critical is True
    ):

        decision.protection_required = True

        decision.add(
            "CRITICAL_PROTECTION_REQUIRED",
            "block",
            "Declared critical finding or material suspicion "
            "requires protective assessment",
        )

        # An unresolved historical critical finding must
        # not be narrowed by a newer unverified declaration.

        scope = (
            resolve_protection_scope(None)
            if historical_critical is True
            else resolve_protection_scope(
                assessment.critical_scope
                if assessment is not None
                else None
            )
        )

        decision.recommend(
            MetabolismRecommendation(
                priority_class="P0",

                operation="protective_hold_assessment",

                reason_code="CRITICAL_PROTECTION_REQUIRED",

                reason=(
                    "Resolve the critical finding and establish "
                    "matching protection before further reuse."
                ),

                protection_scope=scope,
            )
        )

        return

    if (
        current_critical is not False
        or suspected_critical is not False
    ):

        decision.add(
            "CURRENT_CRITICALITY_UNRESOLVED",
            "unknown",
            "Current criticality assessment is incomplete",
        )


# ============================================================
# Current validity conditions
# ============================================================

def evaluate_current_conditions(
    assessment: CurrentAssessment,
    decision: ValidityDecision,
) -> None:

    gates = {
        "structural_integrity":
            assessment.structural_integrity,

        "mandatory_assumptions":
            assessment.mandatory_assumptions,

        "required_dependencies":
            assessment.required_dependencies,

        "required_evidence":
            assessment.evidence_sufficiency,

        "required_observations":
            assessment.observation_integrity,
    }

    for name, result in gates.items():

        if result == "fail":

            decision.add(
                "CURRENT_GATE_FAILED",
                "block",
                f"Current mandatory gate failed: {name}",
            )

        elif result != "pass":

            decision.add(
                "CURRENT_GATE_UNRESOLVED",
                "unknown",
                f"Current mandatory gate unresolved: {name}",
            )

    if not assessment.current_policy_resolved:

        decision.add(
            "CURRENT_POLICY_UNRESOLVED",
            "unknown",
            "Current policy identity and conditions are unresolved",
        )

    if not assessment.certificate_history_resolved:

        decision.add(
            "CERTIFICATE_HISTORY_UNRESOLVED",
            "unknown",
            "Certificate supersession history is unresolved",
        )

    if assessment.certificate_current is False:

        decision.add(
            "CERTIFICATE_NO_LONGER_CURRENT",
            "block",
            "Historical certificate is no longer current",
        )

    elif assessment.certificate_current is not True:

        decision.add(
            "CERTIFICATE_CURRENT_STATUS_UNKNOWN",
            "unknown",
            "Current certificate status is unresolved",
        )

    if assessment.blocking_restriction is True:

        decision.add(
            "ACTIVE_RESTRICTION",
            "block",
            "An applicable blocking restriction is declared",
        )

    elif assessment.blocking_restriction is not False:

        decision.add(
            "RESTRICTION_STATUS_UNRESOLVED",
            "unknown",
            "Current restriction status is unresolved",
        )

    if assessment.material_context_drift is True:

        decision.add(
            "MATERIAL_CONTEXT_DRIFT",
            "review",
            "A material contextual change requires reevaluation",
        )

        decision.recommend(
            MetabolismRecommendation(
                priority_class="P1",

                operation="drift_detected",

                reason_code="MATERIAL_CONTEXT_DRIFT",

                reason=(
                    "Resolve contextual changes before "
                    "reestablishing eligibility."
                ),
            )
        )

    elif assessment.material_context_drift is not False:

        decision.add(
            "CONTEXT_DRIFT_UNRESOLVED",
            "unknown",
            "Context drift has not been assessed",
        )

    if assessment.required_dependencies == "fail":

        decision.recommend(
            MetabolismRecommendation(
                priority_class="P1",

                operation="dependency_review",

                reason_code="DEPENDENCY_NOT_READY",

                reason=(
                    "Resolve current runtime dependencies. "
                    "Do not substitute newer records implicitly."
                ),
            )
        )


# ============================================================
# Current numerical validity
# ============================================================

def evaluate_current_scores(
    assessment: CurrentAssessment,
    policy: VerificationPolicy,
    decision: ValidityDecision,
) -> None:

    decision.current_compatibility = (
        assessment.context_compatibility
    )

    if assessment.historical_quality_still_applicable is not True:

        decision.add(
            "HISTORICAL_QUALITY_NOT_REESTABLISHED",
            "unknown",
            "Historical quality cannot be carried forward "
            "without a current applicability assessment",
        )

        return

    if (
        assessment.observation_integrity != "pass"
        or assessment.evidence_sufficiency != "pass"
        or assessment.certificate_current is not True
        or not assessment.certificate_history_resolved
        or not assessment.current_policy_resolved
    ):

        decision.add(
            "CURRENT_QUALITY_BASIS_UNRESOLVED",
            "unknown",
            "Current quality basis has not been established",
        )

        return

    if decision.protection_required:

        return

    if decision.review_due is not False:

        decision.add(
            "CURRENT_VALIDITY_REVIEW_REQUIRED",
            "unknown",
            "Current validity cannot be established "
            "without resolved review conditions",
        )

        return

    if assessment.material_context_drift is not False:

        decision.add(
            "CURRENT_VALIDITY_DRIFT_UNRESOLVED",
            "unknown",
            "Resolve contextual drift before carrying "
            "forward historical verification quality",
        )

        return

    if any(
        value != "pass"
        for value in (
            assessment.structural_integrity,
            assessment.mandatory_assumptions,
            assessment.required_dependencies,
        )
    ):

        return

    if (
        assessment.blocking_restriction is not False
        or assessment.critical_falsification is not False
        or assessment.material_critical_suspicion is not False
    ):

        return

    if decision.certificate.get(
        "decision", {}
    ).get("status") != "eligible":

        return

    if (
        decision.asset.get("review", {}).get(
            "review_required"
        ) is not False
        or decision.certificate.get("review", {}).get(
            "review_required"
        ) is not False
    ):

        return

    decision.current_validity = (
        calculate_current_validity(
            decision.historical_quality,
            decision.current_compatibility,
        )
    )

    if decision.current_validity is None:

        decision.add(
            "CURRENT_VALIDITY_UNRESOLVED",
            "unknown",
            "Required validity inputs are missing",
        )

        return

    decision.validity_difference = (
        calculate_validity_difference(
            decision.historical_validity,
            decision.current_validity,
        )
    )

    mode = decision.certificate.get(
        "evaluation_mode"
    )

    decision.validity_band = classify_validity(
        decision.current_validity,
        policy,
        evaluation_mode=mode,
    )

    if mode == "bootstrap":

        if decision.validity_band == (
            "bootstrap-review-required"
        ):

            decision.add(
                "BOOTSTRAP_VALIDITY_BELOW_THRESHOLD",
                "review",
                "Bootstrap evaluation requires reassessment",
            )

        decision.add(
            "BOOTSTRAP_NOT_STANDARD_VALIDITY",
            "info",
            "Bootstrap scores cannot establish "
            "normal reuse eligibility",
        )

        return

    if decision.validity_band == "review-required":

        decision.add(
            "CURRENT_VALIDITY_BELOW_THRESHOLD",
            "review",
            "Current numerical validity requires review",
        )

        decision.recommend(
            MetabolismRecommendation(
                priority_class="P1",

                operation="review_request",

                reason_code="CURRENT_VALIDITY_BELOW_THRESHOLD",

                reason=(
                    "Reassess the current context and "
                    "verification conditions."
                ),

                recommended_metabolic_status="stale",
            )
        )

    elif decision.validity_band == "deprecation-candidate":

        decision.add(
            "LOW_CURRENT_VALIDITY",
            "review",
            "Low validity warrants deprecation assessment",
        )

        decision.recommend(
            MetabolismRecommendation(
                priority_class="P1",

                operation="deprecation_assessment",

                reason_code="LOW_CURRENT_VALIDITY",

                reason=(
                    "Assess whether the reasoning asset "
                    "should be deprecated."
                ),

                recommended_validation_status="review",

                recommended_metabolic_status="deprecated",
            )
        )


# ============================================================
# Inactivity assessment
# ============================================================

def evaluate_inactivity(
    assessment: CurrentAssessment | None,
    decision: ValidityDecision,
) -> None:

    if assessment is None:

        decision.inactivity_due = None

        return

    if not assessment.usage_history_complete:

        decision.inactivity_due = None

        decision.add(
            "USAGE_HISTORY_INCOMPLETE",
            "info",
            "Inactivity cannot be determined from incomplete history",
        )

        return

    last_usage = assessment.last_qualified_usage_at

    if last_usage is None:

        decision.inactivity_due = None

        decision.add(
            "LAST_QUALIFIED_USAGE_UNRESOLVED",
            "info",
            "No qualified last-use timestamp is established",
        )

        return

    if not assessment.usage_history_refs:

        decision.inactivity_due = None

        decision.add(
            "USAGE_HISTORY_REFERENCES_MISSING",
            "info",
            "The declared usage timestamp lacks references",
        )

        return

    created_at = parse_datetime(
        decision.asset["created_at"]
    )

    if last_usage < created_at:

        decision.add(
            "USAGE_TIMESTAMP_BEFORE_CREATION",
            "unknown",
            "Usage history predates asset creation",
        )

        return

    decision.inactivity_deadline = add_calendar_years(
        last_usage,
        INACTIVITY_REVIEW_YEARS,
    )

    decision.inactivity_due = (
        decision.evaluated_at
        >= decision.inactivity_deadline
    )

    if not decision.inactivity_due:

        return

    state = decision.asset.get(
        "metabolic_status"
    )

    decision.add(
        "INACTIVITY_REVIEW_DUE",
        "info",
        "The asset has reached its inactivity review threshold",
    )

    if state in {
        "archived",
        "obsolete",
    }:

        return

    if state == "active":

        decision.recommend(
            MetabolismRecommendation(
                priority_class="P2",

                operation="dormancy_assessment",

                reason_code="LONG_TERM_INACTIVITY",

                reason=(
                    "Consider dormancy based on demand "
                    "and maintenance resources."
                ),

                recommended_metabolic_status="dormant",
            )
        )

    else:

        decision.recommend(
            MetabolismRecommendation(
                priority_class="P2",

                operation="archival_assessment",

                reason_code="LONG_TERM_INACTIVITY",

                reason=(
                    "Consider archival while preserving "
                    "reasoning content and historical records."
                ),

                recommended_metabolic_status="archived",
            )
        )


# ============================================================
# Recommendation prioritization
# ============================================================

def prioritize_recommendations(
    decision: ValidityDecision,
) -> None:

    if not decision.recommendations:
        return

    highest = min(
        PRIORITY_ORDER[item.priority_class]
        for item in decision.recommendations
    )

    original_count = len(
        decision.recommendations
    )

    decision.recommendations = [
        item
        for item in decision.recommendations
        if PRIORITY_ORDER[item.priority_class] == highest
    ]

    if len(decision.recommendations) < original_count:

        decision.add(
            "LOWER_PRIORITY_MAINTENANCE_DEFERRED",
            "info",
            "Lower-priority maintenance recommendations "
            "were deferred in favor of higher-priority processing",
        )


# ============================================================
# Main validity evaluation
# ============================================================

def evaluate_validity(
    asset: dict,
    certificate: dict,
    context_id: str,
    assessment: CurrentAssessment | None = None,
    evaluated_at: datetime | None = None,
    policy: VerificationPolicy = DEFAULT_POLICY,
    environment: str = "operational",
) -> ValidityDecision:

    evaluated_at = (
        evaluated_at
        if evaluated_at is not None
        else datetime.now(timezone.utc)
    )

    if evaluated_at.tzinfo is None:

        raise ValidityEvaluationError(
            "Evaluation timestamp requires timezone"
        )

    if environment not in {
        "operational",
        "simulation",
    }:

        raise ValidityEvaluationError(
            "Unsupported evaluation environment"
        )

    if (
        certificate.get("policy_id")
        != policy.policy_id
        or certificate.get("policy_version")
        != policy.policy_version
    ):

        raise ValidityEvaluationError(
            "Certificate/policy identity mismatch"
        )

    asset_errors = validate_reasoning_object(
        asset
    )

    certificate_errors = validate_certificate(
        certificate
    )

    if asset_errors or certificate_errors:

        raise ValidityEvaluationError(
            "; ".join(
                asset_errors + certificate_errors
            )
        )

    verify_identity(
        asset,
        certificate,
        context_id,
    )

    if (
        parse_datetime(certificate["issued_at"])
        > evaluated_at
    ):

        raise ValidityEvaluationError(
            "Certificate has not yet been issued "
            "at the requested time"
        )

    if (
        parse_datetime(asset["updated_at"])
        > evaluated_at
    ):

        raise ValidityEvaluationError(
            "Historical asset state replay is required"
        )

    decision = ValidityDecision(
        asset=asset,
        certificate=certificate,
        context_id=context_id,
        evaluated_at=evaluated_at,
        environment=environment,
    )

    evaluate_historical_scores(
        decision
    )

    evaluate_stored_state(
        decision
    )

    evaluate_review_deadline(
        decision
    )

    accepted = accept_current_assessment(
        assessment,
        decision,
    )

    current = (
        assessment
        if accepted
        else None
    )

    evaluate_criticality(
        current,
        decision,
    )

    if current is not None:

        evaluate_current_conditions(
            current,
            decision,
        )

        evaluate_current_scores(
            current,
            policy,
            decision,
        )

    evaluate_inactivity(
        current,
        decision,
    )

    prioritize_recommendations(
        decision
    )

    decision.add(
        "STATIC_VALIDITY_ASSESSMENT_ONLY",
        "info",
        "Current validity analysis does not authenticate "
        "the declared assessment",
    )

    decision.add(
        "OPERATIONAL_ADAPTER_REQUIRED",
        "unknown",
        "Operational validity requires authenticated "
        "observations and a consistent current state snapshot",
    )

    return decision


# ============================================================
# Human-readable output
# ============================================================

def print_decision(
    decision: ValidityDecision,
) -> None:

    data = decision.to_dict()

    print("=" * 64)
    print("RAS — CURRENT VALIDITY EVALUATOR")
    print(f"Version: {VERSION}")
    print("=" * 64)

    print(f"Record: {data['record_id']}")
    print(f"Context: {data['context_id']}")
    print(f"Certificate: {data['certificate_ref']}")
    print(f"Evaluation mode: {data['evaluation_mode']}")

    print()
    print("VALIDITY SCORES")
    print("-" * 64)

    for key, value in data["scores"].items():

        print(
            f"{key:<35}: "
            f"{'null' if value is None else value}"
        )

    print()
    print("TEMPORAL ASSESSMENT")
    print("-" * 64)

    print(
        f"Review age index: {data['review_age_index']}"
    )

    print(
        f"Review due: {data['review_due']}"
    )

    print(
        f"Inactivity due: {data['inactivity_due']}"
    )

    print()
    print("FINDINGS")
    print("-" * 64)

    for finding in decision.findings:

        print(
            f"[{finding.severity.upper()}] "
            f"{finding.code}"
        )

        print(
            f"  {finding.message}"
        )

    print()
    print("METABOLISM RECOMMENDATIONS")
    print("-" * 64)

    if not data["recommendations"]:

        print("No recommendation established.")

    for recommendation in data["recommendations"]:

        print(
            f"[{recommendation['priority_class']}] "
            f"{recommendation['operation']}"
        )

        print(
            f"  {recommendation['reason']}"
        )

    print()
    print(
        f"Declared conditions: "
        f"{data['declared_condition_status'].upper()}"
    )

    print(
        f"Effective decision: "
        f"{data['decision_status'].upper()}"
    )

    print("Operational authorization: FALSE")
    print("State mutation performed: FALSE")


# ============================================================
# Command-line interface
# ============================================================

def parse_arguments() -> argparse.Namespace:

    parser = argparse.ArgumentParser(
        description=(
            "Evaluate current RAS reasoning asset validity."
        )
    )

    parser.add_argument(
        "--asset",
        required=True,
        type=Path,
        help="Reasoning asset JSON file",
    )

    parser.add_argument(
        "--certificate",
        required=True,
        type=Path,
        help="Verification certificate JSON file",
    )

    parser.add_argument(
        "--context",
        required=True,
        dest="context_id",
    )

    parser.add_argument(
        "--assessment",
        type=Path,
        default=None,
        help="Optional declared current assessment JSON",
    )

    parser.add_argument(
        "--at",
        default=None,
        help="Fixed ISO-8601 evaluation timestamp",
    )

    parser.add_argument(
        "--environment",
        choices=(
            "operational",
            "simulation",
        ),
        default="operational",
    )

    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"RAS Validity Evaluator {VERSION}",
    )

    return parser.parse_args()


def main() -> int:

    args = parse_arguments()

    try:

        asset = load_validated_document(
            args.asset,
            "reasoning-object.schema.json",
        )

        certificate = load_validated_document(
            args.certificate,
            "verification-certificate.schema.json",
        )

        policy = resolve_policy(
            certificate
        )

        resolve_profiles(
            certificate
        )

        assessment = None

        if args.assessment is not None:

            assessment = CurrentAssessment.from_dict(
                load_json(args.assessment)
            )

        evaluated_at = (
            parse_datetime(args.at)
            if args.at is not None
            else datetime.now(timezone.utc)
        )

        decision = evaluate_validity(
            asset=asset,
            certificate=certificate,
            context_id=args.context_id,
            assessment=assessment,
            evaluated_at=evaluated_at,
            policy=policy,
            environment=args.environment,
        )

        if args.json_output:

            print(
                json.dumps(
                    decision.to_dict(),
                    ensure_ascii=False,
                    indent=2,
                    allow_nan=False,
                )
            )

        else:

            print_decision(decision)

        if decision.decision_status == "rejected":

            return 1

        if decision.decision_status == "deferred":

            return 2

        return 0

    except (
        ValidityEvaluationError,
        OSError,
        ValueError,
        TypeError,
        KeyError,
        ArithmeticError,
        OverflowError,
    ) as exc:

        print(
            f"[ERROR] {exc}",
            file=sys.stderr,
        )

        return 3

    except Exception as exc:

        # Includes schema and registry resolution errors.
        # Unexpected failures must never authorize reuse.

        print(
            f"[ERROR] Evaluation failed: {exc}",
            file=sys.stderr,
        )

        return 3


if __name__ == "__main__":

    sys.exit(main())
