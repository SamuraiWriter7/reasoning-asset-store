#!/usr/bin/env python3

"""
Reasoning Asset Store (RAS)
Verification Gate System Evaluator

Version: 0.1.0
Organization: Kazene Research Institute

Verification gates:
    G1 - Structural Integrity
    G2 - Reproducibility
    G3 - Falsification Resistance
    G4 - Evidence Quality
    G5 - Usage Reliability

Evaluation modes:
    standard
    bootstrap

Decision states:
    eligible
    deferred
    rejected

Principles:
    - Critical falsification overrides numerical scores.
    - Unknown mandatory conditions block eligibility.
    - Evidence shortage is not proof of falsity.
    - Bootstrap does not authorize normal reuse.
    - Synthetic observations cannot authorize operations.
    - Certificate issuance and activation are separate.
    - Historical certificates must remain immutable.

This module performs read-only verification assessment.

It does not issue authoritative certificates,
authenticate external observations, grant permissions,
execute reasoning assets, or modify a database.
"""

from __future__ import annotations

import argparse
import copy
import json
import sys

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any
from uuid import uuid4

from jsonschema import (
    Draft202012Validator,
    FormatChecker,
)

if __package__:
    from .validate import (
        load_json,
        parse_datetime,
        validate_certificate,
        registry_entries,
    )
    from .evaluate_reuse import (
        certificate_numeric_assessment,
    )
else:
    from validate import (
        load_json,
        parse_datetime,
        validate_certificate,
        registry_entries,
    )
    from evaluate_reuse import (
        certificate_numeric_assessment,
    )


# ============================================================
# Configuration
# ============================================================

VERSION = "0.1.0"

ROOT = Path(__file__).resolve().parents[1]

SCHEMA_DIR = ROOT / "schemas"
REGISTRY_DIR = ROOT / "registry"

DEFAULT_POLICY_ID = "VGS-DEFAULT-001"
DEFAULT_POLICY_VERSION = "0.1.0"

STANDARD_FORMULA = "vqs-weighted-v0.1"
BOOTSTRAP_FORMULA = "vqs-bootstrap-v0.1"

DEFAULT_EVALUATION_PROFILE = "empirical-default-v0.1"
DEFAULT_EVIDENCE_PROFILE = "empirical-default-v0.1"

SNAPSHOT_DECIMAL_PLACES = 12

VALID_GATE_RESULTS = {
    "pass",
    "fail",
    "unknown",
}


# ============================================================
# Exceptions
# ============================================================

class GateEvaluationError(Exception):
    """Verification gate evaluation could not be completed."""


# ============================================================
# Policy configuration
# ============================================================

@dataclass(frozen=True)
class VerificationPolicy:

    policy_id: str = DEFAULT_POLICY_ID

    policy_version: str = DEFAULT_POLICY_VERSION

    minimum_reproduction_trials: int = 10

    minimum_falsification_trials: int = 10

    minimum_resolved_usage: int = 10

    minimum_reproducibility: Fraction = Fraction(7, 10)

    minimum_current_validity: Fraction = Fraction(3, 4)

    minimum_bootstrap_validity: Fraction = Fraction(3, 4)

    deprecation_reference_threshold: Fraction = Fraction(3, 5)

    review_interval_days: int = 365

    bootstrap_enabled: bool = True

    operational_empirical_basis_required: bool = True


DEFAULT_POLICY = VerificationPolicy()


# ============================================================
# Registry identity resolution
# ============================================================

def resolve_registry_entry(
    filename: str,
    collection_keys: tuple[str, ...],
    identity: str,
    version: str,
) -> dict:

    document = load_json(
        REGISTRY_DIR / filename
    )

    entries = registry_entries(
        document,
        collection_keys,
    )

    matches = []

    for entry in entries:

        entry_id = (
            entry.get("policy_id")
            or entry.get("profile_id")
            or entry.get("formula_profile")
            or entry.get("evidence_profile")
            or entry.get("formula_profile_id")
            or entry.get("evidence_profile_id")
            or entry.get("formula_id")
            or entry.get("id")
        )

        entry_version = (
            entry.get("version")
            or entry.get("policy_version")
            or entry.get("profile_version")
            or entry.get("formula_version")
            or entry.get("evidence_profile_version")
        )

        if (
            entry_id == identity
            and entry_version == version
        ):
            matches.append(entry)

    if len(matches) != 1:

        raise GateEvaluationError(
            f"Registry identity must resolve uniquely: "
            f"{identity}@{version}"
        )

    return matches[0]


def resolve_policy(
    certificate: dict,
) -> VerificationPolicy:

    policy_id = certificate.get("policy_id")

    policy_version = certificate.get("policy_version")

    if (
        policy_id != DEFAULT_POLICY_ID
        or policy_version != DEFAULT_POLICY_VERSION
    ):

        raise GateEvaluationError(
            f"Unsupported policy implementation: "
            f"{policy_id}@{policy_version}"
        )

    resolve_registry_entry(
        filename="verification-policies.json",
        collection_keys=("policies",),
        identity=policy_id,
        version=policy_version,
    )

    # The v0.1.0 evaluator implements the pinned default
    # policy contract. Registry identity resolution alone
    # does not establish complete semantic conformance.

    return DEFAULT_POLICY


def resolve_profiles(
    certificate: dict,
) -> None:

    mode = certificate.get("evaluation_mode")

    expected_formula = (
        STANDARD_FORMULA
        if mode == "standard"
        else BOOTSTRAP_FORMULA
    )

    if certificate.get("formula_profile") != expected_formula:

        raise GateEvaluationError(
            "Formula profile is incompatible "
            "with evaluation mode"
        )

    if certificate.get("formula_version") != VERSION:

        raise GateEvaluationError(
            "Unsupported formula version"
        )

    if certificate.get(
        "evaluation_profile"
    ) != DEFAULT_EVALUATION_PROFILE:

        raise GateEvaluationError(
            "Unsupported evaluation profile"
        )

    if certificate.get(
        "evidence_profile"
    ) != DEFAULT_EVIDENCE_PROFILE:

        raise GateEvaluationError(
            "Unsupported evidence profile"
        )

    resolve_registry_entry(
        filename="formula-profiles.json",
        collection_keys=(
            "profiles",
            "formula_profiles",
        ),
        identity=certificate["formula_profile"],
        version=certificate["formula_version"],
    )

    resolve_registry_entry(
        filename="evidence-profiles.json",
        collection_keys=(
            "profiles",
            "evidence_profiles",
        ),
        identity=certificate["evidence_profile"],
        version=certificate["evidence_profile_version"],
    )


# ============================================================
# Exact numerical utilities
# ============================================================

def is_count(value: Any) -> bool:

    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and value >= 0
    )


def valid_score(value: Any) -> bool:

    if isinstance(value, bool):

        return False

    if not isinstance(
        value,
        (int, float, Decimal, Fraction),
    ):

        return False

    try:

        result = Fraction(str(value))

        return Fraction(0) <= result <= Fraction(1)

    except (
        ValueError,
        TypeError,
        ZeroDivisionError,
    ):

        return False


def score_snapshot(
    value: Fraction | None,
    places: int = SNAPSHOT_DECIMAL_PLACES,
) -> float | None:

    """
    Round an exact rational number using HALF_EVEN.

    Threshold comparisons must use the original Fraction,
    not this serialized snapshot.
    """

    if value is None:

        return None

    scale = 10 ** places

    scaled = value * scale

    quotient, remainder = divmod(
        scaled.numerator,
        scaled.denominator,
    )

    doubled = remainder * 2

    if doubled > scaled.denominator:

        quotient += 1

    elif (
        doubled == scaled.denominator
        and quotient % 2 != 0
    ):

        quotient += 1

    return float(
        Decimal(quotient) / Decimal(scale)
    )


# ============================================================
# Gate result representation
# ============================================================

@dataclass(frozen=True)
class GateResult:

    gate_id: str

    gate_name: str

    result: str

    reason_codes: tuple[str, ...] = ()

    details: dict = field(
        default_factory=dict
    )

    def to_dict(self) -> dict:

        return {
            "gate_id": self.gate_id,
            "gate_name": self.gate_name,
            "result": self.result,
            "reason_codes": list(
                self.reason_codes
            ),
            "details": self.details,
        }


@dataclass(frozen=True)
class GateFinding:

    code: str

    severity: str

    message: str

    def to_dict(self) -> dict:

        return {
            "code": self.code,
            "severity": self.severity,
            "message": self.message,
        }


@dataclass
class VerificationDecision:

    certificate: dict

    policy: VerificationPolicy

    evaluated_at: datetime

    gates: list[GateResult] = field(
        default_factory=list
    )

    findings: list[GateFinding] = field(
        default_factory=list
    )

    scores: dict = field(
        default_factory=dict
    )

    normal_reuse_permission_denied: bool = False

    protection_required: bool = False

    protection_scope: dict | None = None

    def reject(
        self,
        code: str,
        message: str,
    ) -> None:

        self.findings.append(
            GateFinding(
                code,
                "reject",
                message,
            )
        )

    def defer(
        self,
        code: str,
        message: str,
    ) -> None:

        self.findings.append(
            GateFinding(
                code,
                "defer",
                message,
            )
        )

    def note(
        self,
        code: str,
        message: str,
    ) -> None:

        self.findings.append(
            GateFinding(
                code,
                "info",
                message,
            )
        )

    @property
    def declared_condition_status(self) -> str:

        if any(
            item.severity == "reject"
            for item in self.findings
        ):

            return "rejected"

        if any(
            item.severity == "defer"
            for item in self.findings
        ):

            return "deferred"

        return "eligible"

    @property
    def decision_status(self) -> str:

        # This static evaluator cannot independently
        # authenticate the declared observation population,
        # governance records, or current state history.

        if self.declared_condition_status == "rejected":

            return "rejected"

        return "deferred"

    @property
    def verification_result(self) -> str:

        if self.decision_status == "rejected":

            return "fail"

        return "unknown"

    @property
    def hypothetical_reuse_mode(self) -> str:

        if self.declared_condition_status != "eligible":

            return "none"

        if self.certificate.get(
            "evaluation_mode"
        ) == "bootstrap":

            return "evaluation"

        return "normal"

    def to_dict(self) -> dict:

        certificate = self.certificate

        return {
            "protocol": "VGS",
            "evaluator_version": VERSION,

            "certificate_ref":
                certificate.get("certificate_id"),

            "record_id":
                certificate.get("record_id"),

            "asset_id":
                certificate.get("asset_id"),

            "asset_version":
                certificate.get("asset_version"),

            "context_id":
                certificate.get("context_id"),

            "evaluation_mode":
                certificate.get("evaluation_mode"),

            "evaluation_basis":
                certificate.get("evaluation_basis"),

            "policy_id":
                self.policy.policy_id,

            "policy_version":
                self.policy.policy_version,

            "evaluated_state_revision":
                certificate.get(
                    "evaluated_state_revision"
                ),

            "evaluated_at":
                self.evaluated_at.isoformat(),

            "gate_results": [
                gate.to_dict()
                for gate in self.gates
            ],

            "scores": self.scores,

            "declared_condition_status":
                self.declared_condition_status,

            "decision_status":
                self.decision_status,

            "verification_result":
                self.verification_result,

            "hypothetical_reuse_mode":
                self.hypothetical_reuse_mode,

            "authorized_reuse_mode": "none",

            "normal_reuse_permission_denied":
                self.normal_reuse_permission_denied,

            "independent_verification_completed": False,

            "observation_population_authenticated": False,

            "current_governance_authenticated": False,

            "certificate_issuance_authorized": False,

            "operational_reuse_authorized": False,

            "operational_activation_authorized": False,

            "protection_required_if_finding_verified":
                self.protection_required,

            "protection_priority":
                "P0" if self.protection_required else None,

            "protection_scope":
                self.protection_scope,

            "operational_protection_applied": False,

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
# Schema validation
# ============================================================

def load_certificate_document(
    path: Path,
) -> dict:

    data = load_json(path)

    schema = load_json(
        SCHEMA_DIR
        / "verification-certificate.schema.json"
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

        error = errors[0]

        location = ".".join(
            str(part)
            for part in error.absolute_path
        ) or "$"

        raise GateEvaluationError(
            f"Certificate schema error at "
            f"{location}: {error.message}"
        )

    local_errors = validate_certificate(data)

    if local_errors:

        raise GateEvaluationError(
            "Certificate integrity error: "
            + "; ".join(local_errors)
        )

    return data


# ============================================================
# G1 - Structural Integrity
# ============================================================

def evaluate_g1(
    certificate: dict,
) -> GateResult:

    hard_gates = certificate.get(
        "hard_gates", {}
    )

    result = hard_gates.get(
        "structural_integrity",
        "unknown",
    )

    if result not in VALID_GATE_RESULTS:

        result = "unknown"

    reason_codes = {
        "pass": "STRUCTURAL_INTEGRITY_DECLARED",
        "fail": "STRUCTURAL_INTEGRITY_FAILED",
        "unknown": "STRUCTURAL_INTEGRITY_UNRESOLVED",
    }

    return GateResult(
        gate_id="G1",
        gate_name="Structural Integrity",
        result=result,
        reason_codes=(
            reason_codes[result],
        ),
        details={
            "assessment_basis":
                "declared-certificate-condition",
            "independent_asset_validation_completed":
                False,
        },
    )


# ============================================================
# G2 - Reproducibility
# ============================================================

def evaluate_g2(
    certificate: dict,
    numeric: dict,
    policy: VerificationPolicy,
) -> GateResult:

    observations = certificate.get(
        "observations", {}
    )

    valid_trials = observations.get(
        "reproduction_trials"
    )

    rs = numeric["rs"]

    details = {
        "valid_trials": valid_trials,
        "minimum_valid_trials":
            policy.minimum_reproduction_trials,
        "reproducibility":
            score_snapshot(rs),
        "minimum_reproducibility":
            score_snapshot(
                policy.minimum_reproducibility
            ),
    }

    if not is_count(valid_trials) or rs is None:

        return GateResult(
            "G2",
            "Reproducibility",
            "unknown",
            ("REPRODUCTION_OBSERVATIONS_UNRESOLVED",),
            details,
        )

    if valid_trials < policy.minimum_reproduction_trials:

        return GateResult(
            "G2",
            "Reproducibility",
            "unknown",
            ("INSUFFICIENT_REPRODUCTION_TRIALS",),
            details,
        )

    if rs < policy.minimum_reproducibility:

        return GateResult(
            "G2",
            "Reproducibility",
            "fail",
            ("REPRODUCIBILITY_BELOW_THRESHOLD",),
            details,
        )

    return GateResult(
        "G2",
        "Reproducibility",
        "pass",
        ("REPRODUCIBILITY_THRESHOLD_SATISFIED",),
        details,
    )


# ============================================================
# G3 - Falsification Resistance
# ============================================================

def evaluate_g3(
    certificate: dict,
    numeric: dict,
    policy: VerificationPolicy,
) -> GateResult:

    observations = certificate.get(
        "observations", {}
    )

    hard_gates = certificate.get(
        "hard_gates", {}
    )

    critical = hard_gates.get(
        "critical_falsification"
    )

    valid_trials = observations.get(
        "falsification_trials"
    )

    fr = numeric["fr"]

    details = {
        "valid_trials": valid_trials,
        "minimum_valid_trials":
            policy.minimum_falsification_trials,
        "falsification_resistance":
            score_snapshot(fr),
        "critical_falsification": critical,
        "standalone_fr_threshold_applied": False,
    }

    # Critical findings take precedence over counts
    # and all numerical scores.

    if critical is True:

        return GateResult(
            "G3",
            "Falsification Resistance",
            "fail",
            ("CRITICAL_FALSIFICATION",),
            details,
        )

    if critical is not False:

        return GateResult(
            "G3",
            "Falsification Resistance",
            "unknown",
            ("CRITICALITY_ASSESSMENT_UNRESOLVED",),
            details,
        )

    if not is_count(valid_trials) or fr is None:

        return GateResult(
            "G3",
            "Falsification Resistance",
            "unknown",
            ("FALSIFICATION_OBSERVATIONS_UNRESOLVED",),
            details,
        )

    if valid_trials < policy.minimum_falsification_trials:

        return GateResult(
            "G3",
            "Falsification Resistance",
            "unknown",
            ("INSUFFICIENT_FALSIFICATION_TRIALS",),
            details,
        )

    return GateResult(
        "G3",
        "Falsification Resistance",
        "pass",
        (
            "FALSIFICATION_OBSERVATIONS_SUFFICIENT",
            "NO_CRITICAL_FINDING_DECLARED",
        ),
        details,
    )


# ============================================================
# G4 - Evidence Quality
# ============================================================

def evaluate_g4(
    certificate: dict,
) -> GateResult:

    scores = certificate.get(
        "scores", {}
    )

    hard_gates = certificate.get(
        "hard_gates", {}
    )

    ev = scores.get(
        "evidence_quality"
    )

    evidence_requirement = hard_gates.get(
        "required_evidence",
        "unknown",
    )

    details = {
        "evidence_quality": ev,
        "evidence_sufficiency":
            evidence_requirement,
        "evidence_level_used_as_numeric_score":
            False,
        "independent_evidence_review_completed":
            False,
    }

    if evidence_requirement == "fail":

        return GateResult(
            "G4",
            "Evidence Quality",
            "fail",
            ("EVIDENCE_REQUIREMENT_UNSATISFIED",),
            details,
        )

    if evidence_requirement != "pass":

        return GateResult(
            "G4",
            "Evidence Quality",
            "unknown",
            ("EVIDENCE_SUFFICIENCY_UNRESOLVED",),
            details,
        )

    if ev is None:

        return GateResult(
            "G4",
            "Evidence Quality",
            "unknown",
            ("EVIDENCE_QUALITY_UNRESOLVED",),
            details,
        )

    if not valid_score(ev):

        return GateResult(
            "G4",
            "Evidence Quality",
            "fail",
            ("EVIDENCE_QUALITY_INVALID",),
            details,
        )

    return GateResult(
        "G4",
        "Evidence Quality",
        "pass",
        ("EVIDENCE_CONDITIONS_DECLARED_SATISFIED",),
        details,
    )


# ============================================================
# G5 - Standard Usage Reliability
# ============================================================

def evaluate_standard_g5(
    certificate: dict,
    numeric: dict,
    policy: VerificationPolicy,
) -> GateResult:

    observations = certificate.get(
        "observations", {}
    )

    resolved_usage = numeric["resolved_usage"]
    ur = numeric["ur"]

    details = {
        "evaluation_mode": "standard",
        "successful_usage":
            observations.get("successful_usage"),
        "failed_usage":
            observations.get("failed_usage"),
        "unknown_usage":
            observations.get("unknown_usage"),
        "rejected_usage":
            observations.get("rejected_usage"),
        "resolved_usage_outcomes":
            resolved_usage,
        "minimum_resolved_usage":
            policy.minimum_resolved_usage,
        "usage_reliability":
            score_snapshot(ur),
    }

    if resolved_usage is None:

        return GateResult(
            "G5",
            "Usage Reliability",
            "unknown",
            ("USAGE_POPULATION_UNRESOLVED",),
            details,
        )

    if resolved_usage < policy.minimum_resolved_usage:

        return GateResult(
            "G5",
            "Usage Reliability",
            "unknown",
            ("INSUFFICIENT_USAGE_OBSERVATIONS",),
            details,
        )

    if ur is None:

        return GateResult(
            "G5",
            "Usage Reliability",
            "unknown",
            ("USAGE_RELIABILITY_UNRESOLVED",),
            details,
        )

    return GateResult(
        "G5",
        "Usage Reliability",
        "pass",
        ("USAGE_OBSERVATION_COUNT_SATISFIED",),
        details,
    )


# ============================================================
# G5 - Bootstrap Entry Evaluation
# ============================================================

def evaluate_bootstrap_g5(
    certificate: dict,
    numeric: dict,
    policy: VerificationPolicy,
) -> GateResult:

    population = certificate.get(
        "provenance", {}
    ).get(
        "observation_population", {}
    )

    known_empty = population.get(
        "usage_population_known_empty"
    )

    resolved_usage = numeric["resolved_usage"]

    details = {
        "evaluation_mode": "bootstrap",
        "resolved_usage_outcomes":
            resolved_usage,
        "usage_population_known_empty":
            known_empty,
        "usage_reliability": None,
        "standard_usage_requirement_applied":
            False,
        "bootstrap_authorizes_normal_reuse":
            False,
        "assessment_scope":
            "initial-certificate-issuance",
    }

    if not policy.bootstrap_enabled:

        return GateResult(
            "G5",
            "Bootstrap Entry",
            "fail",
            ("BOOTSTRAP_DISABLED_BY_POLICY",),
            details,
        )

    if resolved_usage is None:

        return GateResult(
            "G5",
            "Bootstrap Entry",
            "unknown",
            ("BOOTSTRAP_USAGE_POPULATION_UNRESOLVED",),
            details,
        )

    if resolved_usage != 0:

        return GateResult(
            "G5",
            "Bootstrap Entry",
            "fail",
            ("BOOTSTRAP_INITIAL_POPULATION_NOT_EMPTY",),
            details,
        )

    if known_empty is not True:

        return GateResult(
            "G5",
            "Bootstrap Entry",
            "unknown",
            ("KNOWN_EMPTY_POPULATION_NOT_ESTABLISHED",),
            details,
        )

    if (
        certificate.get("validation_status")
        != "verified"
        or certificate.get("metabolic_status")
        != "dormant"
    ):

        return GateResult(
            "G5",
            "Bootstrap Entry",
            "fail",
            ("BOOTSTRAP_STATE_INCOMPATIBLE",),
            details,
        )

    return GateResult(
        "G5",
        "Bootstrap Entry",
        "pass",
        (
            "KNOWN_EMPTY_USAGE_POPULATION_DECLARED",
            "CONTROLLED_EVALUATION_ONLY",
        ),
        details,
    )


def evaluate_g5(
    certificate: dict,
    numeric: dict,
    policy: VerificationPolicy,
) -> GateResult:

    mode = certificate.get(
        "evaluation_mode"
    )

    if mode == "standard":

        return evaluate_standard_g5(
            certificate,
            numeric,
            policy,
        )

    if mode == "bootstrap":

        return evaluate_bootstrap_g5(
            certificate,
            numeric,
            policy,
        )

    raise GateEvaluationError(
        f"Unknown evaluation mode: {mode}"
    )


# ============================================================
# Additional mandatory gates
# ============================================================

def evaluate_mandatory_conditions(
    certificate: dict,
    decision: VerificationDecision,
) -> None:

    gates = certificate.get(
        "hard_gates", {}
    )

    for key in (
        "mandatory_assumptions",
        "required_dependencies",
        "blocking_restriction",
    ):

        result = gates.get(key)

        if result == "fail":

            decision.reject(
                f"{key.upper()}_FAILED",
                f"Mandatory condition failed: {key}",
            )

        elif result != "pass":

            decision.defer(
                f"{key.upper()}_UNRESOLVED",
                f"Mandatory condition unresolved: {key}",
            )

    permission = gates.get(
        "reuse_permission"
    )

    if permission == "fail":

        if certificate.get(
            "evaluation_mode"
        ) == "standard":

            decision.normal_reuse_permission_denied = True

        # Verification may remain pending while the
        # immediate reuse request is prohibited.

        decision.defer(
            "REUSE_PERMISSION_NOT_GRANTED",
            "Requested reuse mode is not permitted",
        )

    elif permission != "pass":

        decision.defer(
            "REUSE_PERMISSION_UNRESOLVED",
            "Requested reuse permission is unresolved",
        )

    observations = gates.get(
        "required_observations"
    )

    if observations != "pass":

        decision.defer(
            "REQUIRED_OBSERVATIONS_UNSATISFIED",
            "Required observation conditions "
            "have not been established",
        )

    if gates.get(
        "mandatory_review_pending"
    ) is not False:

        decision.defer(
            "MANDATORY_REVIEW_PENDING",
            "Mandatory review is pending or unresolved",
        )


# ============================================================
# Critical falsification precedence
# ============================================================

def evaluate_critical_protection(
    certificate: dict,
    decision: VerificationDecision,
) -> None:

    critical = certificate.get(
        "hard_gates", {}
    ).get(
        "critical_falsification"
    )

    if critical is not True:

        return

    decision.protection_required = True

    scope = certificate.get(
        "metadata", {}
    ).get(
        "critical_falsification_scope"
    )

    # A decision scope is not automatically a confirmed
    # critical impact scope.

    if not isinstance(scope, dict):

        scope = {
            "scope_type": "unresolved",
            "context_id": None,
            "component_refs": [],
            "description": (
                "Critical impact scope requires "
                "independent resolution."
            ),
        }

    decision.protection_scope = scope

    decision.reject(
        "CRITICAL_FALSIFICATION_OVERRIDE",
        "Declared critical falsification overrides "
        "all numerical scores",
    )

    decision.note(
        "P0_PROTECTION_REQUIRED_IF_CONFIRMED",
        "A verified critical finding requires "
        "matching protective processing",
    )

    decision.note(
        "NO_AUTOMATIC_FULL_SCOPE_INVALIDATION",
        "The affected scope must be resolved "
        "before semantic invalidation",
    )


# ============================================================
# Integrated score assessment
# ============================================================

def evaluate_integrated_scores(
    certificate: dict,
    numeric: dict,
    policy: VerificationPolicy,
    decision: VerificationDecision,
) -> None:

    mode = certificate.get(
        "evaluation_mode"
    )

    quality = numeric["quality"]
    validity = numeric["validity"]

    rs = numeric["rs"]
    fr = numeric["fr"]
    ur = numeric["ur"]

    source_scores = certificate.get(
        "scores", {}
    )

    decision.scores = {
        "reproducibility":
            score_snapshot(rs),

        "falsification_resistance":
            score_snapshot(fr),

        "evidence_quality":
            source_scores.get("evidence_quality"),

        "usage_reliability":
            score_snapshot(ur),

        "context_compatibility":
            source_scores.get("context_compatibility"),

        "verification_quality_score":
            score_snapshot(quality)
            if mode == "standard"
            else None,

        "current_validity_score":
            score_snapshot(validity)
            if mode == "standard"
            else None,

        "bootstrap_verification_quality_score":
            score_snapshot(quality)
            if mode == "bootstrap"
            else None,

        "bootstrap_current_validity_score":
            score_snapshot(validity)
            if mode == "bootstrap"
            else None,
    }

    if mode == "bootstrap":

        decision.scores[
            "usage_reliability"
        ] = None

    compatibility = source_scores.get(
        "context_compatibility"
    )

    if compatibility is None:

        decision.defer(
            "CONTEXT_COMPATIBILITY_UNRESOLVED",
            "Context compatibility is not established",
        )

    elif not valid_score(compatibility):

        decision.reject(
            "CONTEXT_COMPATIBILITY_INVALID",
            "Context compatibility must be within [0, 1]",
        )

    if quality is None:

        decision.defer(
            "VERIFICATION_QUALITY_UNRESOLVED",
            "Required score inputs are unresolved",
        )

    if validity is None:

        decision.defer(
            "CURRENT_VALIDITY_UNRESOLVED",
            "Validity score cannot be calculated",
        )

        return

    minimum = (
        policy.minimum_current_validity
        if mode == "standard"
        else policy.minimum_bootstrap_validity
    )

    # Compare exact rational values before rounding.

    if validity < minimum:

        decision.reject(
            "VALIDITY_BELOW_THRESHOLD",
            "Calculated validity does not satisfy "
            "the applicable threshold",
        )

        if (
            mode == "standard"
            and validity
            < policy.deprecation_reference_threshold
        ):

            decision.note(
                "DEPRECATION_REVIEW_CANDIDATE",
                "Low current validity may justify "
                "an authorized deprecation assessment",
            )

    else:

        decision.note(
            "NUMERIC_VALIDITY_THRESHOLD_SATISFIED",
            "Calculated validity satisfies "
            "the implemented threshold",
        )


# ============================================================
# Temporal assessment
# ============================================================

def evaluate_temporal_conditions(
    certificate: dict,
    evaluated_at: datetime,
    decision: VerificationDecision,
) -> None:

    if evaluated_at.tzinfo is None:

        raise GateEvaluationError(
            "Timezone-aware evaluation timestamp required"
        )

    original_evaluated_at = parse_datetime(
        certificate["evaluated_at"]
    )

    issued_at = parse_datetime(
        certificate["issued_at"]
    )

    if original_evaluated_at > issued_at:

        decision.reject(
            "CERTIFICATE_TEMPORAL_ORDER_INVALID",
            "Certificate issuance predates evaluation",
        )

    if issued_at > evaluated_at:

        decision.reject(
            "CERTIFICATE_NOT_YET_ISSUED",
            "Certificate is not available "
            "at the requested evaluation time",
        )

    review = certificate.get(
        "review", {}
    )

    if review.get(
        "review_required"
    ) is not False:

        decision.defer(
            "CERTIFICATE_REVIEW_REQUIRED",
            "Certificate review is incomplete",
        )

    deadline = review.get(
        "review_due_at"
    )

    last_verified_at = review.get(
        "last_verified_at"
    )

    if last_verified_at is None:

        decision.defer(
            "LAST_VERIFICATION_TIME_UNRESOLVED",
            "Successful verification time is unavailable",
        )

    elif parse_datetime(
        last_verified_at
    ) > issued_at:

        decision.reject(
            "VERIFICATION_TIMESTAMP_IN_FUTURE",
            "Verification timestamp exceeds issuance time",
        )

    if deadline is None:

        decision.defer(
            "REVIEW_DEADLINE_UNRESOLVED",
            "Review deadline is unavailable",
        )

    elif evaluated_at >= parse_datetime(deadline):

        decision.reject(
            "REVIEW_DEADLINE_REACHED",
            "Certificate requires renewed verification",
        )


# ============================================================
# Declared observation population checks
# ============================================================

def evaluate_population_metadata(
    certificate: dict,
    decision: VerificationDecision,
) -> None:

    provenance = certificate.get(
        "provenance", {}
    )

    validation_refs = provenance.get(
        "validation_event_refs", []
    )

    usage_refs = provenance.get(
        "usage_event_refs", []
    )

    all_refs = list(validation_refs) + list(usage_refs)

    if len(all_refs) != len(set(all_refs)):

        decision.reject(
            "DUPLICATE_OBSERVATION_REFERENCES",
            "Duplicate observation references detected",
        )

    population = provenance.get(
        "observation_population", {}
    )

    cutoff = population.get(
        "population_cutoff_at"
    )

    if cutoff is not None:

        if parse_datetime(cutoff) > parse_datetime(
            certificate["evaluated_at"]
        ):

            decision.reject(
                "OBSERVATION_CUTOFF_INVALID",
                "Observation cutoff exceeds evaluation time",
            )

    decision.note(
        "OBSERVATION_REFERENCE_RESOLUTION_REQUIRED",
        "Declared references require independent "
        "cross-file and runtime resolution",
    )

    decision.note(
        "POPULATION_COMPLETENESS_NOT_AUTHENTICATED",
        "Metadata does not prove population completeness "
        "or observation independence",
    )


# ============================================================
# Existing certificate decision preservation
# ============================================================

def evaluate_existing_decision(
    certificate: dict,
    decision: VerificationDecision,
) -> None:

    existing = certificate.get(
        "decision", {}
    )

    status = existing.get(
        "status"
    )

    result = existing.get(
        "verification_result"
    )

    if status == "rejected" or result == "fail":

        decision.reject(
            "EXISTING_VERIFICATION_REJECTED",
            "An existing rejection cannot be "
            "overridden by static score recalculation",
        )

    elif status != "eligible":

        decision.defer(
            "EXISTING_VERIFICATION_DEFERRED",
            "Existing certificate does not "
            "establish eligibility",
        )

    authorized_mode = existing.get(
        "authorized_reuse_mode"
    )

    if (
        certificate.get("evaluation_mode")
        == "bootstrap"
        and status == "eligible"
        and authorized_mode != "evaluation"
    ):

        decision.reject(
            "BOOTSTRAP_AUTHORIZATION_MODE_INVALID",
            "Bootstrap must remain evaluation-only",
        )

    if (
        certificate.get("evaluation_mode")
        == "standard"
        and status == "eligible"
        and authorized_mode != "normal"
    ):

        # This initial standard evaluation implementation
        # supports normal eligibility assessments only.

        decision.defer(
            "STANDARD_AUTHORIZATION_SCOPE_UNSUPPORTED",
            "The existing certificate is not "
            "a normal-reuse certificate",
        )


# ============================================================
# Main verification gate evaluator
# ============================================================

def evaluate_gate(
    certificate: dict,
    policy: VerificationPolicy = DEFAULT_POLICY,
    evaluated_at: datetime | None = None,
) -> VerificationDecision:

    evaluated_at = (
        evaluated_at
        if evaluated_at is not None
        else datetime.now(timezone.utc)
    )

    if (
        certificate.get("policy_id")
        != policy.policy_id
        or certificate.get("policy_version")
        != policy.policy_version
    ):

        raise GateEvaluationError(
            "Certificate and policy identity mismatch"
        )

    errors = validate_certificate(
        certificate
    )

    if errors:

        raise GateEvaluationError(
            "Invalid certificate: "
            + "; ".join(errors)
        )

    numeric = certificate_numeric_assessment(
        certificate
    )

    decision = VerificationDecision(
        certificate=certificate,
        policy=policy,
        evaluated_at=evaluated_at,
    )

    # Assess critical findings before interpreting scores.

    evaluate_critical_protection(
        certificate,
        decision,
    )

    decision.gates = [
        evaluate_g1(certificate),

        evaluate_g2(
            certificate,
            numeric,
            policy,
        ),

        evaluate_g3(
            certificate,
            numeric,
            policy,
        ),

        evaluate_g4(
            certificate,
        ),

        evaluate_g5(
            certificate,
            numeric,
            policy,
        ),
    ]

    for gate in decision.gates:

        if gate.result == "fail":

            if gate.gate_id == "G4":

                # Insufficient supporting evidence can
                # justify a deferred verification result.
                # Invalid evidence values remain errors.

                if (
                    "EVIDENCE_QUALITY_INVALID"
                    in gate.reason_codes
                ):

                    decision.reject(
                        "G4_INVALID_EVIDENCE_QUALITY",
                        "Evidence quality is invalid",
                    )

                else:

                    decision.defer(
                        "G4_EVIDENCE_INSUFFICIENT",
                        "Required evidence is insufficient",
                    )

            else:

                decision.reject(
                    f"{gate.gate_id}_FAILED",
                    f"{gate.gate_name} failed",
                )

        elif gate.result == "unknown":

            decision.defer(
                f"{gate.gate_id}_UNRESOLVED",
                f"{gate.gate_name} remains unresolved",
            )

    evaluate_mandatory_conditions(
        certificate,
        decision,
    )

    evaluate_integrated_scores(
        certificate,
        numeric,
        policy,
        decision,
    )

    evaluate_temporal_conditions(
        certificate,
        evaluated_at,
        decision,
    )

    evaluate_population_metadata(
        certificate,
        decision,
    )

    evaluate_existing_decision(
        certificate,
        decision,
    )

    if certificate.get(
        "evaluation_basis"
    ) != "empirical":

        decision.note(
            "NONEMPIRICAL_EVALUATION",
            "Synthetic or unknown-basis observations "
            "cannot establish operational verification",
        )

    decision.note(
        "STATIC_ASSESSMENT_ONLY",
        "Declared-condition evaluation is not "
        "independent verification",
    )

    decision.note(
        "AUTHENTICATED_VERIFICATION_ADAPTER_REQUIRED",
        "Operational eligibility requires independently "
        "resolved observations and current governance",
    )

    return decision


# ============================================================
# Certificate candidate construction
# ============================================================

def build_certificate_candidate(
    decision: VerificationDecision,
) -> dict:

    """
    Construct a non-authoritative candidate document.

    A new certificate must be produced from a complete,
    independently resolved evaluation population.

    This function never changes the source certificate.
    It also never promotes an existing deferred or
    rejected certificate to operational eligibility.
    """

    source = decision.certificate

    candidate = copy.deepcopy(
        source
    )

    candidate_id = (
        "VGS-CANDIDATE-" + str(uuid4())
    )

    candidate["certificate_id"] = candidate_id

    candidate["scores"] = copy.deepcopy(
        decision.scores
    )

    candidate["decision"][
        "verification_result"
    ] = decision.verification_result

    candidate["decision"][
        "status"
    ] = decision.decision_status

    candidate["decision"][
        "authorized_reuse_mode"
    ] = "none"

    existing_codes = candidate["decision"].get(
        "reason_codes", []
    )

    candidate["decision"][
        "reason_codes"
    ] = sorted(
        set(existing_codes)
        | {
            finding.code
            for finding in decision.findings
        }
    )

    # Preserve prior successful verification dates.
    # A failed or deferred assessment cannot renew them.

    candidate["review"][
        "review_required"
    ] = True

    candidate["hard_gates"][
        "mandatory_review_pending"
    ] = True

    candidate["decision"][
        "recommended_validation_status"
    ] = "review"

    candidate["decision"][
        "recommended_metabolic_status"
    ] = "dormant"

    candidate["experimental"] = True

    provenance = candidate.setdefault(
        "provenance", {}
    )

    limitations = provenance.setdefault(
        "limitations", []
    )

    limitations.append(
        "This document is an unissued candidate "
        "derived from a static certificate assessment."
    )

    limitations.append(
        "Observation provenance, current state history, "
        "and governance authority have not been "
        "independently authenticated."
    )

    metadata = candidate.setdefault(
        "metadata", {}
    )

    metadata["candidate_status"] = "unissued"

    metadata["candidate_created_at"] = (
        decision.evaluated_at.isoformat()
    )

    metadata["derived_from_certificate_ref"] = (
        source["certificate_id"]
    )

    metadata["candidate_authoritative"] = False

    metadata["candidate_may_authorize_reuse"] = False

    metadata["candidate_may_authorize_activation"] = False

    metadata["source_certificate_modified"] = False

    metadata["formal_supersession_performed"] = False

    metadata["independent_verification_completed"] = False

    metadata["issuance_pending"] = True

    # An unissued candidate must not pretend to have
    # a new formal issuance timestamp.

    candidate.pop("issued_at", None)

    return {
        "document_type":
            "verification-certificate-candidate",

        "candidate_status":
            "unissued",

        "schema_conformance_claimed":
            False,

        "authoritative_certificate":
            False,

        "source_certificate_ref":
            source["certificate_id"],

        "candidate":
            candidate,
    }


# ============================================================
# Human-readable output
# ============================================================

def print_decision(
    decision: VerificationDecision,
) -> None:

    data = decision.to_dict()

    print("=" * 64)
    print("RAS — VERIFICATION GATE SYSTEM")
    print(f"Version: {VERSION}")
    print("=" * 64)

    print(
        f"Certificate: {data['certificate_ref']}"
    )

    print(
        f"Record: {data['record_id']}"
    )

    print(
        f"Context: {data['context_id']}"
    )

    print(
        f"Mode: {data['evaluation_mode']}"
    )

    print(
        f"Basis: {data['evaluation_basis']}"
    )

    print()
    print("VERIFICATION GATES")
    print("-" * 64)

    for gate in decision.gates:

        print(
            f"{gate.gate_id} | "
            f"{gate.gate_name:<25} | "
            f"{gate.result.upper()}"
        )

    print()
    print("VERIFICATION SCORES")
    print("-" * 64)

    for key, value in decision.scores.items():

        print(
            f"{key:<42}: "
            f"{'null' if value is None else value}"
        )

    print()
    print("DECISION")
    print("-" * 64)

    print(
        f"Declared conditions: "
        f"{data['declared_condition_status'].upper()}"
    )

    print(
        f"Effective verification: "
        f"{data['decision_status'].upper()}"
    )

    print(
        "Authorized reuse mode: NONE"
    )

    print()

    for finding in decision.findings:

        print(
            f"[{finding.severity.upper()}] "
            f"{finding.code}"
        )

        print(
            f"  {finding.message}"
        )

    if decision.protection_required:

        print()
        print(
            "P0 protective processing required "
            "if the critical finding is verified."
        )

    print()
    print(
        "Operational activation authorized: FALSE"
    )


# ============================================================
# Command-line interface
# ============================================================

def parse_arguments() -> argparse.Namespace:

    parser = argparse.ArgumentParser(
        description=(
            "Evaluate RAS verification gates "
            "and certificate conditions."
        )
    )

    parser.add_argument(
        "--certificate",
        required=True,
        type=Path,
        help="Verification certificate JSON file",
    )

    parser.add_argument(
        "--at",
        default=None,
        help="Fixed ISO-8601 evaluation timestamp",
    )

    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
    )

    parser.add_argument(
        "--candidate",
        action="store_true",
        help="Include an unissued certificate candidate",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"RAS Gate Evaluator {VERSION}",
    )

    return parser.parse_args()


def main() -> int:

    args = parse_arguments()

    try:

        certificate = load_certificate_document(
            args.certificate
        )

        policy = resolve_policy(
            certificate
        )

        resolve_profiles(
            certificate
        )

        evaluated_at = (
            parse_datetime(args.at)
            if args.at
            else datetime.now(timezone.utc)
        )

        decision = evaluate_gate(
            certificate=certificate,
            policy=policy,
            evaluated_at=evaluated_at,
        )

        if args.candidate:

            result = {
                "assessment": decision.to_dict(),
                "certificate_candidate":
                    build_certificate_candidate(
                        decision
                    ),
            }

            print(
                json.dumps(
                    result,
                    ensure_ascii=False,
                    indent=2,
                    allow_nan=False,
                )
            )

        elif args.json_output:

            print(
                json.dumps(
                    decision.to_dict(),
                    ensure_ascii=False,
                    indent=2,
                    allow_nan=False,
                )
            )

        else:

            print_decision(
                decision
            )

        if decision.decision_status == "rejected":

            return 1

        if decision.decision_status == "deferred":

            return 2

        return 0

    except (
        GateEvaluationError,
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


if __name__ == "__main__":

    sys.exit(main())
