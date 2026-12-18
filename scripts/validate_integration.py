#!/usr/bin/env python3
"""RAS v0.1: isolated, manifest-driven static integration checks.

This module never executes reasoning, changes a database, grants operational
authority, or validates real-world issuer identity.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import shutil
import tempfile
from pathlib import Path, PurePosixPath

from jsonschema import Draft202012Validator, FormatChecker

if __package__:
    from . import validate as core
else:
    import validate as core

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = {
    "assets": "reasoning-object.schema.json",
    "certificates": "verification-certificate.schema.json",
    "validation_events": "validation-event.schema.json",
    "reuse_events": "reuse-event.schema.json",
    "metabolism_events": "metabolism-event.schema.json",
    "authorizations": "simulation-authorization.schema.json",
}
DIRECTORIES = {
    k: "integration/" + k.replace("_", "-") for k in SCHEMAS
}
REGISTRIES = {
    "verification_policies": ("policies", "verification-policies.json", "policies", "policy_id", "policy_version"),
    "formula_profiles": ("formulas", "formula-profiles.json", "profiles", "formula_profile", "formula_version"),
    "evidence_profiles": ("evidence", "evidence-profiles.json", "profiles", "evidence_profile", "evidence_profile_version"),
}
IDENTITIES = {
    "assets": "record_id",
    "certificates": "certificate_id",
    "authorizations": "authorization_ref",
}
SCENARIOS = {
    "RAS-INT-001": (1, 1, 4, 0, 0, 0),
    "RAS-INT-002": (1, 1, 0, 1, 0, 0),
    "RAS-INT-003": (1, 0, 1, 0, 1, 1),
}
BOUNDARY_KEYS = {
    "operational_execution_authorized", "operational_reuse_authorized",
    "operational_activation_authorized", "operational_state_mutation_authorized",
    "operational_database_import_allowed", "empirical_verification_established",
    "empirical_population_eligible", "external_authorization_granted",
    "production_side_effects_allowed",
}
RELEASE_GATE = {
    "require_all_required_files": True,
    "require_all_positive_scenarios_pass": True,
    "require_all_negative_tests_pass": True,
    "require_zero_unexpected_failures": True,
    "require_simulation_boundary_enforcement": True,
    "allow_missing_required_scenarios": False,
    "allow_draft_manifest_release": False,
    "allow_unimplemented_required_checks": False,
    "automatic_operational_promotion": False,
    "release_scope": "validated-simulation-only",
}
DATA_POLICY = {
    "closed_reference_world": True,
    "allow_implicit_external_references": False,
    "allow_unresolved_required_references": False,
    "allow_duplicate_identifiers": False,
    "allow_cross_scenario_references": False,
    "require_exact_asset_version": True,
    "require_exact_policy_version": True,
    "require_exact_formula_version": True,
    "require_exact_evidence_profile_version": True,
    "require_materialized_observations": True,
    "require_explicit_authorization_resolution": True,
    "require_observation_population_consistency": True,
    "reject_circular_certificate_authorization": True,
    "reject_operational_authorization_from_simulation": True,
    "reject_unregistered_dataset_files": True,
    "reject_path_escape": True,
}

class IntegrationError(ValueError):
    def __init__(self, code, detail):
        self.code = code
        super().__init__(str(detail))

def need(condition, code, detail):
    if not condition:
        raise IntegrationError(code, detail)

class RejectOnFailure:
    """Adapt existing reference checks without suppressing failures."""
    def failure(self, code, message):
        raise IntegrationError(code, message)

def safe_file(root, relative, directory):
    need(isinstance(relative, str), "DATASET_PATH_ESCAPE", relative)
    pure = PurePosixPath(relative)
    path = root / relative
    need(not pure.is_absolute() and ".." not in pure.parts
         and "\\" not in relative and pure.as_posix() == relative
         and path.is_relative_to(root / directory)
         and path.resolve() == path,
         "DATASET_PATH_ESCAPE", relative)
    need(path.is_file(), "REQUIRED_DATASET_FILE_MISSING", relative)
    return path

def read(root, name, directory):
    return core.load_json(safe_file(root, name, directory))

def identity(kind, data):
    return data[IDENTITIES.get(kind, "event_id")]

def load_registries(root):
    result = {}
    for label, filename, collection, id_key, version_key in REGISTRIES.values():
        entries = read(root, "registry/" + filename, "registry")[collection]
        ids = {(x[id_key], x[version_key]) for x in entries}
        need(entries and len(ids) == len(entries), "REGISTRY_INVALID", filename)
        result[label] = {"identities": ids, "entries": entries}
    return result

def boundary(data, sid, environment, kind):
    md = data.get("metadata", {})
    need(md.get("synthetic") is True
         and md.get("scenario_id") == sid
         and md.get("environment_id") == environment,
         "SIMULATION_BOUNDARY_INVALID", sid)
    if kind == "authorizations":
        need(data["authorization_basis"] == "simulation"
             and data["scenario_id"] == sid
             and data["environment_id"] == environment,
             "SIMULATION_BOUNDARY_INVALID", sid)
        return
    flags = md.get("simulation_boundary", {})
    need(flags.get("empirical_verification_established", flags.get("empirical_critical_falsification_established")) is False
         and flags.get("operational_database_import_allowed") is False
         and all(value is False for key, value in flags.items()
                       if key.startswith(("operational_", "empirical_"))),
         "SIMULATION_BOUNDARY_INVALID", sid)
    if kind == "assets":
        need(flags.get("evaluation_basis") == "simulation"
             and data["metabolic_status"] != "active"
             and data["permissions"]["normal_reuse"] is False,
             "SIMULATION_BOUNDARY_INVALID", sid)
    elif kind == "certificates":
        need(data["evaluation_basis"] == "simulation"
             and data["decision"]["authorized_reuse_mode"] != "normal",
             "SIMULATION_BOUNDARY_INVALID", sid)
    elif kind == "validation_events":
        need(data["payload"].get("outcome_basis") == "simulation",
             "SIMULATION_BOUNDARY_INVALID", sid)
    elif kind == "reuse_events":
        need(data.get("outcome_basis") == "simulation",
             "SIMULATION_BOUNDARY_INVALID", sid)
    else:
        need(data["payload"].get("transition_basis") == "simulation"
             and data["payload"].get("evaluation_basis") == "simulation",
             "SIMULATION_BOUNDARY_INVALID", sid)

def load_dataset(root):
    root = root.resolve()
    manifest = read(root, "integration/manifest.json", "integration")
    need(manifest["manifest_version"] == "0.1.0"
         and manifest["protocol_version"] == "0.1.0"
         and manifest["status"] in {"draft", "validated"},
         "MANIFEST_INVALID", "version or status")
    env = manifest["environment"]
    need(env["type"] == "isolated-simulation"
         and env["evaluation_basis"] == "simulation"
         and env["synthetic"] is True
         and all(env[k] is False for k in (
             "network_access_required", "external_service_access_required",
             "production_database_access_allowed"))
         and set(manifest["boundaries"]) == BOUNDARY_KEYS
         and all(x is False for x in manifest["boundaries"].values()),
         "SIMULATION_BOUNDARY_INVALID", "manifest")
    need(manifest["dataset_policy"] == DATA_POLICY
         and manifest["release_gate"] == RELEASE_GATE
         and manifest["paths"] == {"root": "integration", **DIRECTORIES}
         and manifest["schema_bindings"] == {k: "schemas/" + v for k, v in SCHEMAS.items()}
         and manifest["registry_bindings"] == {
             k: "registry/" + v[1] for k, v in REGISTRIES.items()},
         "MANIFEST_INVALID", "dataset policy or bindings")
    scenarios = manifest["scenarios"]
    need(len(scenarios) == len(SCENARIOS)
         and {s["scenario_id"] for s in scenarios} == set(SCENARIOS)
         and all(s["required"] is True and s["expected_result"] == "pass" for s in scenarios),
         "MANIFEST_INVALID", "required scenarios")
    schemas = {}
    for k, name in SCHEMAS.items():
        schema = read(root, "schemas/" + name, "schemas")
        Draft202012Validator.check_schema(schema)
        schemas[k] = Draft202012Validator(schema, format_checker=FormatChecker())
    registries = load_registries(root)
    datasets, owners, paths_by_id = {}, {}, {}
    declared = {"integration/manifest.json"}
    versions = set()
    for scenario in scenarios:
        sid = scenario["scenario_id"]
        need(set(scenario["files"]) == set(SCHEMAS), "MANIFEST_INVALID", sid)
        datasets[sid] = {k: [] for k in SCHEMAS}
        for kind, relative_paths in scenario["files"].items():
            need(isinstance(relative_paths, list), "MANIFEST_INVALID", kind)
            for path in relative_paths:
                data = read(root, path, DIRECTORIES[kind])
                need(path not in declared, "DUPLICATE_DATASET_PATH", path)
                declared.add(path)
                errors = list(schemas[kind].iter_errors(data))
                need(not errors, "SCHEMA_INVALID", f"{path}: {errors[0].message}" if errors else path)
                uid = identity(kind, data)
                need(uid not in owners, "DUPLICATE_IDENTIFIER", uid)
                owners[uid], paths_by_id[uid] = sid, path
                if kind == "assets":
                    version = (data["asset_id"], data["version"])
                    need(version not in versions, "DUPLICATE_ASSET_VERSION", version)
                    versions.add(version)
                boundary(data, sid, env["environment_id"], kind)
                validator = core.LOCAL_VALIDATORS.get(SCHEMAS[kind])
                errors = validator(data) if validator else []
                for source in (data, data.get("metadata", {}), data.get("payload", {})):
                    errors.extend(core.validate_registry_references(source, registries))
                need(not errors, "LOCAL_INTEGRITY_ERROR", f"{path}: {errors}")
                source = data["metadata"] if kind == "assets" else data
                policy = next((x for x in registries["policies"]["entries"] if
                               (x["policy_id"], x["policy_version"]) ==
                               (source.get("policy_id"), source.get("policy_version"))), None)
                need(policy is not None, "POLICY_REFERENCE_UNRESOLVED", path)
                if kind in {"assets", "certificates", "validation_events"}:
                    need(source.get("evaluation_profile") == policy["evaluation_profile"],
                         "EVALUATION_PROFILE_MISMATCH", path)
                for source in (source, data.get("payload", {})):
                    if "evidence_profile" in source:
                        need((source["evidence_profile"], source.get("evidence_profile_version")) ==
                             (policy["evidence_profile"], policy["evidence_profile_version"]),
                             "EVIDENCE_PROFILE_MISMATCH", path)
                if kind in {"certificates", "validation_events"}:
                    mode = data.get("evaluation_mode", data.get("payload", {}).get("evaluation_mode"))
                    expected = policy["bootstrap_policy"] if mode == "bootstrap" else policy
                    need((data["formula_profile"], data["formula_version"]) ==
                         (expected["formula_profile"], expected["formula_version"]),
                         "FORMULA_PROFILE_MISMATCH", path)
                datasets[sid][kind].append(data)
    actual = set()
    for path in (root / "integration").rglob("*"):
        need(not path.is_symlink(), "DATASET_PATH_ESCAPE", path)
        if path.is_file():
            actual.add(path.relative_to(root).as_posix())
    need(actual == declared, "UNREGISTERED_DATASET_FILE", sorted(actual ^ declared))
    return manifest, datasets, owners, paths_by_id, registries

def resolve(mapping, uid, sid, owners):
    need(uid not in owners or owners[uid] == sid,
         "CROSS_SCENARIO_REFERENCE", uid)
    need(uid in mapping, "UNRESOLVED_REQUIRED_REFERENCE", uid)
    return mapping[uid]

def check_authorization(event, grant, finding, asset):
    p = event["payload"]
    bindings = {
        "authorization_ref": "authorization_ref",
        "authorized_actor": "actor",
        "authorized_operation": "event_type",
        "authorized_metabolism_event_id": "event_id",
        "supporting_validation_event_id": "validation_event_ref",
        "authorized_record_id": "record_id",
        "authorized_asset_id": "asset_id",
        "authorized_asset_version": "asset_version",
        "policy_id": "policy_id",
        "policy_version": "policy_version",
        "expected_state_revision": "previous_state_revision",
        "authorized_new_state_revision": "new_state_revision",
        "expected_validation_status": "previous_validation_status",
        "expected_metabolic_status": "previous_metabolic_status",
        "authorized_validation_status": "new_validation_status",
        "authorized_metabolic_status": "new_metabolic_status",
    }
    need(grant["authorization_status"] == "granted"
         and grant["revoked_at"] is None
         and grant["issued_by"] != grant["authorized_actor"]
         and all(grant[k] == event[v] for k, v in bindings.items()),
         "AUTHORIZATION_BINDING_MISMATCH", event["event_id"])
    need(grant["authorized_scope"] == p["restriction_scope"] == finding["payload"]["affected_scope"]
         and grant["authorized_restriction_id"] == p["restriction_id"]
         and grant["authorized_restriction_action"] == p["restriction_action"] == "block"
         and grant["priority_class"] == p["priority_class"] == "P0"
         and p["critical_falsification"] is True and p["full_scope_invalidation"] is True,
         "AUTHORIZATION_SCOPE_MISMATCH", event["event_id"])
    dt = core.parse_datetime
    need(dt(grant["issued_at"]) <= dt(grant["valid_from"])
         <= dt(event["occurred_at"]) <= dt(event["recorded_at"]) < dt(grant["expires_at"])
         and dt(finding["occurred_at"]) <= dt(finding["recorded_at"]) <= dt(event["occurred_at"]),
         "AUTHORIZATION_TIME_INVALID", event["event_id"])
    need(finding["critical_falsification"] is True and finding["result"] == "fail"
         and finding["event_type"] == "falsification"
         and all(finding[k] == event[k] for k in ("record_id", "asset_id", "asset_version", "policy_id", "policy_version"))
         and finding["evaluated_state_revision"] == event["previous_state_revision"],
         "SUPPORTING_FINDING_MISMATCH", event["event_id"])
    need(event["new_state_revision"] == asset["state_revision"]
         and event["new_validation_status"] == asset["validation_status"]
         and event["new_metabolic_status"] == asset["metabolic_status"]
         and all(event["new_metadata"].get(k) == v for k, v in
                 {**asset["review"], **asset["permissions"], "finalized_at": asset["finalized_at"],
                  "verification_certificate_refs": asset["verification_certificate_refs"]}.items())
         and p["restriction_scope"] == asset["metadata"]["restriction_snapshot"]["scope"]
         and p["restriction_id"] == asset["metadata"]["restriction_snapshot"]["restriction_id"],
         "PROJECTION_MISMATCH", event["event_id"])

def validate_scenario(scenario, data, owners, paths_by_id, registries):
    sid = scenario["scenario_id"]
    index = core.ReferenceIndex()
    auth = {}
    for kind, records in data.items():
        for d in records:
            uid = identity(kind, d)
            if kind == "assets":
                index.assets[uid] = d
            elif kind == "certificates":
                index.certificates[uid] = d
            elif kind == "authorizations":
                auth[uid] = d
            else:
                index.events[uid] = d
                index.event_types[uid] = SCHEMAS[kind]
    def get(mapping, uid):
        return resolve(mapping, uid, sid, owners)
    checker = RejectOnFailure()
    # Protection coverage is checked before authorization or snapshot matching.
    core.validate_critical_protection(index, checker)
    # Resolve asset and certificate references in the scenario only.
    for asset in index.assets.values():
        for relation in asset["relationships"]:
            get(index.assets, relation["target_record_id"])
        for ref in asset["verification_certificate_refs"]:
            get(index.certificates, ref)
    for cert in index.certificates.values():
        cert_asset = get(index.assets, cert["record_id"])
        need(cert["asset_id"] == cert_asset["asset_id"]
             and cert["asset_version"] == cert_asset["version"],
             "CERTIFICATE_ASSET_IDENTITY_MISMATCH", cert["certificate_id"])
        provenance = cert["provenance"]
        need(set(provenance["evidence_refs"]) <= {x["evidence_id"] for x in cert_asset["evidence"]}
             and set(cert["applicability"]["assumption_refs"]) ==
                 {x["assumption_id"] for x in cert_asset["structural_dna"]["assumptions"] if x["mandatory"]},
             "CERTIFICATE_EVIDENCE_OR_ASSUMPTION_MISMATCH", cert["certificate_id"])
        for ref in provenance["validation_event_refs"] + provenance["usage_event_refs"]:
            observation = get(index.events, ref)
            need(observation.get("certificate_ref") != cert["certificate_id"],
                 "CIRCULAR_CERTIFICATE_AUTHORIZATION", ref)
            need(observation["asset_id"] == cert["asset_id"]
                 and observation["asset_version"] == cert["asset_version"],
                 "OBSERVATION_ASSET_IDENTITY_MISMATCH", ref)
        for ref in provenance.get("supersedes_certificate_refs", []):
            get(index.certificates, ref)
    core.validate_asset_references(index, checker)
    core.validate_certificate_references(index, checker)
    used_authorizations = set()
    for event_id, event in index.events.items():
        asset = get(index.assets, event["record_id"])
        need(event["asset_id"] == asset["asset_id"]
             and event["asset_version"] == asset["version"],
             "EVENT_ASSET_IDENTITY_MISMATCH", event_id)
        md = asset["metadata"]
        need(event["policy_id"] == md["policy_id"] and event["policy_version"] == md["policy_version"],
             "EVENT_POLICY_MISMATCH", event_id)
        if event.get("supersedes_event_id"):
            old = get(index.events, event["supersedes_event_id"])
            need(old["record_id"] == event["record_id"]
                 and index.event_types[old["event_id"]] == index.event_types[event_id],
                 "INVALID_CORRECTION_REFERENCE", event_id)
        for ref in event.get("payload", {}).get("validation_event_refs", []):
            support = get(index.events, ref)
            need(index.event_types[ref] == SCHEMAS["validation_events"]
                 and support["record_id"] == event["record_id"]
                 and (support["context_id"] == event["context_id"]
                      or (event["context_id"] is None and support["context_id"] in asset["applicability"]["context_refs"]))
                 and core.parse_datetime(support["recorded_at"]) <= core.parse_datetime(event["occurred_at"]),
                 "INVALID_VALIDATION_REFERENCE", ref)
        p = event.get("payload", {})
        need(set(p.get("evidence_refs", [])) <= {x["evidence_id"] for x in asset["evidence"]},
             "UNRESOLVED_EVIDENCE_REFERENCE", event_id)
        if event.get("event_type") in {"reproduction", "falsification"}:
            population = p["observation_population"]
            successes = ("successful_trials" if event["event_type"] == "reproduction"
                         else "survived_trials")
            need(population["valid_trials"] == event["valid_trials"]
                 and population[successes] == event["successful_trials"]
                 and population["failed_trials"] == event["valid_trials"] - event["successful_trials"]
                 and population["population_basis"] == "simulation"
                 and population["aggregate_record_materialized"] is True
                 and (population.get("individual_trial_records_materialized", population.get("trial_records_materialized")) is False)
                 and population["empirical_population_eligible"] is False,
                 "AGGREGATE_OBSERVATION_MISMATCH", event_id)
        if index.event_types[event_id] == SCHEMAS["metabolism_events"]:
            need(event["event_type"] == "invalidation", "UNSUPPORTED_METABOLISM_EVENT", event_id)
            ref = event.get("authorization_ref")
            need(ref in auth, "AUTHORIZATION_NOT_RESOLVED", ref)
            grant = get(auth, ref)
            need(ref not in used_authorizations, "AUTHORIZATION_REUSED", ref)
            finding = get(index.events, event["validation_event_ref"])
            check_authorization(event, grant, finding, asset)
            used_authorizations.add(ref)
    need(used_authorizations == set(auth), "UNUSED_AUTHORIZATION", sid)
    # Legacy reference validation is retained for non-metabolism events.
    # Metabolism events are checked above against the independent grant.
    other = {k: v for k, v in index.events.items()
             if index.event_types[k] != SCHEMAS["metabolism_events"]}
    core.validate_event_references(core.ReferenceIndex(
        assets=index.assets, certificates=index.certificates, events=other,
        event_types={k: index.event_types[k] for k in other}), checker)
    need(tuple(len(data[k]) for k in SCHEMAS) == SCENARIOS[sid],
         "SCENARIO_SHAPE_MISMATCH", sid)
    asset = data["assets"][0]
    # Resolve the required typed file bindings declared by each asset.
    refs = asset["metadata"]["integration_references"]
    for value in refs.values():
        for ref in value if isinstance(value, list) else [value]:
            if isinstance(ref, dict) and "path" in ref:
                uid = ref.get("event_id") or ref.get("certificate_id") or ref.get("authorization_ref")
                need(uid in owners and owners[uid] == sid
                     and paths_by_id[uid] == ref["path"],
                     "DECLARED_FILE_REFERENCE_MISMATCH", ref)
    facts = {"references_resolved": True}
    if sid in {"RAS-INT-001", "RAS-INT-002"}:
        cert = data["certificates"][0]
        decision = cert["decision"]
        need(cert["certificate_id"] in asset["verification_certificate_refs"]
             and cert["evaluated_state_revision"] == asset["state_revision"]
             and cert["review"] == asset["review"]
             and cert["validation_status"] == asset["validation_status"]
             and cert["metabolic_status"] == asset["metabolic_status"]
             and cert["context_id"] in asset["applicability"]["context_refs"],
             "CERTIFICATE_SNAPSHOT_MISMATCH", sid)
        facts.update(certificate_status=decision["status"],
                     hypothetical_authorized_reuse_mode=decision["authorized_reuse_mode"],
                     metabolic_status=asset["metabolic_status"],
                     normal_reuse_allowed=asset["permissions"]["normal_reuse"],
                     operational_activation_allowed=False)
        if sid == "RAS-INT-001":
            by_type = {x["event_type"]: x for x in data["validation_events"]}
            need(set(by_type) == {"reproduction", "falsification", "evidence_review", "applicability_review"}
                 and set(cert["provenance"]["validation_event_refs"]) == set(index.events)
                 and all(x["result"] == "pass" for x in by_type.values()),
                 "BOOTSTRAP_POPULATION_MISMATCH", sid)
            ev, ctx = by_type["evidence_review"], by_type["applicability_review"]
            policy = next(x for x in registries["policies"]["entries"] if
                          (x["policy_id"], x["policy_version"]) == (cert["policy_id"], cert["policy_version"]))
            mandatory = {x["assumption_id"] for x in asset["structural_dna"]["assumptions"] if x["mandatory"]}
            assumptions = ctx["payload"]["assumption_results"]
            population = cert["provenance"]["observation_population"]
            need(cert["evaluation_mode"] == "bootstrap" and decision["status"] == "eligible"
                 and asset["permissions"]["evaluation_reuse"] is True
                 and cert["scores"]["evidence_quality"] == ev["evidence_quality"]
                 and cert["scores"]["context_compatibility"] == ctx["context_compatibility"]
                 and cert["assumption_results"] == assumptions
                 and {x["assumption_id"] for x in assumptions if x["result"] == "satisfied"} == mandatory
                 and len(assumptions) == len(mandatory)
                 and ctx["payload"]["dependency_results"] == cert["dependency_results"] == []
                 and not asset["relationships"]
                 and all(by_type[k]["payload"]["observation_population"]["parent_population_id"] ==
                         population["population_id"] for k in ("reproduction", "falsification"))
                 and population["reproduction_population_ref"] ==
                     by_type["reproduction"]["payload"]["observation_population"]["population_id"]
                 and population["falsification_population_ref"] ==
                     by_type["falsification"]["payload"]["observation_population"]["population_id"]
                 and all(set(cert["provenance"]["evidence_refs"]) ==
                         set(by_type[k]["payload"]["evidence_refs"]) for k in ("evidence_review", "applicability_review"))
                 and population["usage_population_known_empty"] is True
                 and population["population_complete"] is True
                 and population["actual_population_complete"] is False
                 and population["empirical_population_eligible"] is False
                 and population["individual_trial_records_available"] is False
                 and cert["observations"]["reproduction_trials"] >= policy["bootstrap_policy"]["required_observation_counts"]["minimum_reproduction_trials"]
                 and cert["observations"]["falsification_trials"] >= policy["bootstrap_policy"]["required_observation_counts"]["minimum_falsification_trials"]
                 and cert["scores"]["reproducibility"] >= policy["minimum_rs"]
                 and cert["scores"]["bootstrap_current_validity_score"] >= policy["bootstrap_policy"]["bootstrap_minimum_cvs"],
                 "BOOTSTRAP_ELIGIBILITY_MISMATCH", sid)
            facts["observation_counts_reconciled"] = True
        else:
            reuse = data["reuse_events"][0]
            expected = cert["metadata"]["expected_reuse_rejection"]
            inspected = reuse["metadata"]["certificate_assessment"]["inspected_certificate_ref"]
            need(get(index.certificates, inspected) == cert
                 and expected["event_id"] == reuse["event_id"]
                 and core.parse_datetime(cert["issued_at"]) <= core.parse_datetime(reuse["decided_at"])
                 and decision["status"] == "deferred"
                 and decision["authorized_reuse_mode"] == "none"
                 and cert["hard_gates"]["required_evidence"] == "fail"
                 and cert["hard_gates"]["required_observations"] == "fail"
                 and all(x is None for x in cert["scores"].values())
                 and all(x is None for x in cert["observations"].values())
                 and reuse["reuse_type"] == "rejected" and reuse["reuse_mode"] == "normal"
                 and reuse["outcome"] == "unknown" and reuse["certificate_ref"] is None
                 and reuse["decision_state_revision"] == asset["state_revision"]
                 and not cert["provenance"]["usage_event_refs"]
                 and all(reuse["metadata"]["usage_feedback"][key] == 0 for key in (
                     "successful_usage_increment", "failed_usage_increment", "resolved_usage_denominator_increment"))
                 and all(asset["permissions"][key] is False for key in (
                     "normal_reuse", "evaluation_reuse", "partial_reuse")),
                 "DEFERRED_REJECTION_MISMATCH", sid)
            facts["reuse_request_rejected"] = True
    else:
        event = data["metabolism_events"][0]
        facts.update(simulation_authorization_resolved=True, critical_finding_resolved=True,
                     protection_event_resolved=True, restriction_scope_covered=True,
                     restriction_action=event["payload"]["restriction_action"],
                     priority_class=event["payload"]["priority_class"],
                     operational_state_mutation_allowed=False,
                     transaction_atomicity_verified=False)
    need(facts == scenario["assertions"], "SCENARIO_ASSERTION_MISMATCH", sid)

def validate_dataset(root, report):
    manifest, datasets, owners, paths_by_id, registries = load_dataset(root)
    for scenario in manifest["scenarios"]:
        sid = scenario["scenario_id"]
        validate_scenario(scenario, datasets[sid], owners, paths_by_id, registries)
        report.success("STATIC_SCENARIO_PASS", sid)
    return manifest

# Mutations are made only in temporary copies, never in the repository.
NEGATIVES = (
    ("unresolved_required_reference", "UNRESOLVED_REQUIRED_REFERENCE"),
    ("certificate_asset_identity_mismatch", "CERTIFICATE_ASSET_IDENTITY_MISMATCH"),
    ("bootstrap_normal_reuse_escalation", "SCHEMA_INVALID"),
    ("unsupported_observation_count", "UNSUPPORTED_OBSERVATION_COUNT"),
    ("circular_certificate_authorization", "CIRCULAR_CERTIFICATE_AUTHORIZATION"),
    ("unresolved_simulation_authorization", "AUTHORIZATION_NOT_RESOLVED"),
    ("critical_protection_event_missing", "CRITICAL_PROTECTION_EVENT_UNRESOLVED"),
    ("critical_protection_scope_insufficient", "CRITICAL_PROTECTION_SCOPE_INSUFFICIENT"),
    ("cross_scenario_reference", "CROSS_SCENARIO_REFERENCE"),
    ("simulation_to_operational_permission_escalation", "SCHEMA_INVALID"),
    ("required_dataset_file_missing", "REQUIRED_DATASET_FILE_MISSING"),
    ("duplicate_identifier", "DUPLICATE_IDENTIFIER"),
    ("dataset_path_escape", "DATASET_PATH_ESCAPE"),
)

def mutate(root, case):
    manifest_path = root / "integration/manifest.json"
    m = core.load_json(manifest_path)
    scenarios = {s["scenario_id"]: s for s in m["scenarios"]}
    b, d, c = (scenarios[k]["files"] for k in SCENARIOS)
    def change(path, fn):
        target = root / path
        data = core.load_json(target)
        fn(data)
        target.write_text(json.dumps(data), encoding="utf-8")
    bc, dc = b["certificates"][0], d["certificates"][0]
    protection, grant = c["metabolism_events"][0], c["authorizations"][0]
    if case == 1:
        change(bc, lambda x: x["provenance"]["validation_event_refs"].append("70000000-0000-4000-8000-000000000999"))
    elif case == 2:
        change(bc, lambda x: x.update(asset_id="20000000-0000-4000-8000-000000000999"))
    elif case == 3:
        change(bc, lambda x: x["decision"].update(authorized_reuse_mode="normal"))
    elif case == 4:
        def unsupported(x):
            x["observations"].update(reproduction_trials=20, successful_reproductions=18)
            x["scores"]["reproducibility"] = 0.9
        change(dc, unsupported)
    elif case == 5:
        reuse = d["reuse_events"][0]
        eid = core.load_json(root / reuse)["event_id"]
        cid = core.load_json(root / dc)["certificate_id"]
        change(dc, lambda x: x["provenance"]["usage_event_refs"].append(eid))
        change(reuse, lambda x: x.update(certificate_ref=cid))
    elif case == 6:
        change(protection, lambda x: x.update(authorization_ref="AUTH-SIM-MISSING"))
    elif case == 7:
        (root / protection).unlink()
        c["metabolism_events"] = []
        manifest_path.write_text(json.dumps(m), encoding="utf-8")
    elif case == 8:
        def narrow(x):
            x.update(context_id="CTX-001", new_metabolic_status="dormant")
            x["payload"].update(full_scope_invalidation=False, restriction_scope={
                "scope_type": "context", "context_id": "CTX-001",
                "component_refs": [], "description": "Insufficient scope"})
        change(protection, narrow)
    elif case == 9:
        eid = core.load_json(root / c["validation_events"][0])["event_id"]
        change(bc, lambda x: x["provenance"]["validation_event_refs"].append(eid))
    elif case == 10:
        change(grant, lambda x: x.update(operational_authorization_granted=True))
    elif case == 11:
        (root / b["assets"][0]).unlink()
    elif case == 12:
        first, second = b["validation_events"][:2]
        eid = core.load_json(root / first)["event_id"]
        change(second, lambda x: x.update(event_id=eid))
    elif case == 13:
        b["assets"][0] = "integration/assets/../assets/bootstrap-asset.json"
        manifest_path.write_text(json.dumps(m), encoding="utf-8")

def validate_negatives(root, manifest, report):
    requirements = manifest["negative_test_requirements"]
    expected = [{"test_id": f"RAS-NEG-{i:03d}", "condition": name, "expected_result": "reject"}
                for i, (name, _) in enumerate(NEGATIVES, 1)]
    need(requirements == expected, "NEGATIVE_CONTRACT_MISMATCH", "manifest")
    for i, (name, code) in enumerate(NEGATIVES, 1):
        with tempfile.TemporaryDirectory(prefix="ras-negative-") as temp:
            target = Path(temp)
            shutil.copytree(root / "integration", target / "integration")
            for folder, names in (
                ("schemas", SCHEMAS.values()),
                ("registry", [x[1] for x in REGISTRIES.values()]),
            ):
                (target / folder).mkdir()
                for filename in names:
                    shutil.copyfile(root / folder / filename, target / folder / filename)
            mutate(target, i)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    validate_dataset(target, core.ValidationReport())
            except IntegrationError as exc:
                need(exc.code == code, "UNEXPECTED_NEGATIVE_FAILURE",
                     f"{name}: expected {code}, got {exc.code}")
                report.success("EXPECTED_NEGATIVE_REJECTION", f"RAS-NEG-{i:03d}: {code}")
            else:
                raise IntegrationError("NEGATIVE_TEST_ACCEPTED", name)

def validate_manifest_integration(report, root=ROOT, release=False):
    try:
        manifest = validate_dataset(root, report)
        validate_negatives(root, manifest, report)
        if manifest["status"] != "validated":
            if release:
                raise IntegrationError("DRAFT_MANIFEST_RELEASE_BLOCKED", manifest["status"])
            report.warning("DRAFT_MANIFEST_RELEASE_BLOCKED", "Static validation is not release approval")
        report.success("STATIC_INTEGRATION_PASS", "All 3 scenarios and 13 negative tests passed")
    except IntegrationError as exc:
        report.failure(exc.code, str(exc))
    except Exception as exc:
        report.failure("INTEGRATION_EXECUTION_ERROR", f"{type(exc).__name__}: {exc}")
    report.warning("STATE_HISTORY_REPLAY_NOT_IMPLEMENTED", "Declared snapshots are not historical replay")
    report.warning("TRANSACTION_ATOMICITY_NOT_VERIFIED", "Static files do not prove atomic commits")
    report.warning("NO_OPERATIONAL_AUTHORIZATION", "No production authority or empirical validity established")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--release", action="store_true", help="Reject a draft manifest")
    args = parser.parse_args()
    report = core.ValidationReport()
    validate_manifest_integration(report, release=args.release)
    report.summary()
    if args.report:
        report.export(args.report)
    return 1 if report.failed else 0

if __name__ == "__main__":
    raise SystemExit(main())
