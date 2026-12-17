# Why engram

This page explains the design choices engram makes and the published work each one rests on. It cites only claims checked against the primary source on 2026-12-17. Terms in **bold** are defined in [GLOSSARY.md](../GLOSSARY.md).

## Compile knowledge once, keep it current

Retrieval-augmented generation re-derives structure from raw documents on every question. Karpathy's "LLM Wiki" idea file proposes the opposite: an agent compiles sources into a maintained set of Markdown pages, so that "the knowledge is compiled once and then _kept current_, not re-derived on every query." It describes three layers: raw sources, an LLM-generated wiki, and a schema document such as `AGENTS.md` [1].

engram adopts that shape directly. **Sources** are the raw layer, **Canonical Nodes** are the wiki, and `AGENTS.md` plus `schema/` are the schema layer. What engram adds is enforcement in code: hashes, **Gates**, and **Validation**, rather than rules an agent is asked to follow.

## Build on an open format

Google Cloud's Open Knowledge Format (OKF), version 0.2, defines a knowledge bundle as "a directory tree of markdown files" with typed frontmatter, including `generated`, `verified`, `stale_after`, `sources`, and a `status` of `draft`, `stable` or `deprecated` [2]. It also defines Attested Computation concepts, whose attestation "confirms a single _run_ produced the value the sanctioned way," separate from `verified` [2].

engram Nodes are OKF v0.2 documents, which keeps a **Vault** readable by other OKF tools. engram extends the format where its guarantees need more: SHA-256 hashes on **Source References** and **Spans** (OKF has no hash field), a fourth status `archived` for **Archived Nodes**, and required governance fields (`trust_tier`, `tenant`, `acl`).

## Know where a compiled wiki helps, and where it does not

Two preregistered studies by the same author bound the benefit:

- On a small research corpus, an LLM-compiled wiki "scored much better at connecting findings across papers," but single-round vector RAG "met the registered test on single-fact groundedness," and the wiki "spent about 21 times more LLM tokens per query" [3].
- On a 709-page LLM-maintained knowledge base, "a capable agent never loaded the large index at all"; it inferred where a page was and read it directly [4].

So engram does not route every question through the graph. Its retrieval rules in `AGENTS.md` send exact-term lookups to `grep` or BM25 first, open only a few Nodes after hybrid search, and keep graph traversal bounded. engram does not depend on one large index file; navigation comes from typed **Edges**, MOCs and search **Projections**. The README's "When to Use" section says not to use engram when `grep` already answers single-fact lookups.

## Keep agent instructions short and explained

Instruction files help, but only up to a point. Across 124 pull requests, the presence of an `AGENTS.md` file was associated with lower median runtime and reduced output token use, with comparable task completion [5]. At the same time, instruction files in real repositories "grow nearly monotonically, more than tripling over their lifetime," because maintainers keep instructions they should have overwritten ("catastrophic remembering"); the paper proposes "prompt comments" as a remedy and reports that they removed most of the excess growth in its experiments [6]. And instruction-following degrades as instructions pile up: even the best frontier models "only achieve 68% accuracy at the max density of 500 instructions," and while some reasoning models stay near-perfect "through 150 or more instructions before declining," others degrade steadily from the start [7].

engram therefore caps `AGENTS.md` below 150 instructions in **Validation** and requires an inline `why` comment on every rule. The cap is a conservative design choice informed by [7], not a threshold any of these papers prescribes.

## Treat memory as an attack surface

Agent memory can be poisoned without direct access to it: MINJA injects malicious records "by only interacting with the agent via queries and output observations" [8]. A-MemGuard defends against this by "comparing reasoning paths derived from multiple related memories" and by storing detected failures as "lessons" that are "consulted before future actions," which "cuts attack success rates by over 95%" in its evaluation [9].

engram applies the same two ideas at the **Egress** Gate: a **Consensus Check** across independent reasoning paths for high-stakes reads, and **Lessons** recorded in **Quarantine**. It also adds what file-based memory makes possible: **Trust Tiers** assigned at **Ingress**, and a **Write Gate** that quarantines rejected writes for human review instead of silently overwriting canonical knowledge.

## Maintain offline, in isolation

Sleep-time compute lets models "think" offline about contexts before queries are presented, reducing the test-time compute needed for the same accuracy by about 5x on the paper's stateful benchmarks [10]. Anthropic describes the same pattern for agent memory: an offline "dreaming" pass that reviews what agents logged and reorganizes the memory store, where memory is written to "a memory store, such as a folder of memory notes" [11].

engram's **Dreaming** is that offline pass, anchored to existing **Claims**. It runs as **Consolidation** in an isolated Git worktree, and its results land one at a time through the **Merge Queue**, so concurrent agents never write to the canonical graph at once.

## Keep files canonical, and everything else disposable

Anthropic's memory tool stores memory as files under a `/memories` path that the application controls: "Memory lives entirely in your application" [12]. engram takes the same position and makes Git the store: Git-tracked Markdown is the only source of truth. Search indexes and graph databases are **Projections** that can be deleted and rebuilt at any time. The default search Projection is qmd, which "combines BM25 full-text search, vector semantic search, and LLM re-ranking—all running locally" [13].

## References

1. Andrej Karpathy, "LLM Wiki" (idea file), GitHub Gist, created 2026-04-04. <https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f>
2. Google Cloud, "Open Knowledge Format (OKF) Specification," Version 0.2. <https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/main/okf/SPEC.md>
3. Theodore O. Cochran, "Single-Round Vector RAG vs an LLM-Compiled Wiki: A Preregistered Comparison on a Small Multi-Domain Research Corpus," arXiv:2605.18490, 2026. <https://arxiv.org/abs/2605.18490>
4. Theodore O. Cochran, "Progressive Disclosure for LLM-Maintained Wiki Knowledge Bases: a Preregistered Ablation," arXiv:2607.04576, 2026. <https://arxiv.org/abs/2607.04576>
5. Jai Lal Lulla, Seyedmoein Mohsenimofidi, Matthias Galster, Jie M. Zhang, Sebastian Baltes, Christoph Treude, "On the Impact of AGENTS.md Files on the Efficiency of AI Coding Agents," arXiv:2601.20404, 2026. <https://arxiv.org/abs/2601.20404>
6. Kushal Chakrabarti, "Why Does CLAUDE.md Keep Growing? Catastrophic Remembering in Agentic Coding," arXiv:2608.11095, 2026. <https://arxiv.org/abs/2608.11095>
7. Daniel Jaroslawicz, Brendan Whiting, Parth Shah, Karime Maamari, "How Many Instructions Can LLMs Follow at Once?," arXiv:2507.11538, 2025. <https://arxiv.org/abs/2507.11538>
8. Shen Dong, Shaochen Xu, Pengfei He, Yige Li, Jiliang Tang, Tianming Liu, Hui Liu, Zhen Xiang, "Memory Injection Attacks on LLM Agents via Query-Only Interaction," arXiv:2503.03704, 2025. <https://arxiv.org/abs/2503.03704>
9. Qianshan Wei, Tengchao Yang, Yaochen Wang, Xinfeng Li, Lijun Li, Zhenfei Yin, Yi Zhan, Thorsten Holz, Zhiqiang Lin, XiaoFeng Wang, "A-MemGuard: A Proactive Defense Framework for LLM-Based Agent Memory," arXiv:2510.02373, 2025. <https://arxiv.org/abs/2510.02373>
10. Kevin Lin, Charlie Snell, Yu Wang, Charles Packer, Sarah Wooders, Ion Stoica, Joseph E. Gonzalez, "Sleep-time Compute: Beyond Inference Scaling at Test-time," arXiv:2504.13171, 2025. <https://arxiv.org/abs/2504.13171>
11. Anthropic, "The components of agent memory," 2026-11-06. <https://www.anthropic.com/research/components-of-agent-memory>
12. Anthropic, "Memory tool," Claude Platform documentation. <https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool>
13. "qmd," GitHub repository `tobi/qmd`. <https://github.com/tobi/qmd>
