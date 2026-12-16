#!/usr/bin/env python3

"""
Reasoning Asset Store (RAS)
Reasoning Asset Search Engine

Version: 0.1.0
Organization: Kazene Research Institute

Features:
    - Keyword search
    - Reasoning type filtering
    - Domain and context filtering
    - Validation and metabolic state filtering
    - Tag and provenance search
    - Exact record and asset identification
    - Content version selection
    - Dependency and derivation search
    - Deterministic relevance ranking
    - JSON output

Search results are discovery candidates only.

This script does not grant reuse permission,
verify certificates, authorize execution,
or modify asset state.
"""

from __future__ import annotations

import argparse
import json
import sys
import unicodedata

from collections import deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

if __package__:
    from .validate import (
        EXAMPLE_SCHEMA_MAP,
        EXPECTED_SCHEMA_FAILURES,
        validate_reasoning_object,
        load_json,
    )
else:
    from validate import (
        EXAMPLE_SCHEMA_MAP,
        EXPECTED_SCHEMA_FAILURES,
        validate_reasoning_object,
        load_json,
    )


# ============================================================
# Configuration
# ============================================================

VERSION = "0.1.0"

ROOT = Path(__file__).resolve().parents[1]

EXAMPLE_DIR = ROOT / "examples"

REASONING_SCHEMA = (
    ROOT
    / "schemas"
    / "reasoning-object.schema.json"
)

MAX_RESULTS = 100

MAX_QUERY_LENGTH = 1000

MAX_DEPENDENCY_DEPTH = 32

MAX_DEPENDENCY_RECORDS = 1000


REASONING_TYPES = (
    "fact",
    "method",
    "reasoning",
    "failure",
    "wisdom",
)

VALIDATION_STATES = (
    "draft",
    "candidate",
    "review",
    "verified",
    "rejected",
)

METABOLIC_STATES = (
    "dormant",
    "active",
    "stale",
    "deprecated",
    "archived",
    "obsolete",
)


FIELD_WEIGHTS = {
    "title": 8,
    "tags": 6,
    "summary": 5,
    "problem_statement": 5,
    "conclusion": 5,
    "domain": 4,
    "scope": 4,
    "structural_dna": 3,
    "reasoning_steps": 3,
    "assumptions": 3,
    "limitations": 2,
    "invalidation_conditions": 2,
    "evidence": 1,
    "provenance": 1,
}


# ============================================================
# Exceptions
# ============================================================

class SearchError(Exception):
    """Search operation could not be completed."""


# ============================================================
# Text normalization
# ============================================================

def normalize(value: Any) -> str:

    if value is None:
        return ""

    return unicodedata.normalize(
        "NFKC",
        str(value),
    ).casefold().strip()


def flatten_text(value: Any) -> str:

    if isinstance(value, str):
        return value

    if isinstance(value, list):

        return " ".join(
            flatten_text(item)
            for item in value
        )

    if isinstance(value, dict):

        return " ".join(
            flatten_text(item)
            for item in value.values()
        )

    return ""


def tokenize(query: str) -> list[str]:

    normalized = normalize(query)

    if len(normalized) > MAX_QUERY_LENGTH:

        raise SearchError(
            "Query exceeds maximum length"
        )

    # Deduplicate query terms while preserving order.

    return list(
        dict.fromkeys(
            normalized.split()
        )
    )


def exact_match(
    value: Any,
    expected: str,
) -> bool:

    return normalize(value) == normalize(expected)


# ============================================================
# Asset representation
# ============================================================

@dataclass
class AssetRecord:

    data: dict[str, Any]

    source_file: str

    @property
    def record_id(self) -> str:

        return self.data["record_id"]

    @property
    def asset_id(self) -> str:

        return self.data["asset_id"]

    @property
    def version(self) -> int:

        return self.data["version"]

    @property
    def title(self) -> str:

        return self.data["title"]


@dataclass
class SearchResult:

    asset: AssetRecord

    relevance_score: int

    matched_fields: list[str]

    def to_dict(self) -> dict:

        data = self.asset.data

        applicability = data.get(
            "applicability", {}
        )

        review = data.get(
            "review", {}
        )

        permissions = data.get(
            "permissions", {}
        )

        metadata = data.get(
            "metadata", {}
        )

        return {
            "record_id": self.asset.record_id,
            "asset_id": self.asset.asset_id,
            "version": self.asset.version,
            "type": data.get("type"),
            "title": self.asset.title,
            "summary": data.get("summary"),
            "domain": applicability.get("domain"),
            "scope": applicability.get("scope"),
            "context_refs": applicability.get(
                "context_refs", []
            ),
            "validation_status": data.get(
                "validation_status"
            ),
            "metabolic_status": data.get(
                "metabolic_status"
            ),
            "state_revision": data.get(
                "state_revision"
            ),
            "review_required": review.get(
                "review_required"
            ),
            "last_verified_at": review.get(
                "last_verified_at"
            ),
            "review_due_at": review.get(
                "review_due_at"
            ),
            "stored_permissions": {
                "normal_reuse": permissions.get(
                    "normal_reuse"
                ),
                "evaluation_reuse": permissions.get(
                    "evaluation_reuse"
                ),
                "partial_reuse": permissions.get(
                    "partial_reuse"
                ),
                "attribution_required": permissions.get(
                    "attribution_required"
                ),
            },
            "verification_certificate_refs": data.get(
                "verification_certificate_refs", []
            ),
            "tags": data.get("tags", []),
            "relationships": data.get(
                "relationships", []
            ),
            "synthetic": metadata.get("synthetic"),
            "relevance_score": self.relevance_score,
            "matched_fields": self.matched_fields,
            "source_file": self.asset.source_file,
            "search_status": "discovered",
            "eligibility_status": "not_evaluated",
            "reuse_authorized": False,
        }


# ============================================================
# Repository loading
# ============================================================

def load_assets() -> dict[str, AssetRecord]:

    schema = load_json(REASONING_SCHEMA)

    Draft202012Validator.check_schema(schema)

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )

    assets = {}

    asset_versions = set()

    for filename, schema_name in (
        EXAMPLE_SCHEMA_MAP.items()
    ):

        if schema_name != (
            "reasoning-object.schema.json"
        ):

            continue

        # Intentionally invalid fixtures are not
        # part of the searchable asset collection.

        if filename in EXPECTED_SCHEMA_FAILURES:

            continue

        path = EXAMPLE_DIR / filename

        if not path.is_file():

            raise SearchError(
                f"Required asset file missing: {filename}"
            )

        data = load_json(path)

        schema_errors = list(
            validator.iter_errors(data)
        )

        if schema_errors:

            raise SearchError(
                f"Invalid asset {filename}: "
                f"{schema_errors[0].message}"
            )

        local_errors = validate_reasoning_object(
            data
        )

        if local_errors:

            raise SearchError(
                f"Structural error in {filename}: "
                f"{local_errors[0]}"
            )

        record = AssetRecord(
            data=data,
            source_file=path.relative_to(
                ROOT
            ).as_posix(),
        )

        if record.record_id in assets:

            raise SearchError(
                f"Duplicate record ID: "
                f"{record.record_id}"
            )

        version_key = (
            record.asset_id,
            record.version,
        )

        if version_key in asset_versions:

            raise SearchError(
                f"Duplicate asset version: "
                f"{version_key}"
            )

        asset_versions.add(version_key)

        assets[record.record_id] = record

    return assets


# ============================================================
# Version selection
# ============================================================

def select_latest_versions(
    assets: list[AssetRecord],
) -> list[AssetRecord]:

    selected = {}

    for asset in assets:

        current = selected.get(
            asset.asset_id
        )

        if (
            current is None
            or asset.version > current.version
        ):

            selected[asset.asset_id] = asset

    return list(selected.values())


def select_version_population(
    assets: dict[str, AssetRecord],
    record_id: str | None = None,
    asset_id: str | None = None,
    version: int | None = None,
    all_versions: bool = False,
) -> list[AssetRecord]:

    population = list(assets.values())

    if record_id is not None:

        population = [
            asset
            for asset in population
            if asset.record_id == record_id
        ]

    if asset_id is not None:

        population = [
            asset
            for asset in population
            if asset.asset_id == asset_id
        ]

    if version is not None:

        return [
            asset
            for asset in population
            if asset.version == version
        ]

    if all_versions or record_id is not None:

        return population

    # Select the latest version before applying
    # status, keyword, or domain filters.
    #
    # An older version must not silently replace
    # the latest version merely because it matches
    # a search filter.

    return select_latest_versions(
        population
    )


# ============================================================
# Searchable fields
# ============================================================

def searchable_fields(
    asset: AssetRecord,
) -> dict[str, str]:

    data = asset.data

    dna = data.get(
        "structural_dna", {}
    )

    applicability = data.get(
        "applicability", {}
    )

    fields = {
        "title": data.get("title"),
        "summary": data.get("summary"),
        "problem_statement": data.get(
            "problem_statement"
        ),
        "conclusion": data.get("conclusion"),
        "tags": data.get("tags", []),
        "domain": applicability.get("domain"),
        "scope": applicability.get("scope"),
        "structural_dna": {
            "input": dna.get("input"),
            "process": dna.get("process"),
            "output": dna.get("output"),
        },
        "reasoning_steps": data.get(
            "reasoning_steps", []
        ),
        "assumptions": dna.get(
            "assumptions", []
        ),
        "limitations": applicability.get(
            "limitations", []
        ),
        "invalidation_conditions": data.get(
            "invalidation_conditions", []
        ),
        "evidence": data.get("evidence", []),
        "provenance": data.get("provenance", {}),
    }

    return {
        name: normalize(flatten_text(value))
        for name, value in fields.items()
    }


# ============================================================
# Keyword relevance scoring
# ============================================================

def score_asset(
    asset: AssetRecord,
    query: str,
    match_mode: str = "all",
) -> tuple[int, list[str]] | None:

    terms = tokenize(query)

    if not terms:

        return 0, []

    fields = searchable_fields(asset)

    term_matches = set()

    matched_fields = set()

    score = 0

    for field_name, text in fields.items():

        weight = FIELD_WEIGHTS.get(
            field_name, 1
        )

        for term in terms:

            if term in text:

                score += weight

                term_matches.add(term)

                matched_fields.add(
                    field_name
                )

    if match_mode == "all":

        if len(term_matches) != len(terms):

            return None

    elif match_mode == "any":

        if not term_matches:

            return None

    else:

        raise SearchError(
            f"Unknown match mode: {match_mode}"
        )

    # Exact phrase bonus.

    phrase = normalize(query)

    if phrase in fields.get("title", ""):

        score += 10

    elif phrase in fields.get("summary", ""):

        score += 5

    return score, sorted(matched_fields)


# ============================================================
# Dependency and lineage search
# ============================================================

def related_records(
    asset: AssetRecord,
    assets: dict[str, AssetRecord],
    relation_type: str,
    transitive: bool = False,
) -> set[str]:

    if relation_type not in {
        "depends_on",
        "derived_from",
    }:

        raise SearchError(
            f"Unsupported traversal relation: "
            f"{relation_type}"
        )

    visited = {asset.record_id}

    related = set()

    queue = deque([
        (asset.record_id, 0)
    ])

    while queue:

        record_id, depth = queue.popleft()

        current = assets.get(record_id)

        if current is None:

            raise SearchError(
                f"Unresolved relationship record: "
                f"{record_id}"
            )

        for relationship in current.data.get(
            "relationships", []
        ):

            if relationship.get(
                "relation"
            ) != relation_type:

                continue

            target = relationship.get(
                "target_record_id"
            )

            if target not in assets:

                raise SearchError(
                    f"Unresolved {relation_type} target: "
                    f"{target}"
                )

            if target == asset.record_id:

                raise SearchError(
                    f"Relationship cycle detected: "
                    f"{asset.record_id}"
                )

            if target in visited:

                continue

            next_depth = depth + 1

            if next_depth > MAX_DEPENDENCY_DEPTH:

                raise SearchError(
                    "Relationship depth limit exceeded"
                )

            visited.add(target)

            related.add(target)

            if len(visited) > MAX_DEPENDENCY_RECORDS:

                raise SearchError(
                    "Relationship traversal limit exceeded"
                )

            if transitive:

                queue.append(
                    (target, next_depth)
                )

    return related


# ============================================================
# Structured filtering
# ============================================================

@dataclass
class SearchFilters:

    reasoning_type: str | None = None

    domain: str | None = None

    context_id: str | None = None

    validation_status: str | None = None

    metabolic_status: str | None = None

    tags: tuple[str, ...] = ()

    creator: str | None = None

    source_type: str | None = None

    source: str | None = None

    depends_on: str | None = None

    derived_from: str | None = None

    transitive: bool = False

    exclude_synthetic: bool = False

    operational_candidates: bool = False


def matches_filters(
    asset: AssetRecord,
    filters: SearchFilters,
    assets: dict[str, AssetRecord],
) -> bool:

    data = asset.data

    applicability = data.get(
        "applicability", {}
    )

    provenance = data.get(
        "provenance", {}
    )

    permissions = data.get(
        "permissions", {}
    )

    review = data.get(
        "review", {}
    )

    metadata = data.get(
        "metadata", {}
    )

    scalar_filters = (
        (
            data.get("type"),
            filters.reasoning_type,
        ),
        (
            applicability.get("domain"),
            filters.domain,
        ),
        (
            data.get("validation_status"),
            filters.validation_status,
        ),
        (
            data.get("metabolic_status"),
            filters.metabolic_status,
        ),
        (
            provenance.get("source_type"),
            filters.source_type,
        ),
    )

    for actual, expected in scalar_filters:

        if expected is not None:

            if not exact_match(actual, expected):

                return False

    if filters.context_id is not None:

        contexts = applicability.get(
            "context_refs", []
        )

        excluded = applicability.get(
            "excluded_contexts", []
        )

        if filters.context_id not in contexts:

            return False

        if filters.context_id in excluded:

            return False

    if filters.tags:

        asset_tags = {
            normalize(tag)
            for tag in data.get("tags", [])
        }

        required_tags = {
            normalize(tag)
            for tag in filters.tags
        }

        if not required_tags.issubset(
            asset_tags
        ):

            return False

    if filters.creator is not None:

        creator = normalize(
            provenance.get("creator")
        )

        if normalize(filters.creator) not in creator:

            return False

    if filters.source is not None:

        source_text = normalize(
            flatten_text(
                provenance.get("sources", [])
            )
        )

        if normalize(filters.source) not in source_text:

            return False

    if filters.exclude_synthetic:

        # Only explicitly non-synthetic records
        # are retained. Missing classification
        # is not proof of empirical provenance.

        if metadata.get("synthetic") is not False:

            return False

    if filters.operational_candidates:

        # Static prefilter only.
        # Never equivalent to operational eligibility.

        if data.get("validation_status") != "verified":

            return False

        if data.get("metabolic_status") != "active":

            return False

        if permissions.get("normal_reuse") is not True:

            return False

        if review.get("review_required") is not False:

            return False

        if not review.get("review_due_at"):

            return False

        if not data.get(
            "verification_certificate_refs"
        ):

            return False

        if metadata.get("synthetic") is not False:

            return False

    if filters.depends_on is not None:

        dependencies = related_records(
            asset,
            assets,
            "depends_on",
            filters.transitive,
        )

        if filters.depends_on not in dependencies:

            return False

    if filters.derived_from is not None:

        ancestors = related_records(
            asset,
            assets,
            "derived_from",
            filters.transitive,
        )

        if filters.derived_from not in ancestors:

            return False

    return True


# ============================================================
# Search engine
# ============================================================

def search_assets(
    assets: dict[str, AssetRecord],
    query: str = "",
    filters: SearchFilters | None = None,
    record_id: str | None = None,
    asset_id: str | None = None,
    version: int | None = None,
    all_versions: bool = False,
    match_mode: str = "all",
    limit: int = 20,
) -> dict[str, Any]:

    if not isinstance(limit, int):

        raise SearchError(
            "Result limit must be an integer"
        )

    if not 1 <= limit <= MAX_RESULTS:

        raise SearchError(
            f"Result limit must be between "
            f"1 and {MAX_RESULTS}"
        )

    if version is not None and version < 1:

        raise SearchError(
            "Content version must be positive"
        )

    tokenize(query)

    filters = filters or SearchFilters()

    for target in (
        filters.depends_on,
        filters.derived_from,
    ):

        if target is not None and target not in assets:

            raise SearchError(
                f"Relationship target not found: {target}"
            )

    population = select_version_population(
        assets,
        record_id=record_id,
        asset_id=asset_id,
        version=version,
        all_versions=all_versions,
    )

    results = []

    for asset in population:

        if not matches_filters(
            asset,
            filters,
            assets,
        ):

            continue

        scored = score_asset(
            asset,
            query,
            match_mode,
        )

        if scored is None:

            continue

        relevance, matched_fields = scored

        results.append(
            SearchResult(
                asset=asset,
                relevance_score=relevance,
                matched_fields=matched_fields,
            )
        )

    # Deterministic ranking.
    #
    # Relevance is a retrieval score,
    # not verification quality.

    results.sort(
        key=lambda result: (
            -result.relevance_score,
            normalize(result.asset.title),
            result.asset.asset_id,
            -result.asset.version,
            result.asset.record_id,
        )
    )

    total_matches = len(results)

    selected = results[:limit]

    return {
        "protocol": "RAS",
        "search_version": VERSION,
        "query": query,
        "match_mode": match_mode,
        "indexed_records": len(assets),
        "search_population": len(population),
        "total_matches": total_matches,
        "returned_results": len(selected),
        "truncated": total_matches > limit,
        "version_selection": (
            "exact"
            if record_id is not None or version is not None
            else "all"
            if all_versions
            else "latest"
        ),
        "search_scope": "registered-json-fixtures",
        "eligibility_evaluated": False,
        "operational_authorization_granted": False,
        "results": [
            result.to_dict()
            for result in selected
        ],
    }


# ============================================================
# Human-readable output
# ============================================================

def print_results(response: dict) -> None:

    print("=" * 64)
    print("RAS — REASONING ASSET SEARCH")
    print(f"Version: {VERSION}")
    print("=" * 64)

    print(
        f"Query: "
        f"{response['query'] or '(all assets)'}"
    )

    print(
        f"Indexed records: "
        f"{response['indexed_records']}"
    )

    print(
        f"Search population: "
        f"{response['search_population']}"
    )

    print(
        f"Total matches: "
        f"{response['total_matches']}"
    )

    print(
        f"Returned results: "
        f"{response['returned_results']}"
    )

    print()

    if not response["results"]:

        print("No matching reasoning assets.")

    for position, result in enumerate(
        response["results"],
        start=1,
    ):

        print(
            f"{position}. {result['title']}"
        )

        print(
            f"   Record: {result['record_id']}"
        )

        print(
            f"   Asset: {result['asset_id']}"
        )

        print(
            f"   Version: {result['version']}"
        )

        print(
            f"   Type: {result['type']}"
        )

        print(
            f"   Domain: {result['domain']}"
        )

        print(
            f"   Validation: "
            f"{result['validation_status']}"
        )

        print(
            f"   Metabolic: "
            f"{result['metabolic_status']}"
        )

        print(
            f"   Revision: "
            f"{result['state_revision']}"
        )

        print(
            f"   Synthetic: {result['synthetic']}"
        )

        print(
            f"   Relevance: "
            f"{result['relevance_score']}"
        )

        print(
            f"   Source: {result['source_file']}"
        )

        print(
            f"   Summary: "
            f"{result['summary'] or ''}"
        )

        print(
            "   Eligibility: NOT EVALUATED"
        )

        print()

    if response["truncated"]:

        print(
            "Additional matches exist. "
            "Adjust filters or result limit."
        )

    print("-" * 64)

    print(
        "Discovery does not authorize reuse."
    )


# ============================================================
# Command-line interface
# ============================================================

def parse_arguments() -> argparse.Namespace:

    parser = argparse.ArgumentParser(
        description=(
            "Search registered RAS reasoning assets."
        )
    )

    parser.add_argument(
        "query",
        nargs="?",
        default="",
        help="Keyword or phrase query",
    )

    parser.add_argument(
        "--type",
        choices=REASONING_TYPES,
        dest="reasoning_type",
    )

    parser.add_argument(
        "--domain",
    )

    parser.add_argument(
        "--context",
        dest="context_id",
    )

    parser.add_argument(
        "--validation",
        choices=VALIDATION_STATES,
        dest="validation_status",
    )

    parser.add_argument(
        "--metabolic",
        choices=METABOLIC_STATES,
        dest="metabolic_status",
    )

    parser.add_argument(
        "--tag",
        action="append",
        default=[],
        help="Required tag; may be repeated",
    )

    parser.add_argument(
        "--creator",
    )

    parser.add_argument(
        "--source-type",
        choices=(
            "human",
            "ai",
            "hybrid",
        ),
    )

    parser.add_argument(
        "--source",
        help="Search provenance source fields",
    )

    parser.add_argument(
        "--record-id",
    )

    parser.add_argument(
        "--asset-id",
    )

    parser.add_argument(
        "--asset-version",
        type=int,
    )

    parser.add_argument(
        "--all-versions",
        action="store_true",
    )

    parser.add_argument(
        "--depends-on",
        metavar="RECORD_ID",
    )

    parser.add_argument(
        "--derived-from",
        metavar="RECORD_ID",
    )

    parser.add_argument(
        "--transitive",
        action="store_true",
        help="Search indirect relationships",
    )

    parser.add_argument(
        "--exclude-synthetic",
        action="store_true",
        help="Require explicit non-synthetic classification",
    )

    parser.add_argument(
        "--operational-candidates",
        action="store_true",
        help=(
            "Apply static operational candidate filters; "
            "does not establish eligibility"
        ),
    )

    parser.add_argument(
        "--match",
        choices=("all", "any"),
        default="all",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=20,
    )

    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"RAS Search {VERSION}",
    )

    return parser.parse_args()


def main() -> int:

    args = parse_arguments()

    try:

        assets = load_assets()

        filters = SearchFilters(
            reasoning_type=args.reasoning_type,
            domain=args.domain,
            context_id=args.context_id,
            validation_status=args.validation_status,
            metabolic_status=args.metabolic_status,
            tags=tuple(args.tag),
            creator=args.creator,
            source_type=args.source_type,
            source=args.source,
            depends_on=args.depends_on,
            derived_from=args.derived_from,
            transitive=args.transitive,
            exclude_synthetic=args.exclude_synthetic,
            operational_candidates=(
                args.operational_candidates
            ),
        )

        response = search_assets(
            assets=assets,
            query=args.query,
            filters=filters,
            record_id=args.record_id,
            asset_id=args.asset_id,
            version=args.asset_version,
            all_versions=args.all_versions,
            match_mode=args.match,
            limit=args.limit,
        )

        if args.json_output:

            print(
                json.dumps(
                    response,
                    ensure_ascii=False,
                    indent=2,
                    allow_nan=False,
                )
            )

        else:

            print_results(response)

        return 0

    except (
        SearchError,
        OSError,
        ValueError,
        TypeError,
        KeyError,
    ) as exc:

        print(
            f"[ERROR] {exc}",
            file=sys.stderr,
        )

        return 1


if __name__ == "__main__":

    sys.exit(main())
