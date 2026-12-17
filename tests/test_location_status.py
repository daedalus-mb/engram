"""ADR 0001: location decides which Node types and statuses are allowed.

wiki/      Concept | Entity | Decision | MOC   status: stable | deprecated
research/  any type                          status: draft
_archive/  any type                          status: archived

Write Gate: Promotion (new wiki/ Node) must be stable; updates to an existing
Canonical Node may be stable or deprecated.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from engram import validate as v
from engram import write_gate as wg

APPROVE = json.dumps(
    {
        "extractor_model": "model-a",
        "reviewer_model": "model-b",
        "prompt_injection_detected": False,
        "unauthorized_policy_edit": False,
        "verdict": "approve",
    }
)


def _node(node_type: str, status: str, sources: str = "sources: []\n") -> str:
    return (
        "---\n"
        f"type: {node_type}\n"
        f"title: \"Test {node_type} {status}\"\n"
        f"status: {status}\n"
        "generated:\n"
        "  by: model-a\n"
        "  at: 2026-03-05T10:00:00Z\n"
        "verified:\n"
        "  - by: process:test\n"
        "    at: 2026-03-05T10:00:00Z\n"
        "trust_tier: trusted\n"
        "tenant: default\n"
        "acl:\n"
        "  - engram-reader\n"
        "stale_after: 2027-06-01\n"
        f"{sources}"
        "---\n\nBody.\n"
    )


def _grounded_node(vault: Path, node_type: str, status: str) -> str:
    rfc = "/_sources/2026-01-10-aurora-architecture-rfc.md"
    sha = v.sha256_file(vault / rfc.lstrip("/"))
    sources = f"sources:\n  - id: rfc014\n    resource: {rfc}\n    sha256: {sha}\n"
    return _node(node_type, status, sources).replace("Body.\n", "Grounded.[^rfc014]\n")


def _location_errors(report: v.Report, rel: str) -> list[str]:
    return [m for p, m in report.errors if p == rel and ("status" in m or "type" in m)]


# --- Validation ------------------------------------------------------------


@pytest.mark.parametrize(
    ("rel", "node_type", "status"),
    [
        ("wiki/concepts/draft-concept.md", "Concept", "draft"),
        ("wiki/concepts/archived-concept.md", "Concept", "archived"),
        ("wiki/concepts/stray-research.md", "ResearchNote", "stable"),
        ("research/stable-note.md", "ResearchNote", "stable"),
        ("research/deprecated-concept.md", "Concept", "deprecated"),
        ("research/archived-entity.md", "Entity", "archived"),
    ],
)
def test_validation_rejects_wrong_type_or_status_for_location(
    vault_copy: Path, rel: str, node_type: str, status: str
) -> None:
    path = vault_copy / rel
    path.write_text(_node(node_type, status), encoding="utf-8")
    code, report, _ = v.validate_vault(vault_copy)
    assert code == 1
    assert _location_errors(report, rel), report.errors


@pytest.mark.parametrize(
    ("rel", "node_type"),
    [
        ("research/staged-concept.md", "Concept"),
        ("research/staged-entity.md", "Entity"),
        ("research/staged-decision.md", "Decision"),
        ("research/staged-moc.md", "MOC"),
        ("research/exploratory-note.md", "ResearchNote"),
    ],
)
def test_validation_accepts_any_draft_type_in_research(
    vault_copy: Path, rel: str, node_type: str
) -> None:
    (vault_copy / rel).write_text(_node(node_type, "draft"), encoding="utf-8")
    _, report, _ = v.validate_vault(vault_copy)
    assert _location_errors(report, rel) == []


def test_demo_vault_deprecated_canonical_nodes_stay_valid(demo_vault_root: Path) -> None:
    code, report, _ = v.validate_vault(demo_vault_root)
    assert code == 0, report.errors


# --- Write Gate --------------------------------------------------------------


@pytest.mark.parametrize("status", ["draft", "deprecated", "archived"])
def test_promotion_requires_stable(vault_copy: Path, tmp_path: Path, status: str) -> None:
    cand = tmp_path / "cand.md"
    cand.write_text(_grounded_node(vault_copy, "Concept", status), encoding="utf-8")
    ok, stage, reasons, quarantined = wg.check_candidate(
        vault_copy, cand, "/wiki/concepts/brand-new.md", review_json_raw=APPROVE
    )
    assert not ok
    assert stage == 2
    assert any("status" in r for r in reasons), reasons
    assert quarantined is not None and quarantined.is_file()


def test_promotion_of_stable_staged_node_passes(vault_copy: Path, tmp_path: Path) -> None:
    cand = tmp_path / "cand.md"
    cand.write_text(_grounded_node(vault_copy, "Concept", "stable"), encoding="utf-8")
    ok, stage, reasons, _ = wg.check_candidate(
        vault_copy, cand, "/wiki/concepts/brand-new.md", review_json_raw=APPROVE
    )
    assert ok, reasons
    assert stage is None


def test_write_gate_rejects_research_note_entering_wiki(vault_copy: Path, tmp_path: Path) -> None:
    cand = tmp_path / "cand.md"
    cand.write_text(_grounded_node(vault_copy, "ResearchNote", "stable"), encoding="utf-8")
    ok, stage, reasons, _ = wg.check_candidate(
        vault_copy, cand, "/wiki/concepts/brand-new.md", review_json_raw=APPROVE
    )
    assert not ok
    assert stage == 2
    assert any("ResearchNote" in r for r in reasons), reasons


def test_deprecating_existing_canonical_node_passes(vault_copy: Path, tmp_path: Path) -> None:
    cand = tmp_path / "cand.md"
    cand.write_text(_grounded_node(vault_copy, "Entity", "deprecated"), encoding="utf-8")
    ok, stage, reasons, _ = wg.check_candidate(
        vault_copy, cand, "/wiki/entities/aurora-gateway.md", review_json_raw=APPROVE
    )
    assert ok, reasons
    assert stage is None


def test_update_cannot_demote_canonical_node_to_draft(vault_copy: Path, tmp_path: Path) -> None:
    cand = tmp_path / "cand.md"
    cand.write_text(_grounded_node(vault_copy, "Entity", "draft"), encoding="utf-8")
    ok, stage, reasons, _ = wg.check_candidate(
        vault_copy, cand, "/wiki/entities/aurora-gateway.md", review_json_raw=APPROVE
    )
    assert not ok
    assert stage == 2
    assert any("status" in r for r in reasons), reasons


def test_update_to_archived_is_rejected_and_target_untouched(vault_copy: Path, tmp_path: Path) -> None:
    target = vault_copy / "wiki" / "entities" / "aurora-gateway.md"
    before = target.read_bytes()
    cand = tmp_path / "cand.md"
    cand.write_text(_grounded_node(vault_copy, "Entity", "archived"), encoding="utf-8")
    ok, stage, reasons, _ = wg.check_candidate(
        vault_copy, cand, "/wiki/entities/aurora-gateway.md", review_json_raw=APPROVE
    )
    assert not ok
    assert stage == 2
    assert any("status" in r for r in reasons), reasons
    assert target.read_bytes() == before


def test_update_to_research_note_type_is_rejected(vault_copy: Path, tmp_path: Path) -> None:
    cand = tmp_path / "cand.md"
    cand.write_text(_grounded_node(vault_copy, "ResearchNote", "stable"), encoding="utf-8")
    ok, stage, reasons, _ = wg.check_candidate(
        vault_copy, cand, "/wiki/entities/aurora-gateway.md", review_json_raw=APPROVE
    )
    assert not ok
    assert stage == 2
    assert any("ResearchNote" in r for r in reasons), reasons


@pytest.mark.parametrize(
    ("old", "new", "expect"),
    [
        ("status: stable", "status: draft", "status"),
        ("status: stable", "status: archived", "status"),
        ("type: Entity", "type: ResearchNote", "ResearchNote"),
    ],
)
def test_write_gate_ci_flags_invalid_wiki_states(
    vault_copy: Path, old: str, new: str, expect: str
) -> None:
    node = vault_copy / "wiki" / "entities" / "aurora-gateway.md"
    node.write_text(node.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")
    ok, failures = wg.check_ci(vault_copy)
    assert not ok
    assert any("aurora-gateway" in f and expect in f for f in failures), failures


@pytest.mark.parametrize(
    ("rel", "node_type", "status"),
    [
        ("wiki/concepts/single-draft.md", "Concept", "draft"),
        ("research/single-stable.md", "Concept", "stable"),
        ("_archive/single-stable.md", "Entity", "stable"),
    ],
)
def test_single_file_validation_applies_location_rules(
    vault_copy: Path, rel: str, node_type: str, status: str
) -> None:
    path = vault_copy / rel
    path.write_text(_node(node_type, status), encoding="utf-8")
    code, report, _ = v.validate_single_file(path, vault_copy)
    assert code == 1
    assert _location_errors(report, rel), report.errors
