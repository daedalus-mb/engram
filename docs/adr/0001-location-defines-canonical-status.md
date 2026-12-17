# Location, not status, makes a Node canonical

A Node is a **Canonical Node** because it lives in `wiki/`. Its `status` field does not decide it. Each top-level directory allows only certain statuses: `wiki/` holds Concept, Entity, Decision and MOC Nodes with `status: stable | deprecated`; `research/` holds Research Notes with `status: draft` and is never canonical; `_archive/` holds immutable Archived Nodes with `status: archived`. Any other combination is invalid; Validation currently enforces the `_archive/` rule. We chose location because the Write Gate, Egress, the Projections and humans browsing the repository can all see a path without parsing frontmatter, and a Git diff shows a Promotion as a move between directories.

## Considered Options

- **Status alone decides** (any directory, `status: stable` means canonical). Rejected: a single frontmatter edit could make a Node canonical without passing the Write Gate, and the directory layout would carry no meaning.
- **`deprecated` for archived Nodes as well.** Rejected: it would blur a superseded Node that is still in the graph with one that has been removed from it. Absorption moved Nodes into `_archive/` without changing their status, which showed the gap.
