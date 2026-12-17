#!/usr/bin/env python3

"""
Reasoning Asset Store (RAS)
Reasoning Lineage and Dependency Tests

Version: 0.1.0
Organization: Kazene Research Institute

Coverage:
    - Reasoning asset identity
    - Content version selection
    - Historical lineage preservation
    - Direct and transitive dependencies
    - Dependency closure
    - Circular relationship detection
    - Mixed dependency and derivation cycles
    - Missing relationship targets
    - Dependency invalidation propagation
    - Scoped restriction propagation
    - Runtime dependency boundaries
    - Deterministic discovery
    - Read-only evaluation

Principles:
    - A record identifies an exact content version.
    - Historical lineage is not runtime dependency.
    - New versions do not silently replace dependencies.
    - Invalidated dependencies block affected reuse.
    - Unknown dependencies defer eligibility.
    - Search results do not authorize reuse.

All runtime eligibility tests use synthetic data.

No test modifies repository files, issues certificates,
or performs operational state transitions.
"""

from __future__ import annotations

import copy
import io
import sys
import unittest

from contextlib import redirect_stdout
from dataclasses import replace
from pathlib import Path
from uuid import UUID


# ============================================================
# Repository configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

EXAMPLE_DIR = ROOT / "examples"

TEST_DIR = ROOT / "tests"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

if str(TEST_DIR) not in sys.path:
    sys.path.insert(0, str(TEST_DIR))


from scripts.validate import (
    load_json,
    validate_graph,
    validate_reasoning_object,
    validate_asset_references,
    ReferenceIndex,
    ValidationReport,
)

from scripts.search import (
    AssetRecord,
    SearchFilters,
    SearchError,
    related_records,
    select_latest_versions,
    select_version_population,
    search_assets,
)

from scripts.evaluate_reuse import (
    evaluate_reuse,
    RepositoryIndex,
)

from test_reuse import (
    ReuseTestCase as _ReuseTestCase,
    build_runtime,
    RECORD_ID,
    ASSET_ID,
    CERTIFICATE_ID,
    DEPENDENCY_RECORD_ID,
    DEPENDENCY_ASSET_ID,
    DEPENDENCY_CERTIFICATE_ID,
    CONTEXT_ID,
)


# ============================================================
# Synthetic identifiers
# ============================================================

RECORD_A = (
    "10000000-0000-4000-8000-000000000101"
)

RECORD_B = (
    "10000000-0000-4000-8000-000000000102"
)

RECORD_C = (
    "10000000-0000-4000-8000-000000000103"
)

RECORD_D = (
    "10000000-0000-4000-8000-000000000104"
)

RECORD_A_V2 = (
    "10000000-0000-4000-8000-000000000105"
)

RECORD_MISSING = (
    "10000000-0000-4000-8000-000000000199"
)

ASSET_A = (
    "20000000-0000-4000-8000-000000000101"
)

ASSET_B = (
    "20000000-0000-4000-8000-000000000102"
)

ASSET_C = (
    "20000000-0000-4000-8000-000000000103"
)

ASSET_D = (
    "20000000-0000-4000-8000-000000000104"
)


# ============================================================
# Synthetic lineage fixtures
# ============================================================

def relationship(
    target_record_id: str,
    relation: str = "depends_on",
) -> dict:

    return {
        "target_record_id": target_record_id,
        "relation": relation,
    }


def build_lineage_asset(
    record_id: str,
    asset_id: str,
    title: str,
    version: int = 1,
    relationships: list[dict] | None = None,
) -> dict:

    data = copy.deepcopy(
        load_json(
            EXAMPLE_DIR / "reasoning.json"
        )
    )

    data.update({
        "record_id": record_id,
        "asset_id": asset_id,
        "version": version,
        "title": title,
        "relationships": copy.deepcopy(
            relationships or []
        ),
        "validation_status": "candidate",
        "metabolic_status": "dormant",
        "state_revision": 1,
        "verification_certificate_refs": [],
    })

    data["review"].update({
        "review_required": True,
        "last_verified_at": None,
        "review_due_at": None,
    })

    data["permissions"].update({
        "normal_reuse": False,
        "evaluation_reuse": True,
        "partial_reuse": True,
        "attribution_required": True,
    })

    data["metadata"] = {
        "synthetic": True,
        "fixture_type": "lineage-unit-test",
        "operational_admission_allowed": False,
    }

    return data


def build_lineage_population() -> dict[str, AssetRecord]:

    documents = [
        build_lineage_asset(
            RECORD_A,
            ASSET_A,
            "Foundational Reasoning",
        ),

        build_lineage_asset(
            RECORD_B,
            ASSET_B,
            "Dependent Reasoning",
            relationships=[
                relationship(RECORD_A),
            ],
        ),

        build_lineage_asset(
            RECORD_C,
            ASSET_C,
            "Transitive Reasoning",
            relationships=[
                relationship(RECORD_B),
            ],
        ),

        build_lineage_asset(
            RECORD_D,
            ASSET_D,
            "Derived Reasoning",
            relationships=[
                relationship(
                    RECORD_A,
                    "derived_from",
                ),
            ],
        ),
    ]

    return {
        data["record_id"]: AssetRecord(
            data=data,
            source_file=(
                "synthetic/"
                + data["record_id"]
                + ".json"
            ),
        )
        for data in documents
    }


def build_combined_graph(
    assets: dict[str, AssetRecord],
) -> dict[str, list[str]]:

    """
    Combined dependency and derivation graph.

    Other semantic relationship types do not contribute
    edges to this particular acyclic graph.
    """

    return {
        record_id: [
            item["target_record_id"]
            for item in asset.data.get(
                "relationships", []
            )
            if item["relation"] in {
                "depends_on",
                "derived_from",
            }
        ]
        for record_id, asset in assets.items()
    }


def integration_report(
    assets: dict[str, AssetRecord],
) -> ValidationReport:

    index = ReferenceIndex(
        assets={
            record_id: asset.data
            for record_id, asset in assets.items()
        }
    )

    report = ValidationReport()

    with redirect_stdout(io.StringIO()):

        validate_asset_references(
            index,
            report,
        )

    return report


# ============================================================
# Shared lineage test case
# ============================================================

class LineageTestCase(unittest.TestCase):

    def setUp(self):

        self.assets = build_lineage_population()

        for record in self.assets.values():

            errors = validate_reasoning_object(
                record.data
            )

            self.assertFalse(
                errors,
                errors,
            )

    def add_new_version(self) -> AssetRecord:

        data = build_lineage_asset(
            RECORD_A_V2,
            ASSET_A,
            "Foundational Reasoning Version 2",
            version=2,
            relationships=[
                relationship(
                    RECORD_A,
                    "derived_from",
                )
            ],
        )

        record = AssetRecord(
            data=data,
            source_file="synthetic/version-2.json",
        )

        self.assets[record.record_id] = record

        return record

    def assert_graph_valid(self):

        errors = validate_graph(
            build_combined_graph(self.assets),
            "lineage",
        )

        self.assertFalse(
            errors,
            errors,
        )

    def assert_graph_invalid(self, expected: str):

        errors = validate_graph(
            build_combined_graph(self.assets),
            "lineage",
        )

        self.assertTrue(
            any(
                expected.lower() in error.lower()
                for error in errors
            ),
            errors,
        )


# ============================================================
# 1. Record and asset identity
# ============================================================

class TestLineageIdentity(LineageTestCase):

    def test_record_ids_are_valid_uuids(self):

        for record_id in self.assets:

            with self.subTest(record_id=record_id):

                self.assertEqual(
                    str(UUID(record_id)),
                    record_id,
                )

    def test_record_ids_are_unique(self):

        identities = [
            asset.record_id
            for asset in self.assets.values()
        ]

        self.assertEqual(
            len(identities),
            len(set(identities)),
        )

    def test_asset_version_pairs_are_unique(self):

        identities = [
            (asset.asset_id, asset.version)
            for asset in self.assets.values()
        ]

        self.assertEqual(
            len(identities),
            len(set(identities)),
        )

    def test_new_version_has_new_record_id(self):

        original = self.assets[RECORD_A]

        updated = self.add_new_version()

        self.assertNotEqual(
            original.record_id,
            updated.record_id,
        )

        self.assertEqual(
            original.asset_id,
            updated.asset_id,
        )

        self.assertEqual(
            original.version,
            1,
        )

        self.assertEqual(
            updated.version,
            2,
        )

    def test_new_version_preserves_original_content(self):

        before = copy.deepcopy(
            self.assets[RECORD_A].data
        )

        self.add_new_version()

        self.assertEqual(
            self.assets[RECORD_A].data,
            before,
        )

    def test_state_revision_is_not_content_version(self):

        original = self.assets[RECORD_A]

        changed = copy.deepcopy(
            original.data
        )

        changed["state_revision"] = 2
        changed["metabolic_status"] = "stale"

        self.assertEqual(
            changed["record_id"],
            original.record_id,
        )

        self.assertEqual(
            changed["version"],
            original.version,
        )

        self.assertNotEqual(
            changed["state_revision"],
            original.data["state_revision"],
        )

        # This is a representation test.
        # It does not authorize an actual state transition.


# ============================================================
# 2. Content version selection
# ============================================================

class TestVersionSelection(LineageTestCase):

    def test_latest_version_is_selected(self):

        self.add_new_version()

        selected = select_latest_versions(
            list(self.assets.values())
        )

        selected_ids = {
            asset.record_id
            for asset in selected
        }

        self.assertIn(
            RECORD_A_V2,
            selected_ids,
        )

        self.assertNotIn(
            RECORD_A,
            selected_ids,
        )

    def test_latest_population_has_one_version_per_asset(self):

        self.add_new_version()

        selected = select_latest_versions(
            list(self.assets.values())
        )

        identities = [
            asset.asset_id
            for asset in selected
        ]

        self.assertEqual(
            len(identities),
            len(set(identities)),
        )

    def test_all_versions_preserve_historical_records(self):

        self.add_new_version()

        selected = select_version_population(
            self.assets,
            asset_id=ASSET_A,
            all_versions=True,
        )

        self.assertEqual(
            {asset.record_id for asset in selected},
            {RECORD_A, RECORD_A_V2},
        )

    def test_exact_record_selection_preserves_old_version(self):

        self.add_new_version()

        selected = select_version_population(
            self.assets,
            record_id=RECORD_A,
        )

        self.assertEqual(
            len(selected),
            1,
        )

        self.assertEqual(
            selected[0].record_id,
            RECORD_A,
        )

    def test_exact_content_version_selection(self):

        self.add_new_version()

        selected = select_version_population(
            self.assets,
            asset_id=ASSET_A,
            version=1,
        )

        self.assertEqual(
            [asset.record_id for asset in selected],
            [RECORD_A],
        )

    def test_filter_does_not_fall_back_to_old_version(self):

        self.add_new_version()

        self.assets[RECORD_A_V2].data[
            "metabolic_status"
        ] = "stale"

        result = search_assets(
            assets=self.assets,
            asset_id=ASSET_A,
            filters=SearchFilters(
                metabolic_status="dormant"
            ),
        )

        self.assertEqual(
            result["total_matches"],
            0,
        )

    def test_explicit_history_search_can_find_old_version(self):

        self.add_new_version()

        self.assets[RECORD_A_V2].data[
            "metabolic_status"
        ] = "stale"

        result = search_assets(
            assets=self.assets,
            asset_id=ASSET_A,
            all_versions=True,
            filters=SearchFilters(
                metabolic_status="dormant"
            ),
        )

        self.assertEqual(
            result["total_matches"],
            1,
        )

        self.assertEqual(
            result["results"][0]["record_id"],
            RECORD_A,
        )


# ============================================================
# 3. Direct and transitive dependencies
# ============================================================

class TestDependencyTraversal(LineageTestCase):

    def test_direct_dependency(self):

        dependencies = related_records(
            self.assets[RECORD_B],
            self.assets,
            "depends_on",
        )

        self.assertEqual(
            dependencies,
            {RECORD_A},
        )

    def test_direct_traversal_excludes_indirect_dependencies(self):

        dependencies = related_records(
            self.assets[RECORD_C],
            self.assets,
            "depends_on",
            transitive=False,
        )

        self.assertEqual(
            dependencies,
            {RECORD_B},
        )

    def test_transitive_dependency_closure(self):

        dependencies = related_records(
            self.assets[RECORD_C],
            self.assets,
            "depends_on",
            transitive=True,
        )

        self.assertEqual(
            dependencies,
            {RECORD_A, RECORD_B},
        )

    def test_asset_without_dependency_has_empty_closure(self):

        dependencies = related_records(
            self.assets[RECORD_A],
            self.assets,
            "depends_on",
            transitive=True,
        )

        self.assertEqual(
            dependencies,
            set(),
        )

    def test_shared_dependency_is_not_counted_twice(self):

        self.assets[RECORD_D].data[
            "relationships"
        ] = [
            relationship(RECORD_B),
            relationship(RECORD_C),
        ]

        dependencies = related_records(
            self.assets[RECORD_D],
            self.assets,
            "depends_on",
            transitive=True,
        )

        self.assertEqual(
            dependencies,
            {
                RECORD_A,
                RECORD_B,
                RECORD_C,
            },
        )

    def test_missing_dependency_raises_search_error(self):

        self.assets[RECORD_B].data[
            "relationships"
        ] = [
            relationship(RECORD_MISSING)
        ]

        with self.assertRaises(SearchError):

            related_records(
                self.assets[RECORD_B],
                self.assets,
                "depends_on",
                transitive=True,
            )

    def test_new_version_does_not_replace_exact_dependency(self):

        self.add_new_version()

        dependencies = related_records(
            self.assets[RECORD_B],
            self.assets,
            "depends_on",
            transitive=True,
        )

        self.assertIn(
            RECORD_A,
            dependencies,
        )

        self.assertNotIn(
            RECORD_A_V2,
            dependencies,
        )


# ============================================================
# 4. Historical derivation
# ============================================================

class TestHistoricalLineage(LineageTestCase):

    def test_direct_derivation(self):

        ancestors = related_records(
            self.assets[RECORD_D],
            self.assets,
            "derived_from",
        )

        self.assertEqual(
            ancestors,
            {RECORD_A},
        )

    def test_derivation_is_not_runtime_dependency(self):

        dependencies = related_records(
            self.assets[RECORD_D],
            self.assets,
            "depends_on",
            transitive=True,
        )

        self.assertEqual(
            dependencies,
            set(),
        )

    def test_dependency_is_not_derivation(self):

        ancestors = related_records(
            self.assets[RECORD_B],
            self.assets,
            "derived_from",
            transitive=True,
        )

        self.assertEqual(
            ancestors,
            set(),
        )

    def test_transitive_derivation(self):

        self.assets[RECORD_C].data[
            "relationships"
        ] = [
            relationship(
                RECORD_D,
                "derived_from",
            )
        ]

        ancestors = related_records(
            self.assets[RECORD_C],
            self.assets,
            "derived_from",
            transitive=True,
        )

        self.assertEqual(
            ancestors,
            {RECORD_A, RECORD_D},
        )

    def test_new_version_preserves_derivation_reference(self):

        updated = self.add_new_version()

        ancestors = related_records(
            updated,
            self.assets,
            "derived_from",
            transitive=True,
        )

        self.assertIn(
            RECORD_A,
            ancestors,
        )

    def test_obsolete_ancestor_remains_discoverable(self):

        ancestor = self.assets[RECORD_A].data

        ancestor["validation_status"] = "rejected"
        ancestor["metabolic_status"] = "obsolete"

        result = search_assets(
            assets=self.assets,
            record_id=RECORD_A,
            filters=SearchFilters(
                metabolic_status="obsolete"
            ),
        )

        self.assertEqual(
            result["total_matches"],
            1,
        )

        self.assertIs(
            result["results"][0]["reuse_authorized"],
            False,
        )

    def test_obsolete_ancestor_does_not_erase_lineage(self):

        self.assets[RECORD_A].data[
            "metabolic_status"
        ] = "obsolete"

        ancestors = related_records(
            self.assets[RECORD_D],
            self.assets,
            "derived_from",
        )

        self.assertIn(
            RECORD_A,
            ancestors,
        )


# ============================================================
# 5. Circular relationship detection
# ============================================================

class TestCircularRelationships(LineageTestCase):

    def test_acyclic_graph_is_valid(self):

        self.assert_graph_valid()

    def test_self_dependency_is_invalid(self):

        self.assets[RECORD_A].data[
            "relationships"
        ] = [
            relationship(RECORD_A)
        ]

        self.assert_graph_invalid("cycle")

    def test_two_record_dependency_cycle(self):

        self.assets[RECORD_A].data[
            "relationships"
        ] = [
            relationship(RECORD_B)
        ]

        self.assert_graph_invalid("cycle")

    def test_three_record_dependency_cycle(self):

        self.assets[RECORD_A].data[
            "relationships"
        ] = [
            relationship(RECORD_C)
        ]

        self.assert_graph_invalid("cycle")

    def test_derivation_cycle(self):

        self.assets[RECORD_A].data[
            "relationships"
        ] = [
            relationship(
                RECORD_D,
                "derived_from",
            )
        ]

        self.assert_graph_invalid("cycle")

    def test_mixed_dependency_and_derivation_cycle(self):

        self.assets[RECORD_A].data[
            "relationships"
        ] = [
            relationship(
                RECORD_B,
                "derived_from",
            )
        ]

        # B depends on A.
        # A derives from B.
        # Neither isolated relation graph contains a cycle,
        # but their combined graph does.

        self.assert_graph_invalid("cycle")

    def test_non_root_cycle_is_detected_by_graph_validator(self):

        graph = {
            RECORD_A: [RECORD_B],
            RECORD_B: [RECORD_C],
            RECORD_C: [RECORD_B],
        }

        errors = validate_graph(
            graph,
            "dependency",
        )

        self.assertTrue(
            any(
                "cycle" in error.lower()
                for error in errors
            ),
            errors,
        )

    def test_diamond_graph_is_not_a_cycle(self):

        graph = {
            RECORD_A: [
                RECORD_B,
                RECORD_C,
            ],
            RECORD_B: [RECORD_D],
            RECORD_C: [RECORD_D],
            RECORD_D: [],
        }

        self.assertEqual(
            validate_graph(
                graph,
                "dependency",
            ),
            [],
        )

    def test_search_rejects_root_dependency_cycle(self):

        self.assets[RECORD_A].data[
            "relationships"
        ] = [
            relationship(RECORD_B)
        ]

        with self.assertRaises(SearchError):

            related_records(
                self.assets[RECORD_A],
                self.assets,
                "depends_on",
                transitive=True,
            )

    def test_support_and_contradiction_are_not_dag_edges(self):

        self.assets[RECORD_A].data[
            "relationships"
        ] = [
            relationship(
                RECORD_B,
                "supports",
            )
        ]

        self.assets[RECORD_B].data[
            "relationships"
        ] = [
            relationship(
                RECORD_A,
                "contradicts",
            )
        ]

        self.assert_graph_valid()

        # Mutual semantic references are not necessarily
        # circular executable dependencies.


# ============================================================
# 6. Traversal bounds
# ============================================================

class TestTraversalBounds(unittest.TestCase):

    def test_depth_limit_boundary(self):

        graph = {
            f"node-{index}": [
                f"node-{index + 1}"
            ]
            for index in range(32)
        }

        graph["node-32"] = []

        self.assertEqual(
            validate_graph(
                graph,
                "depth-test",
            ),
            [],
        )

    def test_depth_limit_exceeded(self):

        graph = {
            f"node-{index}": [
                f"node-{index + 1}"
            ]
            for index in range(33)
        }

        graph["node-33"] = []

        errors = validate_graph(
            graph,
            "depth-test",
        )

        self.assertTrue(
            any(
                "depth limit" in error.lower()
                for error in errors
            ),
            errors,
        )

    def test_record_limit_boundary(self):

        graph = {
            "root": [
                f"leaf-{index}"
                for index in range(999)
            ]
        }

        self.assertEqual(
            validate_graph(
                graph,
                "record-limit-test",
            ),
            [],
        )

    def test_record_limit_exceeded(self):

        graph = {
            "root": [
                f"leaf-{index}"
                for index in range(1000)
            ]
        }

        errors = validate_graph(
            graph,
            "record-limit-test",
        )

        self.assertTrue(
            any(
                "traversal limit" in error.lower()
                for error in errors
            ),
            errors,
        )


# ============================================================
# 7. Cross-file lineage integrity
# ============================================================

class TestReferenceIntegration(LineageTestCase):

    def test_resolved_relationships_pass_integration(self):

        report = integration_report(
            self.assets
        )

        self.assertEqual(
            report.failed,
            0,
            report.findings,
        )

    def test_unresolved_relationship_fails_integration(self):

        self.assets[RECORD_B].data[
            "relationships"
        ] = [
            relationship(RECORD_MISSING)
        ]

        report = integration_report(
            self.assets
        )

        codes = {
            finding["code"]
            for finding in report.findings
        }

        self.assertGreater(
            report.failed,
            0,
        )

        self.assertIn(
            "UNRESOLVED_ASSET_RELATIONSHIP",
            codes,
        )

    def test_unresolved_historical_ancestor_fails_integration(self):

        self.assets[RECORD_D].data[
            "relationships"
        ] = [
            relationship(
                RECORD_MISSING,
                "derived_from",
            )
        ]

        report = integration_report(
            self.assets
        )

        self.assertGreater(
            report.failed,
            0,
        )

    def test_mixed_cycle_fails_integration(self):

        self.assets[RECORD_A].data[
            "relationships"
        ] = [
            relationship(
                RECORD_B,
                "derived_from",
            )
        ]

        report = integration_report(
            self.assets
        )

        codes = {
            finding["code"]
            for finding in report.findings
        }

        self.assertIn(
            "DEPENDENCY_GRAPH_ERROR",
            codes,
        )

    def test_historical_version_remains_resolvable(self):

        self.add_new_version()

        report = integration_report(
            self.assets
        )

        self.assertEqual(
            report.failed,
            0,
            report.findings,
        )

    def test_candidate_lineage_does_not_require_certificate(self):

        report = integration_report(
            self.assets
        )

        self.assertEqual(
            report.failed,
            0,
        )

        # Structural registration and operational
        # verification are separate requirements.


# ============================================================
# 8. Search by lineage and dependencies
# ============================================================

class TestLineageSearch(LineageTestCase):

    @staticmethod
    def result_ids(result: dict) -> set[str]:

        return {
            item["record_id"]
            for item in result["results"]
        }

    def test_direct_dependency_search(self):

        result = search_assets(
            assets=self.assets,
            filters=SearchFilters(
                depends_on=RECORD_A,
            ),
        )

        self.assertEqual(
            self.result_ids(result),
            {RECORD_B},
        )

    def test_transitive_dependency_search(self):

        result = search_assets(
            assets=self.assets,
            filters=SearchFilters(
                depends_on=RECORD_A,
                transitive=True,
            ),
        )

        self.assertEqual(
            self.result_ids(result),
            {RECORD_B, RECORD_C},
        )

    def test_derivation_search(self):

        result = search_assets(
            assets=self.assets,
            filters=SearchFilters(
                derived_from=RECORD_A,
            ),
        )

        self.assertEqual(
            self.result_ids(result),
            {RECORD_D},
        )

    def test_unknown_relationship_search_target(self):

        with self.assertRaises(SearchError):

            search_assets(
                assets=self.assets,
                filters=SearchFilters(
                    depends_on=RECORD_MISSING,
                ),
            )

    def test_discovery_does_not_grant_reuse(self):

        result = search_assets(
            assets=self.assets,
            filters=SearchFilters(
                depends_on=RECORD_A,
                transitive=True,
            ),
        )

        self.assertGreater(
            result["total_matches"],
            0,
        )

        for item in result["results"]:

            self.assertEqual(
                item["eligibility_status"],
                "not_evaluated",
            )

            self.assertIs(
                item["reuse_authorized"],
                False,
            )

    def test_search_order_is_deterministic(self):

        first = search_assets(
            assets=self.assets,
            query="reasoning",
        )

        reversed_assets = dict(
            reversed(
                list(self.assets.items())
            )
        )

        second = search_assets(
            assets=reversed_assets,
            query="reasoning",
        )

        self.assertEqual(
            first["results"],
            second["results"],
        )

    def test_search_does_not_mutate_lineage(self):

        before = copy.deepcopy(
            self.assets
        )

        search_assets(
            assets=self.assets,
            filters=SearchFilters(
                depends_on=RECORD_A,
                transitive=True,
            ),
        )

        self.assertEqual(
            self.assets,
            before,
        )


# ============================================================
# 9. Runtime dependency propagation
# ============================================================

class TestRuntimeLineage(_ReuseTestCase):

    def test_valid_dependency_preserves_eligibility(self):

        self.add_dependency()

        decision = self.evaluate()

        self.assert_eligible(decision)

        self.assertIn(
            DEPENDENCY_RECORD_ID,
            decision.resolved_dependencies,
        )

    def test_dependency_rejection_propagates_to_parent(self):

        dependency = self.add_dependency()

        dependency["validation_status"] = "rejected"
        dependency["metabolic_status"] = "obsolete"

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "ASSET_VALIDATION_REJECTED",
        )

        matching = [
            finding
            for finding in decision.findings
            if finding.code == "ASSET_VALIDATION_REJECTED"
        ]

        self.assertTrue(
            any(
                finding.record_id
                == DEPENDENCY_RECORD_ID
                for finding in matching
            )
        )

    def test_stale_dependency_defers_parent_reuse(self):

        dependency = self.add_dependency()

        dependency["metabolic_status"] = "stale"

        decision = self.evaluate()

        self.assert_deferred(
            decision,
            "ASSET_REEVALUATION_REQUIRED",
        )

    def test_expired_dependency_blocks_parent_reuse(self):

        dependency = self.add_dependency()

        dependency["review"]["review_due_at"] = (
            self.request.evaluation_at.isoformat()
        )

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "ASSET_REVIEW_DEADLINE_REACHED",
        )

    def test_critical_dependency_blocks_parent_reuse(self):

        self.add_dependency()

        runtime = self.runtime_assessments[
            DEPENDENCY_RECORD_ID
        ]

        runtime.critical_falsification = True

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "CURRENT_CRITICAL_FALSIFICATION",
        )

    def test_dependency_permission_withdrawal_blocks_parent(self):

        dependency = self.add_dependency()

        dependency["permissions"][
            "normal_reuse"
        ] = False

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "NORMAL_REUSE_PERMISSION_DENIED",
        )

    def test_unknown_dependency_state_defers_parent(self):

        self.add_dependency()

        self.runtime_assessments[
            DEPENDENCY_RECORD_ID
        ].dependency_status = "unknown"

        decision = self.evaluate()

        self.assert_deferred(
            decision,
            "CURRENT_HARD_GATE_UNKNOWN",
        )

    def test_missing_dependency_runtime_assessment(self):

        self.add_dependency()

        del self.runtime_assessments[
            DEPENDENCY_RECORD_ID
        ]

        decision = self.evaluate()

        self.assert_deferred(
            decision,
            "RUNTIME_ASSESSMENT_UNAVAILABLE",
        )

    def test_dependency_certificate_revocation(self):

        self.add_dependency()

        self.runtime_assessments[
            DEPENDENCY_RECORD_ID
        ].certificate_current = False

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "CERTIFICATE_NO_LONGER_CURRENT",
        )

    def test_dependency_context_exclusion_blocks_parent(self):

        dependency = self.add_dependency()

        dependency["applicability"][
            "excluded_contexts"
        ] = [CONTEXT_ID]

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "CONTEXT_EXPLICITLY_EXCLUDED",
        )

    def test_dependency_cycle_blocks_eligibility(self):

        dependency = self.add_dependency()

        dependency["relationships"].append(
            relationship(RECORD_ID)
        )

        decision = self.evaluate()

        self.assert_deferred(
            decision,
            "DEPENDENCY_CLOSURE_UNRESOLVED",
        )


# ============================================================
# 10. Multi-level impact propagation
# ============================================================

class TestTransitiveImpact(_ReuseTestCase):

    def add_transitive_dependency(self):

        direct = self.add_dependency()

        transitive = copy.deepcopy(direct)

        transitive.update({
            "record_id": RECORD_C,
            "asset_id": ASSET_C,
            "relationships": [],
            "verification_certificate_refs": [
                "VGS-UNIT-TEST-TRANSITIVE-001"
            ],
        })

        certificate = copy.deepcopy(
            self.index.certificates[
                DEPENDENCY_CERTIFICATE_ID
            ]
        )

        certificate.update({
            "record_id": RECORD_C,
            "asset_id": ASSET_C,
            "certificate_id":
                "VGS-UNIT-TEST-TRANSITIVE-001",
        })

        direct["relationships"].append(
            relationship(RECORD_C)
        )

        self.index.assets[
            RECORD_C
        ] = transitive

        self.index.certificates[
            certificate["certificate_id"]
        ] = certificate

        self.runtime_assessments[
            RECORD_C
        ] = build_runtime(
            record_id=RECORD_C,
        )

        return transitive

    def test_transitive_dependencies_are_resolved(self):

        self.add_transitive_dependency()

        decision = self.evaluate()

        self.assert_eligible(decision)

        self.assertEqual(
            set(decision.resolved_dependencies),
            {
                DEPENDENCY_RECORD_ID,
                RECORD_C,
            },
        )

    def test_transitive_critical_finding_blocks_root(self):

        self.add_transitive_dependency()

        self.runtime_assessments[
            RECORD_C
        ].critical_falsification = True

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "CURRENT_CRITICAL_FALSIFICATION",
        )

        self.assertTrue(
            any(
                finding.record_id == RECORD_C
                and finding.severity == "reject"
                for finding in decision.findings
            )
        )

    def test_missing_transitive_record_defers_root(self):

        self.add_transitive_dependency()

        del self.index.assets[RECORD_C]

        decision = self.evaluate()

        self.assert_deferred(
            decision,
            "REQUIRED_DEPENDENCY_UNRESOLVED",
        )

    def test_transitive_obsolete_state_blocks_root(self):

        transitive = self.add_transitive_dependency()

        transitive["validation_status"] = "rejected"

        transitive["metabolic_status"] = "obsolete"

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "METABOLIC_STATE_BLOCKS_REUSE",
        )

    def test_transitive_context_restriction_blocks_root(self):

        self.add_transitive_dependency()

        runtime = self.runtime_assessments[
            RECORD_C
        ]

        runtime.open_restrictions = [{
            "restriction_id":
                "RST-TRANSITIVE-001",

            "scope": {
                "scope_type": "context",
                "context_id": CONTEXT_ID,
                "component_refs": [],
            },
        }]

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "ACTIVE_RESTRICTION",
        )

    def test_unrelated_context_restriction_preserves_eligibility(self):

        self.add_transitive_dependency()

        runtime = self.runtime_assessments[
            RECORD_C
        ]

        runtime.open_restrictions = [{
            "restriction_id":
                "RST-TRANSITIVE-002",

            "scope": {
                "scope_type": "context",
                "context_id": "CTX-UNRELATED",
                "component_refs": [],
            },
        }]

        self.assert_eligible(
            self.evaluate()
        )


# ============================================================
# 11. Exact version dependency enforcement
# ============================================================

class TestExactVersionDependency(_ReuseTestCase):

    def add_replacement_version(self):

        original = self.add_dependency()

        replacement = copy.deepcopy(original)

        replacement.update({
            "record_id": RECORD_A_V2,
            "version": 2,
            "relationships": [
                relationship(
                    DEPENDENCY_RECORD_ID,
                    "derived_from",
                )
            ],
            "verification_certificate_refs": [
                "VGS-REPLACEMENT-V2-001"
            ],
        })

        certificate = copy.deepcopy(
            self.index.certificates[
                DEPENDENCY_CERTIFICATE_ID
            ]
        )

        certificate.update({
            "certificate_id":
                "VGS-REPLACEMENT-V2-001",

            "record_id":
                RECORD_A_V2,

            "asset_version": 2,
        })

        self.index.assets[
            RECORD_A_V2
        ] = replacement

        self.index.certificates[
            certificate["certificate_id"]
        ] = certificate

        self.runtime_assessments[
            RECORD_A_V2
        ] = build_runtime(
            record_id=RECORD_A_V2
        )

        return original, replacement

    def test_valid_new_version_does_not_rescue_obsolete_dependency(self):

        original, replacement = (
            self.add_replacement_version()
        )

        original["validation_status"] = "rejected"
        original["metabolic_status"] = "obsolete"

        replacement_request = replace(
            self.request,
            record_id=RECORD_A_V2,
        )

        replacement_decision = self.evaluate(
            request=replacement_request
        )

        self.assert_eligible(
            replacement_decision
        )

        parent_decision = self.evaluate()

        self.assert_rejected(
            parent_decision,
            "METABOLIC_STATE_BLOCKS_REUSE",
        )

    def test_missing_old_version_is_not_replaced_implicitly(self):

        self.add_replacement_version()

        del self.index.assets[
            DEPENDENCY_RECORD_ID
        ]

        decision = self.evaluate()

        self.assert_deferred(
            decision,
            "REQUIRED_DEPENDENCY_UNRESOLVED",
        )

    def test_existing_dependency_reference_remains_unchanged(self):

        self.add_replacement_version()

        before = copy.deepcopy(
            self.asset["relationships"]
        )

        self.evaluate()

        self.assertEqual(
            self.asset["relationships"],
            before,
        )

        self.assertEqual(
            self.asset["relationships"][0][
                "target_record_id"
            ],
            DEPENDENCY_RECORD_ID,
        )


# ============================================================
# 12. Historical lineage and runtime isolation
# ============================================================

class TestLineageRuntimeIsolation(_ReuseTestCase):

    def test_obsolete_historical_ancestor_is_not_runtime_block(self):

        ancestor = self.add_dependency()

        self.asset["relationships"] = [
            relationship(
                DEPENDENCY_RECORD_ID,
                "derived_from",
            )
        ]

        ancestor["validation_status"] = "rejected"
        ancestor["metabolic_status"] = "obsolete"

        decision = self.evaluate()

        self.assert_eligible(decision)

        self.assertEqual(
            decision.resolved_dependencies,
            [],
        )

        # Historical lineage remains available for audit.
        # Independent current validation is assumed by
        # the synthetic runtime assessment.

    def test_same_ancestor_blocks_when_runtime_dependency_exists(self):

        ancestor = self.add_dependency()

        self.asset["relationships"].append(
            relationship(
                DEPENDENCY_RECORD_ID,
                "derived_from",
            )
        )

        ancestor["validation_status"] = "rejected"
        ancestor["metabolic_status"] = "obsolete"

        decision = self.evaluate()

        self.assert_rejected(
            decision,
            "METABOLIC_STATE_BLOCKS_REUSE",
        )

    def test_derivation_without_runtime_reference_is_not_executed(self):

        self.asset["relationships"] = [
            relationship(
                RECORD_MISSING,
                "derived_from",
            )
        ]

        decision = self.evaluate()

        self.assert_eligible(decision)

        self.assertEqual(
            decision.resolved_dependencies,
            [],
        )

        # Runtime dependency behavior only.
        # The missing historical reference must still
        # fail repository integration validation.

    def test_dependency_evaluation_preserves_parent_state(self):

        dependency = self.add_dependency()

        dependency["validation_status"] = "rejected"
        dependency["metabolic_status"] = "obsolete"

        before = copy.deepcopy(self.asset)

        decision = self.evaluate()

        self.assertEqual(
            decision.decision_status,
            "rejected",
        )

        self.assertEqual(
            self.asset,
            before,
        )

        # Rejecting reuse does not itself commit
        # a state transition to the dependent asset.

    def test_dependency_evaluation_preserves_entire_index(self):

        self.add_dependency()

        before = copy.deepcopy(
            self.index
        )

        self.evaluate()

        self.assertEqual(
            self.index,
            before,
        )


# ============================================================
# 13. Existing repository regression tests
# ============================================================

class TestRepositoryLineage(unittest.TestCase):

    def test_reasoning_asset_references_method(self):

        reasoning = load_json(
            EXAMPLE_DIR / "reasoning.json"
        )

        method = load_json(
            EXAMPLE_DIR / "method.json"
        )

        references = {
            item["target_record_id"]
            for item in reasoning["relationships"]
            if item["relation"] == "depends_on"
        }

        self.assertIn(
            method["record_id"],
            references,
        )

    def test_wisdom_asset_preserves_historical_sources(self):

        wisdom = load_json(
            EXAMPLE_DIR / "wisdom.json"
        )

        references = {
            item["target_record_id"]
            for item in wisdom["relationships"]
            if item["relation"] == "derived_from"
        }

        for name in (
            "fact.json",
            "method.json",
            "reasoning.json",
            "failure.json",
        ):

            with self.subTest(source=name):

                source = load_json(
                    EXAMPLE_DIR / name
                )

                self.assertIn(
                    source["record_id"],
                    references,
                )

    def test_reference_asset_graph_is_acyclic(self):

        names = (
            "fact.json",
            "method.json",
            "reasoning.json",
            "failure.json",
            "wisdom.json",
        )

        assets = {}

        for name in names:

            data = load_json(
                EXAMPLE_DIR / name
            )

            assets[data["record_id"]] = AssetRecord(
                data=data,
                source_file=f"examples/{name}",
            )

        graph = build_combined_graph(
            assets
        )

        self.assertEqual(
            validate_graph(
                graph,
                "repository-lineage",
            ),
            [],
        )

        report = integration_report(
            assets
        )

        self.assertEqual(
            report.failed,
            0,
            report.findings,
        )


# ============================================================
# Test entry point
# ============================================================

if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )
