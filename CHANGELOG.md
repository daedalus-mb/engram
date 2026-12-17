# Changelog

All notable changes to `engram` will be documented in this file.

## [0.6.0] — Unreleased

### Changed

- **Distribution renamed to `engram-kg`** on PyPI, because `engram` is taken by an unrelated package. The import name (`import engram`) and the `engram` CLI are unchanged. The GitHub Actions integration kit now installs `engram-kg`.
- **Archived Nodes (on-disk contract change).** `engram resolve apply-merge` now sets `status: archived` on the Node it moves into `_archive/`, and `engram validate` fails any Node under `_archive/` whose status is not `archived`. The `validate` JSON summary gains an `archived_nodes` count.
- `dream`, `consolidate`, `merge-queue`, `error-book`, `attest`, `bench`, and `mcp` are labelled **experimental** in `--help` and the README.
- Docs, CLI help, and messages use the vocabulary in the new [`GLOSSARY.md`](GLOSSARY.md) ("vault-relative" paths, "Node"). Validation messages that tests or scripts may match changed: `escapes the engram vault root`, `orphan Node: ...`, and `canonical stable wiki/ Node must include a verified entry`.
- The MCP server reports the package version instead of a hard-coded `0.5.0`.

### Added

- `GLOSSARY.md` and the first ADRs under `docs/adr/`.
- A README **Compatibility** section defining the stable contract: Vault layout, Node frontmatter, and the `.claims/` sidecar schema.

### Migration

- If you archived Nodes with an earlier version, set `status: archived` in the frontmatter of every `.md` file under `_archive/`, then run `engram validate`.

## [0.5.0] — 2026-12-10

### Added

- Unified Python 3.11+ package (`src/engram/`) and `engram` CLI entrypoint covering the full Tier 5 engine (`init`, `validate`, `reindex`, `sync-graph`, `query`, `ingress`, `write-gate`, `egress`, `dream`, `error-book`, `attest`, `merge-queue`, `export-catalog`, `bench`, `resolve`, `consolidate`, `compile-schema`, `mcp`).
- Cross-platform Python ports of `reindex`, `consolidate`, and `merge-queue` using `pathlib` and atomic filesystem locking.
- Graceful runtime checks and setup hints when optional `qmd` or Neo4j services are unavailable.
- Starter `templates/` (`AGENTS.md`, OKF v0.2 node templates, LinkML/JSON Schema/SHACL/allowlist `schema/`, and Git `post-commit` hook).
- Self-contained synthetic 13-node knowledge graph in `examples/demo-vault/` featuring an intentional `> CONFLICT:`, `.claims/` span-hash sidecars, a quarantined write sample, an Error Book entry, an `Attested Computation` receipt, and `golden_tasks.yaml`.
- Minimal (<20 line) agent integration kits under `integrations/` for Claude Code, OpenCode, Cursor, and GitHub Actions.
- Comprehensive `pytest` suite (`tests/`) covering schema/link/hash validation, mocked Neo4j sync & bi-temporal `as-of` queries, Ingress/Write/Egress security regressions, Error Book retirement, dreaming, attestation, merge queue, and local benchmark runs.
