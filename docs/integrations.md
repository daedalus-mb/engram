# Agent integrations

`engram integrate` wires engram into **OpenCode**, **Claude Code**, or **Google Antigravity**. It is opt-in and non-destructive; preview its changes first with `--dry-run`:

```bash
engram integrate opencode --dry-run
engram integrate claude --scope project
engram integrate antigravity --scope project
engram integrate all --scope project --with-git-hook
```

## What each integration installs

| Layer / Platform | Installed Artifacts | Behavior |
| :--- | :--- | :--- |
| **Shared Core** ([`integrations/common/`](../integrations/common/)) | `AGENTS.snippet.md` (<=15 lines), 4 skills (`engram`, `engram-ingest`, `engram-validate`, `engram-dream`), `post-commit` hook | Behavioral routing, 5-route retrieval, detached background reindex |
| **OpenCode** ([`integrations/opencode/`](../integrations/opencode/)) | `/engram/ingest`, `/engram/validate`, `/engram/dream` (`subagent: true`), `plugins/engram.js`, `opencode.example.jsonc` | Enforces `_sources/`/`_archive/` immutability; reuses `.claude/skills/` to avoid duplicate skill collisions |
| **Claude Code** ([`integrations/claude-code/`](../integrations/claude-code/)) | `settings.json` (`PreToolUse`, `PostToolUse`, `SessionStart` `compact`), 2-line `CLAUDE.md` pointer, `mcp.example.json` | Exits `2` on immutable-zone blocks; sets `disable-model-invocation: true` on `engram-ingest` and `engram-dream` |
| **Google Antigravity** ([`integrations/antigravity/`](../integrations/antigravity/)) | `.agents/rules/engram.md` (`trigger: glob`), `.agents/hooks.json` (`write_file\|edit_file`), `mcp_config.example.json` | Emits `{"decision": "terminate", ...}` on immutable-zone writes; no-ops if `engram` is absent |
| **GitHub Actions** ([`integrations/github-actions/engram-ci.yml`](../integrations/github-actions/engram-ci.yml)) | `engram-ci.yml` | Runs `engram validate`, `engram attest verify`, and `engram export-catalog --dry-run` |

> [!NOTE]
> `engram integrate` never overwrites an existing `AGENTS.md`, `CLAUDE.md`, `.claude/settings.json`, or `.agents/hooks.json`. It merges JSON hook entries idempotently, or writes `.example` files alongside instructions.

For platform-specific setup and team safety notes, see [SETUP.md](../SETUP.md#5-agent-integration-opencode-claude-code-google-antigravity).
