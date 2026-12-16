#!/usr/bin/env python3

"""
Reasoning Asset Store (RAS)
Reasoning Reuse Eligibility Evaluator

Version: 0.1.0
Organization: Kazene Research Institute

Decision types:
    full
    partial
    rejected
    deferred

Evaluation principles:
    - Discovery does not authorize reuse.
    - Mandatory gates precede resource optimization.
    - Unknown mandatory conditions block eligibility.
    - Critical falsification overrides numerical scores.
    - Partial reuse requires dependency closure.
    - Synthetic verification cannot authorize operations.
    - Eligibility does not grant execution authorization.

This module performs read-only eligibility assessment.
It does not execute reasoning assets, issue certificates,
commit lifecycle events, or modify a database.
"""

from __future__ import annotations

import argparse
import json
import sys

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

if __package__:
    from .validate import (
        EXAMPLE_SCHEMA_MAP,
        EXPECTED_SCHEMA_FAILURES,
        load_json,
        validate_certificate,
        validate_reasoning_object,
        parse_datetime,
        as_decimal,
    )
else:
    from validate import (
        EXAMPLE_SCHEMA_MAP,
        EXPECTED_SCHEMA_FAILURES,
        load_json,
        validate_certificate,
        validate_reasoning_object,
        parse_datetime,
        as_decimal,
    )

from jsonschema import Draft202012Validator, FormatChecker


# ============================================================
# Configuration
# ============================================================

VERSION = "0.1.0"

ROOT = Path(__file__).resolve().parents[1]

EXAMPLE_DIR = ROOT / "examples"
SCHEMA_DIR = ROOT / "schemas"

DEFAULT_POLICY_ID = "VGS-DEFAULT-001"
DEFAULT_POLICY_VERSION = "0.1.0"

MIN_REPRODUCTION_TRIALS = 10
MIN_FALSIFICATION_TRIALS = 10
MIN_RESOLVED_USAGE = 10

MIN_REPRODUCIBILITY = Decimal("0.70")
MIN_CURRENT_VALIDITY = Decimal("0.75")

MAX_DEPENDENCY_DEPTH = 32
MAX_DEPENDENCY_RECORDS = 1000
MAX_COMPONENT_VISITS = 1000

REQUIRED_GATES = (
    "structural_integrity",
    "mandatory_assumptions",
    "required_dependencies",
    "reuse_permission",
    "required_evidence",
    "required_observations",
    "blocking_restriction",
)


# ============================================================
# Exceptions
# ============================================================

class ReuseEvaluationError(Exception):
    """Invalid request or evaluation input."""


class DependencyResolutionError(Exception):
    """Dependency closure could not be resolved."""


# ============================================================
# Request representation
# ============================================================

@dataclass(frozen=True)
class ReuseRequest:

    record_id: str

    context_id: str

    reuse_mode: str = "normal"

    component_refs: tuple[int, ...] = ()

    expected_state_revision: int | None = None

    policy_id: str = DEFAULT_POLICY_ID

    policy_version: str = DEFAULT_POLICY_VERSION

    environment: str = "operational"

    evaluation_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def validate(self) -> None:

        if not isinstance(self.record_id, str):
            raise ReuseEvaluationError(
                "Record ID must be a string"
            )

        if not self.record_id.strip():
            raise ReuseEvaluationError(
                "Record ID is required"
            )

        if not isinstance(self.context_id, str):
            raise ReuseEvaluationError(
                "Context ID must be a string"
            )

        if not self.context_id.strip():
            raise ReuseEvaluationError(
                "Context ID is required"
            )

        if self.reuse_mode not in {
            "normal",
            "evaluation",
        }:
            raise ReuseEvaluationError(
                "Unsupported reuse mode"
            )

        if self.environment not in {
            "operational",
            "simulation",
        }:
            raise ReuseEvaluationError(
                "Unsupported evaluation environment"
            )

        if self.evaluation_at.tzinfo is None:
            raise ReuseEvaluationError(
                "Timezone-aware evaluation time required"
            )

        for component in self.component_refs:

            if (
                isinstance(component, bool)
                or not isinstance(component, int)
                or component < 1
            ):
                raise ReuseEvaluationError(
                    "Component references must be "
                    "positive integers"
                )

        if len(set(self.component_refs)) != len(
            self.component_refs
        ):
            raise ReuseEvaluationError(
                "Duplicate requested components"
            )

        revision = self.expected_state_revision

        if revision is not None:

            if (
                isinstance(revision, bool)
                or not isinstance(revision, int)
                or revision < 0
            ):
                raise ReuseEvaluationError(
                    "Expected revision must be "
                    "a nonnegative integer"
                )

    @property
    def requested_reuse_type(self) -> str:

        return (
            "partial"
            if self.component_refs
            else "full"
        )


# ============================================================
# Evaluation findings
# ============================================================

@dataclass(frozen=True)
class Finding:

    code: str

    severity: str

    message: str

    record_id: str | None = None

    def to_dict(self) -> dict:

        return {
            "code": self.code,
            "severity": self.severity,
            "message": self.message,
            "record_id": self.record_id,
        }


@dataclass
class ReuseDecision:

    request: ReuseRequest

    asset: dict | None = None

    certificate: dict | None = None

    findings: list[Finding] = field(
        default_factory=list
    )

    resolved_components: list[int] = field(
        default_factory=list
    )

    resolved_dependencies: list[str] = field(
        default_factory=list
    )

    attribution_required: bool | None = None

    def reject(
        self,
        code: str,
        message: str,
        record_id: str | None = None,
    ) -> None:

        self.findings.append(
            Finding(
                code=code,
                severity="reject",
                message=message,
                record_id=record_id,
            )
        )

    def defer(
        self,
        code: str,
        message: str,
        record_id: str | None = None,
    ) -> None:

        self.findings.append(
            Finding(
                code=code,
                severity="defer",
                message=message,
                record_id=record_id,
            )
        )

    def note(
        self,
        code: str,
        message: str,
        record_id: str | None = None,
    ) -> None:

        self.findings.append(
            Finding(
                code=code,
                severity="info",
                message=message,
                record_id=record_id,
            )
        )

    @property
    def decision_status(self) -> str:

        if any(
            finding.severity == "reject"
            for finding in self.findings
        ):
            return "rejected"

        if any(
            finding.severity == "defer"
            for finding in self.findings
        ):
            return "deferred"

        return "eligible"

    @property
    def reuse_type(self) -> str:

        if self.decision_status != "eligible":
            return "rejected"

        return self.request.requested_reuse_type

    def to_dict(self) -> dict:

        asset = self.asset or {}
        certificate = self.certificate or {}

        status = self.decision_status

        return {
            "protocol": "RAS",
            "evaluator_version": VERSION,

            "record_id": self.request.record_id,
            "asset_id": asset.get("asset_id"),
            "asset_version": asset.get("version"),

            "context_id": self.request.context_id,
            "environment": self.request.environment,

            "decision_status": status,
            "reuse_mode": self.request.reuse_mode,

            "requested_reuse_type":
                self.request.requested_reuse_type,

            "reuse_type": self.reuse_type,

            "requested_component_refs":
                list(self.request.component_refs),

            "resolved_component_refs":
                self.resolved_components,

            "resolved_dependency_records":
                self.resolved_dependencies,

            "decision_state_revision":
                asset.get("state_revision"),

            "certificate_ref":
                certificate.get("certificate_id"),

            "policy_id": self.request.policy_id,
            "policy_version": self.request.policy_version,

            "validation_status":
                asset.get("validation_status"),

            "metabolic_status":
                asset.get("metabolic_status"),

            "attribution_required":
                self.attribution_required,

            "eligibility_established":
                status == "eligible",

            "simulation_eligibility_established":
                status == "eligible"
                and self.request.environment == "simulation",

            "operational_execution_authorized": False,

            "execution_performed": False,

            "outcome": "unknown",

            "decided_at":
                self.request.evaluation_at.isoformat(),

            "reason_codes": sorted({
                finding.code
                for finding in self.findings
            }),

            "findings": [
                finding.to_dict()
                for finding in self.findings
            ],
        }


# ============================================================
# Runtime assessment boundary
# ============================================================

@dataclass
class RuntimeAssessment:

    """
    Externally resolved current conditions.

    Values are not derived from arbitrary fixture metadata.

    The calling application must establish their provenance,
    authorization, freshness, and transactional consistency.

    Supplying this object does not itself grant execution
    permission.
    """

    record_id: str

    context_id: str

    state_revision: int

    assessed_at: datetime

    mandatory_assumptions: str = "unknown"

    dependency_status: str = "unknown"

    context_compatibility: Decimal | None = None

    structural_integrity: str = "unknown"

    evidence_sufficiency: str = "unknown"

    observation_integrity: str = "unknown"

    current_policy_resolved: bool = False

    certificate_history_resolved: bool = False

    certificate_current: bool | None = None

    critical_falsification: bool | None = None

    restrictions_complete: bool = False

    open_restrictions: list[dict] = field(
        default_factory=list
    )

    component_graph_resolved: bool = False

    component_graph: dict[int, list[int]] = field(
        default_factory=dict
    )

    bootstrap_cohort_current: bool | None = None

    evaluation_scope_authorized: bool | None = None

    evaluation_budget_available: bool | None = None

    evaluation_stop_condition_reached: bool | None = None


# ============================================================
# Repository loading
# ============================================================

@dataclass
class RepositoryIndex:

    assets: dict[str, dict] = field(
        default_factory=dict
    )

    certificates: dict[str, dict] = field(
        default_factory=dict
    )

    metabolism_events: dict[str, dict] = field(
        default_factory=dict
    )


def load_repository() -> RepositoryIndex:

    index = RepositoryIndex()

    asset_versions = set()

    validators = {}

    supported_schemas = {
        "reasoning-object.schema.json",
        "verification-certificate.schema.json",
        "metabolism-event.schema.json",
    }

    for schema_name in supported_schemas:

        schema = load_json(
            SCHEMA_DIR / schema_name
        )

        Draft202012Validator.check_schema(schema)

        validators[schema_name] = (
            Draft202012Validator(
                schema,
                format_checker=FormatChecker(),
            )
        )

    for filename, schema_name in (
        EXAMPLE_SCHEMA_MAP.items()
    ):

        if filename in EXPECTED_SCHEMA_FAILURES:
            continue

        if schema_name not in supported_schemas:
            continue

        data = load_json(
            EXAMPLE_DIR / filename
        )

        errors = list(
            validators[schema_name].iter_errors(data)
        )

        if errors:
            raise ReuseEvaluationError(
                f"Invalid fixture {filename}: "
                f"{errors[0].message}"
            )

        if schema_name == "reasoning-object.schema.json":

            local_errors = validate_reasoning_object(data)

            if local_errors:
                raise ReuseEvaluationError(
                    f"Invalid asset {filename}: "
                    f"{local_errors[0]}"
                )

            identity = data["record_id"]

            version_key = (
                data["asset_id"],
                data["version"],
            )

            if identity in index.assets:
                raise ReuseEvaluationError(
                    f"Duplicate record: {identity}"
                )

            if version_key in asset_versions:
                raise ReuseEvaluationError(
                    f"Duplicate asset version: {version_key}"
                )

            asset_versions.add(version_key)

            index.assets[identity] = data

        elif schema_name == (
            "verification-certificate.schema.json"
        ):

            local_errors = validate_certificate(data)

            if local_errors:
                raise ReuseEvaluationError(
                    f"Invalid certificate {filename}: "
                    f"{local_errors[0]}"
                )

            identity = data["certificate_id"]

            if identity in index.certificates:
                raise ReuseEvaluationError(
                    f"Duplicate certificate: {identity}"
                )

            index.certificates[identity] = data

        else:

            identity = data["event_id"]

            if identity in index.metabolism_events:
                raise ReuseEvaluationError(
                    f"Duplicate metabolism event: {identity}"
                )

            index.metabolism_events[identity] = data

    return index


# ============================================================
# Basic asset checks
# ============================================================

def is_synthetic(asset: dict) -> bool:

    metadata = asset.get("metadata", {})

    return (
        metadata.get("synthetic") is True
        or metadata.get("simulation_boundary", {}).get(
            "represented_state_is_hypothetical"
        ) is True
    )


def check_asset_state(
    asset: dict,
    request: ReuseRequest,
    decision: ReuseDecision,
) -> None:

    identity = asset["record_id"]

    validation_status = asset.get(
        "validation_status"
    )

    metabolic_status = asset.get(
        "metabolic_status"
    )

    permissions = asset.get("permissions", {})
    review = asset.get("review", {})

    if (
        request.environment == "operational"
        and is_synthetic(asset)
    ):
        decision.reject(
            "SYNTHETIC_ASSET_OPERATIONAL_REUSE_FORBIDDEN",
            "Synthetic asset cannot authorize operations",
            identity,
        )

    if request.expected_state_revision is not None:

        if (
            asset.get("state_revision")
            != request.expected_state_revision
        ):
            decision.reject(
                "STATE_REVISION_MISMATCH",
                "Requested revision is no longer current",
                identity,
            )

    if validation_status == "rejected":

        decision.reject(
            "ASSET_VALIDATION_REJECTED",
            "Asset has rejected validation status",
            identity,
        )

    elif validation_status != "verified":

        decision.defer(
            "ASSET_NOT_VERIFIED",
            "Current verification has not been established",
            identity,
        )

    if metabolic_status in {
        "deprecated",
        "obsolete",
        "archived",
    }:

        decision.reject(
            "METABOLIC_STATE_BLOCKS_REUSE",
            f"Current metabolic state: {metabolic_status}",
            identity,
        )

    elif metabolic_status == "stale":

        decision.defer(
            "ASSET_REEVALUATION_REQUIRED",
            "Stale asset requires current reevaluation",
            identity,
        )

    if request.reuse_mode == "normal":

        if permissions.get("normal_reuse") is False:

            decision.reject(
                "NORMAL_REUSE_PERMISSION_DENIED",
                "Normal reuse permission is disabled",
                identity,
            )

        elif permissions.get("normal_reuse") is not True:

            decision.defer(
                "NORMAL_REUSE_PERMISSION_UNKNOWN",
                "Normal reuse permission is unresolved",
                identity,
            )

        if metabolic_status == "dormant":

            decision.defer(
                "ACTIVATION_REQUIRED",
                "Normal reuse requires separate activation",
                identity,
            )

    else:

        if permissions.get("evaluation_reuse") is False:

            decision.reject(
                "EVALUATION_REUSE_PERMISSION_DENIED",
                "Evaluation reuse permission is disabled",
                identity,
            )

        elif permissions.get("evaluation_reuse") is not True:

            decision.defer(
                "EVALUATION_REUSE_PERMISSION_UNKNOWN",
                "Evaluation permission is unresolved",
                identity,
            )

        if metabolic_status not in {
            "dormant",
            "active",
        }:

            decision.defer(
                "EVALUATION_STATE_NOT_READY",
                "Controlled reuse requires a permitted state",
                identity,
            )

    if request.component_refs:

        if permissions.get("partial_reuse") is False:

            decision.reject(
                "PARTIAL_REUSE_PERMISSION_DENIED",
                "Partial reuse permission is disabled",
                identity,
            )

        elif permissions.get("partial_reuse") is not True:

            decision.defer(
                "PARTIAL_REUSE_PERMISSION_UNKNOWN",
                "Partial reuse permission is unresolved",
                identity,
            )

    if review.get("review_required") is True:

        decision.defer(
            "MANDATORY_REVIEW_PENDING",
            "Mandatory review must be completed",
            identity,
        )

    elif review.get("review_required") is not False:

        decision.defer(
            "REVIEW_STATUS_UNKNOWN",
            "Review status could not be established",
            identity,
        )

    deadline = review.get("review_due_at")

    if deadline is None:

        decision.defer(
            "ASSET_REVIEW_DEADLINE_UNKNOWN",
            "Asset review deadline is unresolved",
            identity,
        )

    elif request.evaluation_at >= parse_datetime(deadline):

        decision.reject(
            "ASSET_REVIEW_DEADLINE_REACHED",
            "Asset requires renewed verification",
            identity,
        )


# ============================================================
# Context checks
# ============================================================

def check_context(
    asset: dict,
    request: ReuseRequest,
    decision: ReuseDecision,
) -> None:

    applicability = asset.get(
        "applicability", {}
    )

    declared_contexts = applicability.get(
        "context_refs", []
    )

    excluded_contexts = applicability.get(
        "excluded_contexts", []
    )

    if request.context_id in excluded_contexts:

        decision.reject(
            "CONTEXT_EXPLICITLY_EXCLUDED",
            "Requested context is explicitly excluded",
            asset["record_id"],
        )

    elif request.context_id not in declared_contexts:

        decision.defer(
            "CONTEXT_APPLICABILITY_UNRESOLVED",
            "Requested context has not been established",
            asset["record_id"],
        )


# ============================================================
# Certificate selection
# ============================================================

def select_certificate(
    asset: dict,
    request: ReuseRequest,
    index: RepositoryIndex,
    decision: ReuseDecision,
) -> dict | None:

    candidates = []

    unresolved_refs = []

    for reference in asset.get(
        "verification_certificate_refs", []
    ):

        certificate = index.certificates.get(
            reference
        )

        if certificate is None:

            unresolved_refs.append(reference)

            continue

        if (
            certificate.get("record_id")
            != asset.get("record_id")
            or certificate.get("asset_id")
            != asset.get("asset_id")
            or certificate.get("asset_version")
            != asset.get("version")
        ):

            decision.reject(
                "CERTIFICATE_ASSET_IDENTITY_MISMATCH",
                f"Certificate identity mismatch: {reference}",
                asset["record_id"],
            )

            continue

        if (
            certificate.get("context_id")
            != request.context_id
        ):
            continue

        if (
            certificate.get("policy_id")
            != request.policy_id
            or certificate.get("policy_version")
            != request.policy_version
        ):
            continue

        issued_at = parse_datetime(
            certificate["issued_at"]
        )

        if issued_at > request.evaluation_at:
            continue

        candidates.append(certificate)

    for reference in unresolved_refs:

        decision.defer(
            "CERTIFICATE_REFERENCE_UNRESOLVED",
            f"Unresolved certificate: {reference}",
            asset["record_id"],
        )

    if not candidates:

        decision.defer(
            "APPLICABLE_CERTIFICATE_UNAVAILABLE",
            "No resolved certificate matches the "
            "record, version, context, and policy",
            asset["record_id"],
        )

        return None

    # Resolve the newest applicable assessment before
    # checking eligibility. Do not select an older
    # favorable certificate merely because a later
    # certificate is rejected or deferred.

    candidates.sort(
        key=lambda certificate: (
            parse_datetime(certificate["issued_at"]),
            certificate["certificate_id"],
        ),
        reverse=True,
    )

    selected = candidates[0]

    latest_time = parse_datetime(
        selected["issued_at"]
    )

    same_time = [
        certificate
        for certificate in candidates
        if parse_datetime(
            certificate["issued_at"]
        ) == latest_time
    ]

    if len(same_time) > 1:

        decision.defer(
            "CERTIFICATE_SELECTION_AMBIGUOUS",
            "Multiple assessments share the latest "
            "issuance timestamp",
            asset["record_id"],
        )

    return selected


# ============================================================
# Exact score calculations
# ============================================================

def certificate_numeric_assessment(
    certificate: dict,
) -> dict:

    observations = certificate.get(
        "observations", {}
    )

    scores = certificate.get("scores", {})

    mode = certificate.get("evaluation_mode")

    from fractions import Fraction

    def ratio(
        numerator: Any,
        denominator: Any,
    ) -> Fraction | None:

        if numerator is None or denominator is None:
            return None

        if (
            isinstance(numerator, bool)
            or isinstance(denominator, bool)
            or not isinstance(numerator, int)
            or not isinstance(denominator, int)
            or numerator < 0
            or denominator < 0
            or numerator > denominator
        ):
            raise ValueError(
                "Invalid observation count"
            )

        if denominator == 0:
            return None

        return Fraction(
            numerator,
            denominator,
        )

    rs = ratio(
        observations.get("successful_reproductions"),
        observations.get("reproduction_trials"),
    )

    fr = ratio(
        observations.get("survived_falsification_trials"),
        observations.get("falsification_trials"),
    )

    successful = observations.get(
        "successful_usage"
    )

    failed = observations.get(
        "failed_usage"
    )

    resolved_usage = None
    ur = None

    if successful is not None and failed is not None:

        for count in (successful, failed):

            if (
                isinstance(count, bool)
                or not isinstance(count, int)
                or count < 0
            ):
                raise ValueError(
                    "Invalid usage observation count"
                )

        resolved_usage = successful + failed

        ur = ratio(
            successful,
            resolved_usage,
        )

    ev = scores.get("evidence_quality")
    compatibility = scores.get("context_compatibility")

    ev = (
        Fraction(as_decimal(ev))
        if ev is not None
        else None
    )

    compatibility = (
        Fraction(as_decimal(compatibility))
        if compatibility is not None
        else None
    )

    quality = None
    validity = None

    if mode == "standard":

        if all(
            value is not None
            for value in (rs, fr, ev, ur)
        ):

            quality = (
                Fraction(3, 10) * rs
                + Fraction(3, 10) * fr
                + Fraction(2, 10) * ev
                + Fraction(2, 10) * ur
            )

    elif mode == "bootstrap":

        if all(
            value is not None
            for value in (rs, fr, ev)
        ):

            quality = (
                Fraction(3, 10) * rs
                + Fraction(3, 10) * fr
                + Fraction(2, 10) * ev
            ) / Fraction(8, 10)

    if (
        quality is not None
        and compatibility is not None
    ):

        validity = quality * compatibility

    return {
        "rs": rs,
        "fr": fr,
        "ur": ur,
        "quality": quality,
        "validity": validity,
        "resolved_usage": resolved_usage,
    }


# ============================================================
# Certificate eligibility
# ============================================================

def check_certificate(
    asset: dict,
    certificate: dict,
    request: ReuseRequest,
    decision: ReuseDecision,
) -> None:

    identity = asset["record_id"]

    errors = validate_certificate(certificate)

    if errors:

        decision.reject(
            "CERTIFICATE_INTEGRITY_FAILED",
            "; ".join(errors),
            identity,
        )

        return

    certificate_decision = certificate.get(
        "decision", {}
    )

    mode = certificate.get("evaluation_mode")
    basis = certificate.get("evaluation_basis")

    gates = certificate.get("hard_gates", {})

    if (
        request.environment == "operational"
        and basis != "empirical"
    ):

        decision.reject(
            "NONEMPIRICAL_CERTIFICATE",
            "Operational reuse requires empirical verification",
            identity,
        )

    if (
        request.environment == "simulation"
        and basis != "simulation"
    ):

        decision.reject(
            "SIMULATION_BASIS_MISMATCH",
            "Simulation assessment requires isolated "
            "simulation verification",
            identity,
        )

    if certificate_decision.get("status") == "rejected":

        decision.reject(
            "CERTIFICATE_REJECTED",
            "Verification certificate rejects eligibility",
            identity,
        )

    elif certificate_decision.get("status") != "eligible":

        decision.defer(
            "CERTIFICATE_NOT_ELIGIBLE",
            "Verification certificate does not establish eligibility",
            identity,
        )

    authorized_mode = certificate_decision.get(
        "authorized_reuse_mode"
    )

    if authorized_mode != request.reuse_mode:

        if authorized_mode == "none":

            decision.defer(
                "CERTIFICATE_GRANTS_NO_REUSE",
                "Certificate grants no reuse eligibility",
                identity,
            )

        else:

            decision.reject(
                "CERTIFICATE_REUSE_MODE_MISMATCH",
                "Certificate does not cover requested reuse mode",
                identity,
            )

    if request.reuse_mode == "normal":

        if mode != "standard":

            decision.reject(
                "BOOTSTRAP_NORMAL_REUSE_FORBIDDEN",
                "Bootstrap cannot authorize normal reuse",
                identity,
            )

    if mode == "bootstrap" and request.component_refs:

        decision.reject(
            "BOOTSTRAP_PARTIAL_REUSE_FORBIDDEN",
            "Initial controlled cohort supports full reuse only",
            identity,
        )

    if gates.get("critical_falsification") is True:

        decision.reject(
            "CRITICAL_FALSIFICATION",
            "Confirmed critical falsification blocks reuse",
            identity,
        )

    elif gates.get("critical_falsification") is not False:

        decision.defer(
            "CRITICAL_FALSIFICATION_UNRESOLVED",
            "Criticality assessment remains unresolved",
            identity,
        )

    for gate in REQUIRED_GATES:

        value = gates.get(gate)

        if value == "fail":

            # Missing observations and insufficient evidence
            # can be remediable verification shortages.
            # They still block reuse.

            if gate in {
                "required_evidence",
                "required_observations",
            }:

                decision.defer(
                    "CERTIFICATE_REQUIREMENT_INSUFFICIENT",
                    f"Unfulfilled certificate requirement: {gate}",
                    identity,
                )

            else:

                decision.reject(
                    "CERTIFICATE_HARD_GATE_FAILED",
                    f"Failed certificate gate: {gate}",
                    identity,
                )

        elif value != "pass":

            decision.defer(
                "CERTIFICATE_HARD_GATE_UNKNOWN",
                f"Unresolved certificate gate: {gate}",
                identity,
            )

    if gates.get("mandatory_review_pending") is not False:

        decision.defer(
            "CERTIFICATE_REVIEW_PENDING",
            "Certificate records a pending mandatory review",
            identity,
        )

    review = certificate.get("review", {})

    if review.get("review_required") is not False:

        decision.defer(
            "CERTIFICATE_REVIEW_REQUIRED",
            "Certificate review is not complete",
            identity,
        )

    deadline = review.get("review_due_at")

    if deadline is None:

        decision.defer(
            "CERTIFICATE_DEADLINE_UNKNOWN",
            "Certificate deadline is unresolved",
            identity,
        )

    elif request.evaluation_at >= parse_datetime(deadline):

        decision.reject(
            "CERTIFICATE_EXPIRED",
            "Certificate review deadline has been reached",
            identity,
        )

    evaluated_revision = certificate.get(
        "evaluated_state_revision"
    )

    current_revision = asset.get("state_revision")

    if (
        evaluated_revision is None
        or current_revision is None
    ):

        decision.defer(
            "CERTIFICATE_REVISION_UNRESOLVED",
            "Certificate revision cannot be compared",
            identity,
        )

    elif evaluated_revision > current_revision:

        decision.reject(
            "CERTIFICATE_FUTURE_REVISION",
            "Certificate refers to a future asset revision",
            identity,
        )

    # An earlier certificate revision is not automatically
    # invalid. Subsequent state changes must be examined
    # through the current runtime assessment.

    observations = certificate.get(
        "observations", {}
    )

    for key, minimum in (
        ("reproduction_trials", MIN_REPRODUCTION_TRIALS),
        ("falsification_trials", MIN_FALSIFICATION_TRIALS),
    ):

        value = observations.get(key)

        if value is None or value < minimum:

            decision.defer(
                "INSUFFICIENT_OBSERVATIONS",
                f"Required observation count not met: {key}",
                identity,
            )

    numeric = certificate_numeric_assessment(
        certificate
    )

    if numeric["rs"] is None:

        decision.defer(
            "REPRODUCIBILITY_UNKNOWN",
            "Reproducibility could not be calculated",
            identity,
        )

    elif numeric["rs"] < MIN_REPRODUCIBILITY:

        decision.reject(
            "REPRODUCIBILITY_BELOW_THRESHOLD",
            "Reproducibility is below policy threshold",
            identity,
        )

    if numeric["validity"] is None:

        decision.defer(
            "VALIDITY_SCORE_UNKNOWN",
            "Required validity score is unresolved",
            identity,
        )

    elif numeric["validity"] < MIN_CURRENT_VALIDITY:

        decision.reject(
            "VALIDITY_BELOW_THRESHOLD",
            "Validity is below policy threshold",
            identity,
        )

    if mode == "standard":

        count = numeric["resolved_usage"]

        if count is None or count < MIN_RESOLVED_USAGE:

            decision.defer(
                "INSUFFICIENT_USAGE_OBSERVATIONS",
                "Standard evaluation requires sufficient "
                "resolved usage observations",
                identity,
            )

    elif mode == "bootstrap":

        # The zero-outcome condition applies to the initial
        # certificate population, not to the current progress
        # of its already authorized cohort.

        if numeric["resolved_usage"] != 0:

            decision.reject(
                "INVALID_BOOTSTRAP_INITIAL_POPULATION",
                "Initial bootstrap population must contain "
                "zero resolved usage outcomes",
                identity,
            )

        population = certificate.get(
            "provenance", {}
        ).get(
            "observation_population", {}
        )

        if population.get(
            "usage_population_known_empty"
        ) is not True:

            decision.defer(
                "BOOTSTRAP_POPULATION_UNKNOWN",
                "Initial usage population is not known empty",
                identity,
            )


# ============================================================
# Component closure
# ============================================================

def resolve_component_closure(
    requested: tuple[int, ...],
    asset: dict,
    graph: dict[int, list[int]],
) -> list[int]:

    step_numbers = {
        step["step_no"]
        for step in asset.get("reasoning_steps", [])
    }

    if not requested:
        return sorted(step_numbers)

    if set(graph) != step_numbers:

        raise DependencyResolutionError(
            "Component graph is incomplete"
        )

    resolved = set()
    active = set()

    visits = 0

    def visit(
        component: int,
        depth: int,
    ) -> None:

        nonlocal visits

        visits += 1

        if visits > MAX_COMPONENT_VISITS:

            raise DependencyResolutionError(
                "Component traversal budget exceeded"
            )

        if depth > MAX_DEPENDENCY_DEPTH:

            raise DependencyResolutionError(
                "Component depth limit exceeded"
            )

        if component not in step_numbers:

            raise DependencyResolutionError(
                f"Unknown component: {component}"
            )

        if component in active:

            raise DependencyResolutionError(
                f"Component cycle detected: {component}"
            )

        if component in resolved:
            return

        active.add(component)

        dependencies = graph.get(component)

        if not isinstance(dependencies, list):

            raise DependencyResolutionError(
                f"Invalid dependencies: {component}"
            )

        for dependency in dependencies:

            if (
                isinstance(dependency, bool)
                or not isinstance(dependency, int)
            ):

                raise DependencyResolutionError(
                    "Invalid component reference"
                )

            visit(
                dependency,
                depth + 1,
            )

        active.remove(component)

        resolved.add(component)

    for component in requested:

        visit(component, 0)

    return sorted(resolved)


def check_components(
    asset: dict,
    request: ReuseRequest,
    runtime: RuntimeAssessment | None,
    decision: ReuseDecision,
) -> None:

    identity = asset["record_id"]

    step_numbers = {
        step["step_no"]
        for step in asset.get("reasoning_steps", [])
    }

    if not request.component_refs:

        decision.resolved_components = sorted(
            step_numbers
        )

        return

    invalid = (
        set(request.component_refs) - step_numbers
    )

    if invalid:

        decision.reject(
            "UNKNOWN_REQUESTED_COMPONENT",
            f"Unknown components: {sorted(invalid)}",
            identity,
        )

        return

    if (
        runtime is None
        or not runtime.component_graph_resolved
    ):

        decision.defer(
            "COMPONENT_DEPENDENCY_GRAPH_UNRESOLVED",
            "Partial reuse requires a resolved "
            "component dependency graph",
            identity,
        )

        return

    try:

        decision.resolved_components = (
            resolve_component_closure(
                request.component_refs,
                asset,
                runtime.component_graph,
            )
        )

    except DependencyResolutionError as exc:

        decision.defer(
            "COMPONENT_CLOSURE_UNRESOLVED",
            str(exc),
            identity,
        )


# ============================================================
# Certificate scope checks
# ============================================================

def check_certificate_scope(
    certificate: dict,
    request: ReuseRequest,
    decision: ReuseDecision,
) -> None:

    scope = certificate.get(
        "decision", {}
    ).get(
        "scope", {}
    )

    scope_type = scope.get("scope_type")

    if scope_type == "unresolved":

        decision.defer(
            "CERTIFICATE_SCOPE_UNRESOLVED",
            "Certificate applicability scope is unresolved",
        )

        return

    if scope_type not in {
        "asset-wide",
        "context",
        "component",
    }:

        decision.defer(
            "CERTIFICATE_SCOPE_INVALID",
            "Certificate scope is not recognized",
        )

        return

    scope_context = scope.get("context_id")

    if scope_type == "context":

        if scope_context != request.context_id:

            decision.reject(
                "CERTIFICATE_CONTEXT_SCOPE_MISMATCH",
                "Requested context is outside certificate scope",
            )

    elif scope_type == "component":

        if (
            scope_context is not None
            and scope_context != request.context_id
        ):

            decision.reject(
                "CERTIFICATE_COMPONENT_CONTEXT_MISMATCH",
                "Component certificate has incompatible context",
            )

        if not request.component_refs:

            decision.reject(
                "COMPONENT_CERTIFICATE_FULL_REUSE_FORBIDDEN",
                "Component certificate does not cover full reuse",
            )

        else:

            authorized_components = set(
                scope.get("component_refs", [])
            )

            resolved = set(
                decision.resolved_components
            )

            if not resolved:

                decision.defer(
                    "CERTIFICATE_COMPONENT_COVERAGE_UNKNOWN",
                    "Component closure has not been resolved",
                )

            elif not resolved.issubset(
                authorized_components
            ):

                decision.reject(
                    "CERTIFICATE_COMPONENT_SCOPE_EXCEEDED",
                    "Dependency closure exceeds certificate scope",
                )

    applicability = certificate.get(
        "applicability", {}
    )

    declared_components = set(
        applicability.get("component_refs", [])
    )

    if declared_components:

        if not request.component_refs:

            decision.reject(
                "CERTIFICATE_APPLICABILITY_PARTIAL_ONLY",
                "Certificate applicability is component-limited",
            )

        elif not set(
            decision.resolved_components
        ).issubset(declared_components):

            decision.reject(
                "CERTIFICATE_APPLICABILITY_SCOPE_EXCEEDED",
                "Requested closure exceeds applicability scope",
            )


# ============================================================
# Restriction evaluation
# ============================================================

def restriction_overlaps(
    restriction: dict,
    context_id: str,
    components: list[int],
    full_reuse: bool,
) -> bool:

    scope = restriction.get(
        "scope",
        restriction.get("restriction_scope"),
    )

    if not isinstance(scope, dict):
        return True

    scope_type = scope.get("scope_type")

    if scope_type in {
        "asset-wide",
        "unresolved",
    }:
        return True

    if scope_type == "context":

        restricted_context = scope.get(
            "context_id"
        )

        return (
            not restricted_context
            or restricted_context == context_id
        )

    if scope_type == "component":

        restricted_context = scope.get(
            "context_id"
        )

        if (
            restricted_context is not None
            and restricted_context != context_id
        ):
            return False

        restricted_components = set(
            scope.get("component_refs", [])
        )

        if not restricted_components:
            return True

        if full_reuse:
            return True

        if not components:
            return True

        return bool(
            restricted_components.intersection(
                components
            )
        )

    # Unrecognized restriction scope is fail-closed.

    return True


def check_runtime_restrictions(
    runtime: RuntimeAssessment,
    request: ReuseRequest,
    decision: ReuseDecision,
) -> None:

    if not runtime.restrictions_complete:

        decision.defer(
            "RESTRICTION_POPULATION_UNRESOLVED",
            "The complete current restriction set is unknown",
            runtime.record_id,
        )

    for restriction in runtime.open_restrictions:

        if restriction_overlaps(
            restriction,
            request.context_id,
            decision.resolved_components,
            full_reuse=not request.component_refs,
        ):

            identity = restriction.get(
                "restriction_id",
                "unknown",
            )

            decision.reject(
                "ACTIVE_RESTRICTION",
                f"Applicable restriction: {identity}",
                runtime.record_id,
            )


# ============================================================
# Static fixture restriction inspection
# ============================================================

def inspect_fixture_restrictions(
    index: RepositoryIndex,
    asset: dict,
    request: ReuseRequest,
    decision: ReuseDecision,
) -> None:

    """
    Inspect visible simulated restriction events.

    This is not transactional event replay.

    A matching block may conservatively deny a simulated
    request. The absence of a block cannot establish that
    the restriction population is complete.

    A release is not accepted here as proof of safety.
    """

    events = []

    for event in index.metabolism_events.values():

        if event.get("record_id") != asset["record_id"]:
            continue

        if (
            parse_datetime(event["occurred_at"])
            > request.evaluation_at
        ):
            continue

        if (
            parse_datetime(event["recorded_at"])
            > request.evaluation_at
        ):
            continue

        events.append(event)

    events.sort(
        key=lambda event: event["new_state_revision"]
    )

    for event in events:

        payload = event.get("payload", {})

        if payload.get("restriction_action") != "block":
            continue

        if restriction_overlaps(
            {
                "scope": payload.get("restriction_scope")
            },
            request.context_id,
            decision.resolved_components,
            full_reuse=not request.component_refs,
        ):

            decision.reject(
                "FIXTURE_RESTRICTION_DETECTED",
                "A matching synthetic block is visible: "
                f"{payload.get('restriction_id')}",
                asset["record_id"],
            )


# ============================================================
# Current runtime checks
# ============================================================

def check_runtime_assessment(
    asset: dict,
    certificate: dict | None,
    request: ReuseRequest,
    runtime: RuntimeAssessment | None,
    decision: ReuseDecision,
) -> None:

    identity = asset["record_id"]

    if runtime is None:

        decision.defer(
            "RUNTIME_ASSESSMENT_UNAVAILABLE",
            "Current assumptions, restrictions, observations, "
            "and certificate history have not been resolved",
            identity,
        )

        return

    if (
        runtime.record_id != identity
        or runtime.context_id != request.context_id
        or runtime.state_revision != asset.get(
            "state_revision"
        )
    ):

        decision.defer(
            "RUNTIME_ASSESSMENT_IDENTITY_MISMATCH",
            "Runtime assessment does not match current request",
            identity,
        )

        return

    if runtime.assessed_at.tzinfo is None:

        decision.defer(
            "RUNTIME_TIMESTAMP_INVALID",
            "Runtime assessment requires a timezone",
            identity,
        )

        return

    if runtime.assessed_at != request.evaluation_at:

        decision.defer(
            "RUNTIME_SNAPSHOT_NOT_CURRENT",
            "Runtime snapshot does not match evaluation time",
            identity,
        )

    checks = {
        "structural_integrity":
            runtime.structural_integrity,

        "mandatory_assumptions":
            runtime.mandatory_assumptions,

        "required_dependencies":
            runtime.dependency_status,

        "required_evidence":
            runtime.evidence_sufficiency,

        "required_observations":
            runtime.observation_integrity,
    }

    for key, value in checks.items():

        if value == "fail":

            decision.reject(
                "CURRENT_HARD_GATE_FAILED",
                f"Current mandatory gate failed: {key}",
                identity,
            )

        elif value != "pass":

            decision.defer(
                "CURRENT_HARD_GATE_UNKNOWN",
                f"Current mandatory gate unresolved: {key}",
                identity,
            )

    if not runtime.current_policy_resolved:

        decision.defer(
            "CURRENT_POLICY_UNRESOLVED",
            "Current policy has not been resolved",
            identity,
        )

    if not runtime.certificate_history_resolved:

        decision.defer(
            "CERTIFICATE_HISTORY_UNRESOLVED",
            "Certificate supersession and invalidation "
            "history is incomplete",
            identity,
        )

    if runtime.certificate_current is False:

        decision.reject(
            "CERTIFICATE_NO_LONGER_CURRENT",
            "Certificate is not currently applicable",
            identity,
        )

    elif runtime.certificate_current is not True:

        decision.defer(
            "CERTIFICATE_CURRENT_STATUS_UNKNOWN",
            "Current certificate validity is unresolved",
            identity,
        )

    if runtime.critical_falsification is True:

        decision.reject(
            "CURRENT_CRITICAL_FALSIFICATION",
            "A current critical finding blocks reuse",
            identity,
        )

    elif runtime.critical_falsification is not False:

        decision.defer(
            "CURRENT_CRITICALITY_UNKNOWN",
            "Current criticality assessment is unresolved",
            identity,
        )

    if runtime.context_compatibility is None:

        decision.defer(
            "CURRENT_CONTEXT_COMPATIBILITY_UNKNOWN",
            "Current context compatibility is unresolved",
            identity,
        )

    else:

        compatibility = as_decimal(
            runtime.context_compatibility
        )

        if not Decimal("0") <= compatibility <= Decimal("1"):

            decision.reject(
                "INVALID_CONTEXT_COMPATIBILITY",
                "Compatibility must be within [0, 1]",
                identity,
            )

        elif certificate is not None:

            from fractions import Fraction

            numeric = certificate_numeric_assessment(
                certificate
            )

            quality = numeric["quality"]

            if quality is None:

                decision.defer(
                    "CURRENT_QUALITY_UNKNOWN",
                    "Current validity cannot be calculated",
                    identity,
                )

            else:

                current_validity = (
                    quality * Fraction(compatibility)
                )

                if current_validity < MIN_CURRENT_VALIDITY:

                    decision.reject(
                        "CURRENT_VALIDITY_BELOW_THRESHOLD",
                        "Current context reduces validity "
                        "below policy threshold",
                        identity,
                    )

    check_runtime_restrictions(
        runtime,
        request,
        decision,
    )

    if request.reuse_mode == "evaluation":

        for code, value in (
            (
                "EVALUATION_SCOPE_AUTHORIZATION",
                runtime.evaluation_scope_authorized,
            ),
            (
                "EVALUATION_BUDGET",
                runtime.evaluation_budget_available,
            ),
        ):

            if value is False:

                decision.reject(
                    f"{code}_FAILED",
                    "Controlled evaluation condition failed",
                    identity,
                )

            elif value is not True:

                decision.defer(
                    f"{code}_UNKNOWN",
                    "Controlled evaluation condition unresolved",
                    identity,
                )

        if runtime.evaluation_stop_condition_reached is True:

            decision.reject(
                "EVALUATION_STOP_CONDITION_REACHED",
                "Controlled evaluation must terminate",
                identity,
            )

        elif (
            runtime.evaluation_stop_condition_reached
            is not False
        ):

            decision.defer(
                "EVALUATION_STOP_STATUS_UNKNOWN",
                "Evaluation stop conditions are unresolved",
                identity,
            )

        if (
            certificate is not None
            and certificate.get("evaluation_mode")
            == "bootstrap"
        ):

            if runtime.bootstrap_cohort_current is False:

                decision.reject(
                    "BOOTSTRAP_COHORT_TERMINATED",
                    "Bootstrap cohort is no longer available",
                    identity,
                )

            elif runtime.bootstrap_cohort_current is not True:

                decision.defer(
                    "BOOTSTRAP_COHORT_UNRESOLVED",
                    "Existing bounded cohort must be resolved",
                    identity,
                )


# ============================================================
# Runtime dependency evaluation
# ============================================================

def check_dependencies(
    asset: dict,
    request: ReuseRequest,
    index: RepositoryIndex,
    runtime_assessments: dict[str, RuntimeAssessment],
    decision: ReuseDecision,
) -> None:

    active = {asset["record_id"]}
    completed = set()

    visited_count = 0
    traversal_count = 0

    def visit(
        record_id: str,
        depth: int,
    ) -> None:

        nonlocal visited_count
        nonlocal traversal_count

        traversal_count += 1

        if traversal_count > MAX_DEPENDENCY_RECORDS * 4:

            raise DependencyResolutionError(
                "Dependency traversal operation limit exceeded"
            )

        if depth > MAX_DEPENDENCY_DEPTH:

            raise DependencyResolutionError(
                "Dependency depth limit exceeded"
            )

        if record_id in active:

            raise DependencyResolutionError(
                f"Runtime dependency cycle: {record_id}"
            )

        if record_id in completed:
            return

        visited_count += 1

        if visited_count > MAX_DEPENDENCY_RECORDS:

            raise DependencyResolutionError(
                "Dependency record limit exceeded"
            )

        dependency = index.assets.get(record_id)

        if dependency is None:

            decision.defer(
                "REQUIRED_DEPENDENCY_UNRESOLVED",
                f"Missing dependency: {record_id}",
                record_id,
            )

            return

        active.add(record_id)

        dependency_request = ReuseRequest(
            record_id=record_id,
            context_id=request.context_id,
            reuse_mode=request.reuse_mode,
            component_refs=(),
            policy_id=request.policy_id,
            policy_version=request.policy_version,
            environment=request.environment,
            evaluation_at=request.evaluation_at,
        )

        dependency_decision = ReuseDecision(
            request=dependency_request,
            asset=dependency,
        )

        check_asset_state(
            dependency,
            dependency_request,
            dependency_decision,
        )

        check_context(
            dependency,
            dependency_request,
            dependency_decision,
        )

        certificate = select_certificate(
            dependency,
            dependency_request,
            index,
            dependency_decision,
        )

        runtime = runtime_assessments.get(record_id)

        check_components(
            dependency,
            dependency_request,
            runtime,
            dependency_decision,
        )

        if certificate is not None:

            check_certificate(
                dependency,
                certificate,
                dependency_request,
                dependency_decision,
            )

            check_certificate_scope(
                certificate,
                dependency_request,
                dependency_decision,
            )

        check_runtime_assessment(
            dependency,
            certificate,
            dependency_request,
            runtime,
            dependency_decision,
        )

        decision.findings.extend(
            dependency_decision.findings
        )

        if dependency_decision.decision_status == "eligible":

            decision.resolved_dependencies.append(
                record_id
            )

        for relationship in dependency.get(
            "relationships", []
        ):

            if relationship.get("relation") == "depends_on":

                visit(
                    relationship["target_record_id"],
                    depth + 1,
                )

        active.remove(record_id)
        completed.add(record_id)

    try:

        for relationship in asset.get(
            "relationships", []
        ):

            if relationship.get("relation") == "depends_on":

                visit(
                    relationship["target_record_id"],
                    1,
                )

    except DependencyResolutionError as exc:

        decision.defer(
            "DEPENDENCY_CLOSURE_UNRESOLVED",
            str(exc),
            asset["record_id"],
        )

    decision.resolved_dependencies = sorted(
        set(decision.resolved_dependencies)
    )


# ============================================================
# Main eligibility evaluation
# ============================================================

def evaluate_reuse(
    request: ReuseRequest,
    index: RepositoryIndex,
    runtime_assessments:
        dict[str, RuntimeAssessment] | None = None,
) -> ReuseDecision:

    request.validate()

    runtime_assessments = (
        runtime_assessments or {}
    )

    decision = ReuseDecision(
        request=request
    )

    # Only the explicitly implemented policy is supported
    # in this initial evaluator.

    if (
        request.policy_id != DEFAULT_POLICY_ID
        or request.policy_version != DEFAULT_POLICY_VERSION
    ):

        decision.defer(
            "UNSUPPORTED_POLICY_PROFILE",
            "Requested policy is not implemented",
        )

        return decision

    asset = index.assets.get(
        request.record_id
    )

    if asset is None:

        decision.defer(
            "RECORD_NOT_FOUND",
            "Requested reasoning record could not be resolved",
            request.record_id,
        )

        return decision

    decision.asset = asset

    decision.attribution_required = asset.get(
        "permissions", {}
    ).get(
        "attribution_required"
    )

    runtime = runtime_assessments.get(
        request.record_id
    )

    check_asset_state(
        asset,
        request,
        decision,
    )

    check_context(
        asset,
        request,
        decision,
    )

    check_components(
        asset,
        request,
        runtime,
        decision,
    )

    certificate = select_certificate(
        asset,
        request,
        index,
        decision,
    )

    decision.certificate = certificate

    if certificate is not None:

        check_certificate(
            asset,
            certificate,
            request,
            decision,
        )

        check_certificate_scope(
            certificate,
            request,
            decision,
        )

    check_runtime_assessment(
        asset,
        certificate,
        request,
        runtime,
        decision,
    )

    if request.environment == "simulation":

        inspect_fixture_restrictions(
            index,
            asset,
            request,
            decision,
        )

    check_dependencies(
        asset,
        request,
        index,
        runtime_assessments,
        decision,
    )

    # This v0.1.0 implementation cannot independently
    # authenticate runtime assessments, resolve current
    # governance records, or acquire transactional locks.
    #
    # Operational eligibility must therefore remain blocked
    # even if a caller supplies favorable runtime values.

    if request.environment == "operational":

        decision.defer(
            "OPERATIONAL_VERIFICATION_ADAPTER_REQUIRED",
            "Operational eligibility requires authenticated "
            "runtime governance and transactional verification",
            request.record_id,
        )

    if decision.decision_status == "eligible":

        decision.note(
            "SIMULATION_ELIGIBILITY_ESTABLISHED",
            "Implemented simulation eligibility checks passed",
            request.record_id,
        )

    decision.note(
        "EXECUTION_AUTHORIZATION_SEPARATE",
        "Eligibility assessment does not grant "
        "execution authorization",
        request.record_id,
    )

    return decision


# ============================================================
# Resource comparison
# ============================================================

def evaluate_resource_efficiency(
    baseline_cost: Any,
    actual_cost: Any,
    comparable: bool,
    measurement_type: str = "simulation",
) -> dict:

    result = {
        "baseline_cost": baseline_cost,
        "actual_cost": actual_cost,
        "measurement_type": measurement_type,
        "comparison_conditions_established": comparable,
        "resource_difference": None,
        "resource_reduction_ratio": None,
        "net_resource_benefit": None,
        "eligibility_override_allowed": False,
        "empirical_resource_savings_established": False,
    }

    baseline = (
        as_decimal(baseline_cost)
        if baseline_cost is not None
        else None
    )

    actual = (
        as_decimal(actual_cost)
        if actual_cost is not None
        else None
    )

    for value in (baseline, actual):

        if value is not None and value < 0:

            raise ReuseEvaluationError(
                "Resource costs cannot be negative"
            )

    if not comparable:

        return result

    if baseline is None or actual is None:

        return result

    difference = baseline - actual

    result["resource_difference"] = str(
        difference
    )

    if baseline > 0:

        result["resource_reduction_ratio"] = str(
            difference / baseline
        )

    # A positive resource difference is not an empirical
    # savings claim without validated measurement evidence.
    #
    # Lifecycle benefit cannot be calculated without
    # registration and maintenance costs.

    return result


# ============================================================
# Human-readable output
# ============================================================

def print_decision(
    decision: ReuseDecision,
) -> None:

    data = decision.to_dict()

    print("=" * 64)
    print("RAS — REASONING REUSE EVALUATOR")
    print(f"Version: {VERSION}")
    print("=" * 64)

    print(f"Record: {data['record_id']}")
    print(f"Context: {data['context_id']}")
    print(f"Environment: {data['environment']}")
    print(f"Reuse mode: {data['reuse_mode']}")

    print(
        f"Requested reuse: "
        f"{data['requested_reuse_type']}"
    )

    print(
        f"Decision: "
        f"{data['decision_status'].upper()}"
    )

    print(
        f"Effective reuse type: "
        f"{data['reuse_type']}"
    )

    print(
        f"State revision: "
        f"{data['decision_state_revision']}"
    )

    print(
        f"Certificate: "
        f"{data['certificate_ref']}"
    )

    print()

    print(
        f"Requested components: "
        f"{data['requested_component_refs']}"
    )

    print(
        f"Resolved components: "
        f"{data['resolved_component_refs']}"
    )

    print()

    for finding in decision.findings:

        print(
            f"[{finding.severity.upper()}] "
            f"{finding.code}"
        )

        print(f"  {finding.message}")

        if finding.record_id:

            print(f"  Record: {finding.record_id}")

    print()
    print("-" * 64)

    print(
        "Operational execution authorized: FALSE"
    )


# ============================================================
# Command-line interface
# ============================================================

def parse_arguments() -> argparse.Namespace:

    parser = argparse.ArgumentParser(
        description=(
            "Evaluate reasoning asset reuse eligibility "
            "without executing the asset."
        )
    )

    parser.add_argument(
        "--record-id",
        required=True,
    )

    parser.add_argument(
        "--context",
        required=True,
        dest="context_id",
    )

    parser.add_argument(
        "--mode",
        choices=("normal", "evaluation"),
        default="normal",
        dest="reuse_mode",
    )

    parser.add_argument(
        "--component",
        type=int,
        action="append",
        default=[],
    )

    parser.add_argument(
        "--expected-revision",
        type=int,
        default=None,
    )

    parser.add_argument(
        "--environment",
        choices=("operational", "simulation"),
        default="operational",
    )

    parser.add_argument(
        "--at",
        default=None,
        help="Fixed ISO-8601 evaluation timestamp",
    )

    parser.add_argument(
        "--policy-id",
        default=DEFAULT_POLICY_ID,
    )

    parser.add_argument(
        "--policy-version",
        default=DEFAULT_POLICY_VERSION,
    )

    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"RAS Reuse Evaluator {VERSION}",
    )

    return parser.parse_args()


def main() -> int:

    args = parse_arguments()

    try:

        evaluation_at = (
            parse_datetime(args.at)
            if args.at
            else datetime.now(timezone.utc)
        )

        request = ReuseRequest(
            record_id=args.record_id,
            context_id=args.context_id,
            reuse_mode=args.reuse_mode,
            component_refs=tuple(args.component),
            expected_state_revision=args.expected_revision,
            environment=args.environment,
            evaluation_at=evaluation_at,
            policy_id=args.policy_id,
            policy_version=args.policy_version,
        )

        index = load_repository()

        # CLI fixture evaluation has no trusted runtime
        # adapter. It must not fabricate current gate
        # results from fixture metadata.

        decision = evaluate_reuse(
            request,
            index,
            runtime_assessments=None,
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

        if decision.decision_status == "eligible":
            return 0

        if decision.decision_status == "rejected":
            return 1

        return 2

    except (
        ReuseEvaluationError,
        DependencyResolutionError,
        OSError,
        ValueError,
        TypeError,
        KeyError,
        InvalidOperation,
    ) as exc:

        print(
            f"[ERROR] {exc}",
            file=sys.stderr,
        )

        return 3


if __name__ == "__main__":

    sys.exit(main())
