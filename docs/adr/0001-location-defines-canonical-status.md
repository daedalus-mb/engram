# Location, not status, makes a Node canonical

A Node is a **Canonical Node** because it lives in `wiki/`. Its `status` field does not decide it. Each top-level directory allows only certain types and statuses, and Validation rejects every other combination:

| Directory | Node types | Status |
| :--- | :--- | :--- |
| `wiki/` | Concept, Entity, Decision, MOC (never ResearchNote) | `stable` or `deprecated` |
| `research/` | any type: Research Notes, or Staged Nodes of a canonical type | `draft` only |
| `_archive/` | any | `archived` only |

Promotion through the Write Gate must produce `status: stable`; later Write Gate updates to an existing Canonical Node may set `deprecated`. We chose location because the Write Gate, Egress, the Projections and humans browsing the repository can all see a path without parsing frontmatter, and a Git diff shows a Promotion as a move between directories.

## Considered Options

- **Research Notes as the only draft form** (Promotion converts a ResearchNote into a canonical type). Rejected: the node templates already draft in canonical types, and forcing a type change at Promotion would mix two changes into the step the Write Gate reviews.

- **Status alone decides** (any directory, `status: stable` means canonical). Rejected: a single frontmatter edit could make a Node canonical without passing the Write Gate, and the directory layout would carry no meaning.
- **`deprecated` for archived Nodes as well.** Rejected: it would blur a superseded Node that is still in the graph with one that has been removed from it. Absorption moved Nodes into `_archive/` without changing their status, which showed the gap.
