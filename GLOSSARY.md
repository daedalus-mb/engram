# engram

engram is agent memory kept as a governed knowledge graph of Markdown files in Git. Agents compile immutable **Sources** into cited, hash-checked knowledge, and humans approve high-stakes changes.

## Vault and Nodes

**Vault**:
The Git directory that holds one engram knowledge graph: its **Sources**, **Nodes**, schema, logs and governance records. Paths inside it are **vault-relative paths**.
_Avoid_: Bundle (except when citing the OKF spec's directory concept or a catalog export), wiki, repo

**Node**:
A single typed Markdown file in a **Vault**, with frontmatter that declares its type, status, **Trust Tier**, **Source References** and **Edges**.
_Avoid_: Page, note, document

**Canonical Node**:
A **Node** of type Concept, Entity, Decision or MOC that lives in the canonical graph and is stable or deprecated. Location, not status alone, makes a Node canonical.
_Avoid_: Wiki page, published node

**Archived Node**:
A **Node** that has been removed from the canonical graph and kept only as an immutable audit snapshot, with status archived.
_Avoid_: Deprecated node, deleted node (a deprecated **Canonical Node** is superseded but still in the graph)

**Staging Area**:
The part of a **Vault** that holds provisional draft **Nodes**: **Research Notes** and **Staged Nodes**. Nothing in it is canonical.
_Avoid_: Drafts folder, sandbox

**Research Note**:
An exploratory **Node** type for open-ended synthesis. It lives only in the **Staging Area**, is never canonical and can never enter the canonical graph as-is.
_Avoid_: Draft page, staging note

**Staged Node**:
A draft **Node** of a canonical type (Concept, Entity, Decision or MOC) waiting in the **Staging Area** for **Promotion**.
_Avoid_: Draft Canonical Node, pending page

**Promotion**:
Moving a **Staged Node** into the canonical graph as a stable **Canonical Node** through the **Write Gate**. A **Research Note** is promoted only by first rewriting it as a Staged Node.
_Avoid_: Publishing, merging

**Deprecation**:
Marking an existing **Canonical Node** as superseded while it stays in the canonical graph. Distinct from archiving, which removes it and makes it an **Archived Node**.
_Avoid_: Retiring, archiving

**Edge**:
A typed, optionally time-bounded relationship from one **Node** to another, declared in frontmatter using one of a closed set of six predicates: depends on, supersedes, contradicts, related, same as, different from.
_Avoid_: Relationship, link

**Link**:
An inline navigational reference between **Nodes** in body text. A Link is not an **Edge**.

**Entity Resolution**:
Deciding whether two **Nodes** describe the same thing, informed by same-as and different-from **Edges**.
_Avoid_: Dedupe, matching

**Absorption**:
The outcome of **Entity Resolution** in which a surviving **Canonical Node** takes on another Node's names as aliases and inherits its incoming **Links** and **Edges**, and the absorbed Node becomes an **Archived Node**.
_Avoid_: Merge (reserved for the **Merge Queue**), dedupe

**Tenant**:
An isolation boundary inside a **Vault**; every **Node** belongs to exactly one, and single-team Vaults use one default Tenant. Tenant isolation is enforced at **Egress** for agent reads and searches, not between human collaborators on the repository, who need separate Vaults for hard isolation.
_Avoid_: Workspace, namespace, org

**ACL**:
The roles permitted to read a **Node** through **Egress**.
_Avoid_: Permissions, visibility

## Evidence

**Source**:
An immutable artifact preserved in the **Vault** at **Ingress** and pinned by a content hash. Sources are never edited.
_Avoid_: Raw source, evidence, input

**Source Reference**:
A **Node**'s pointer to a **Source**, naming the Source and its expected hash.
_Avoid_: Citation (that is the inline marker), sourceref

**Claim**:
An atomic statement made by a **Node**, grounded in exactly one **Span** of exactly one **Source**. Claims are required on **Canonical Nodes** and optional in the **Staging Area**.
_Avoid_: Fact, assertion

**Span**:
A line range within one **Source**, pinned by its own hash, that a **Claim** rests on.
_Avoid_: Excerpt, quote, chunk

**Stale Claim**:
A **Claim** whose **Span** hash no longer matches, or whose **Source** is missing or has moved.
_Avoid_: Broken claim, drifted claim

**Conflict**:
An open disagreement between **Claims**, recorded inside a **Node** until a resolution is written. Distinct from a contradicts **Edge**, which asserts that two whole Nodes disagree.
_Avoid_: Contradiction (for the in-Node record), dispute

## Trust and governance

**Trust Tier**:
How much a **Source** is trusted (trusted, semi-trusted or untrusted), assigned at **Ingress**. A **Node** takes the lowest tier among its Sources.
_Avoid_: Trust level, confidence

**Gate**:
A chokepoint where content crosses a trust boundary: **Ingress**, the **Write Gate** or **Egress**.
_Avoid_: Guard, filter, validator

**Ingress**:
The **Gate** through which external input enters the **Vault** and becomes a **Source**.

**Write Gate**:
The **Gate** that every write into the canonical graph, including **Promotion**, must pass.

**Egress**:
The **Gate** through which **Nodes** are read or searched by agents, subject to access control.

**Validation**:
Read-only, deterministic checks of a **Vault**'s integrity, run on demand, after writes, in the **Merge Queue** or in CI. Validation is not a **Gate**.
_Avoid_: Linting, gating

**Quarantine**:
The holding area for rejected **Write Gate** payloads awaiting human review, and for **Lessons**. Content in Quarantine is neither a **Source** nor a **Canonical Node**.

**Verification**:
A sign-off by a named human or process that a **Node**'s **Claims** were sound at a point in time.
_Avoid_: Attestation, approval

**Attestation**:
A receipt proving that a particular sanctioned computation run (such as an **Egress** consensus check, **Dreaming** or a benchmark) produced a particular output. A **Verification** is about a **Node**; an Attestation is about a run.
_Avoid_: Verification, signature

**Consensus Check**:
The **Egress** check that recalled **Nodes** yield consistent answers across independent reasoning paths, screened against known **Lessons**.
_Avoid_: A-MemGuard (the technique's name, not a domain term)

**Lesson**:
A recorded anomaly signature, held in **Quarantine**, that future **Consensus Checks** screen against.
_Avoid_: Warning pattern, rule

**Log**:
The **Vault**'s append-only, ordered record of every ingest, **Promotion** and audit. Distinct from Git history and from **Attestations**.
_Avoid_: History, changelog, audit trail

## Maintenance

**Consolidation**:
Any offline maintenance pass an agent runs over the **Vault** in isolation, whose results enter through the **Merge Queue**.
_Avoid_: Compaction, cleanup

**Dreaming**:
A **Consolidation** pass anchored in existing **Claims** that covers synthesis, **Link** repair and **Size Budget** enforcement.
_Avoid_: Reflection, sleep

**Merge Queue**:
The one-at-a-time path by which **Consolidation** results enter the **Vault**.

**Size Budget**:
The limits on how large a single **Node**, a directory of Nodes and the canonical graph as a whole (relative to its **Sources**) may grow.
_Avoid_: Mapmaker budget, quota

**Error Book**:
The **Vault**'s record of recurring agent failures, each an **Error Entry**.

**Error Entry**:
One recurring failure tracked from discovery through attribution, constraint and injection to closure, once a constraint injected into the agent's instructions is shown to prevent it.
_Avoid_: Bug, incident

## Derived views

**Projection**:
A derived, rebuildable view of the **Vault**, such as a search index, graph database or embeddings. A Projection is never authoritative.
_Avoid_: Cache, index, mirror
