"""Keep README.md and docs/cli.md true to the CLI.

The README marks the blocks under test with ``<!-- readme-test: NAME -->``
comments; each marker applies to the next fenced code block. The quickstart
commands run in a temporary directory against a copy of the demo vault, so
nothing is written into the repository.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import shlex
import shutil

import pytest

from engram import cli

REPO_ROOT = Path(__file__).resolve().parents[1]
README = REPO_ROOT / "README.md"
CLI_DOC = REPO_ROOT / "docs" / "cli.md"
DEMO_VAULT = REPO_ROOT / "examples" / "demo-vault"

_MARKED_BLOCK = re.compile(
    r"<!-- readme-test: (?P<name>[\w-]+) -->\s*\n```[\w-]*\n(?P<body>.*?)\n```",
    re.DOTALL,
)
_LATENCY = re.compile(r"lat=[0-9.]+ms")


def _read(path: Path) -> str:
    # Universal newlines turn CRLF into LF, so a Windows checkout parses the same.
    return path.read_text(encoding="utf-8")


def _blocks() -> dict[str, str]:
    blocks: dict[str, str] = {}
    for match in _MARKED_BLOCK.finditer(_read(README)):
        name = match.group("name")
        assert name not in blocks, f"duplicate readme-test marker {name!r}"
        blocks[name] = match.group("body")
    return blocks


def _commands(block: str) -> list[list[str]]:
    commands = []
    for line in block.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        argv = shlex.split(line)
        assert argv[0] == "engram", f"README quickstart line is not an engram command: {line}"
        commands.append(argv[1:])
    return commands


def _normalize(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\\", "/")
    return _LATENCY.sub("lat=<ms>", text).strip()


def _run(argv: list[str], capsys: pytest.CaptureFixture[str]) -> str:
    code = cli.main(argv)
    out = capsys.readouterr().out
    assert code == 0, f"engram {' '.join(argv)} exited {code}:\n{out}"
    return out


def test_readme_has_every_marked_block() -> None:
    assert set(_blocks()) == {"init", "demo", "demo-output"}


def test_readme_init_quickstart_runs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(tmp_path)
    for argv in _commands(_blocks()["init"]):
        _run(argv, capsys)


def test_readme_demo_quickstart_matches_sample_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Egress writes metrics.jsonl into the vault, so run against a copy.
    shutil.copytree(DEMO_VAULT, tmp_path / "examples" / "demo-vault")
    monkeypatch.chdir(tmp_path)

    sample_parts = []
    for argv in _commands(_blocks()["demo"]):
        out = _run(argv, capsys)
        if argv[0] == "egress":
            assert "RECALLED_MEMORY_NONCE_" in out, out
        if (argv[0] == "validate" and "--root" in argv) or argv[0] == "bench":
            sample_parts.append(out)

    assert _normalize("".join(sample_parts)) == _normalize(_blocks()["demo-output"])


def _parser_commands() -> dict[str, bool]:
    """Map each CLI subcommand to whether its help marks it experimental."""
    parser = cli.build_parser()
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            return {
                choice.dest: (choice.help or "").startswith("[experimental]")
                for choice in action._choices_actions
            }
    raise AssertionError("engram CLI has no subcommands")


def _documented_commands(text: str) -> list[tuple[str, bool]]:
    rows = re.findall(r"^\| `engram ([\w-]+)`( \*\(experimental\)\*)? \|", text, re.MULTILINE)
    return [(name, bool(flag)) for name, flag in rows]


def test_cli_doc_matches_parser() -> None:
    documented = _documented_commands(_read(CLI_DOC))
    names = [name for name, _ in documented]
    assert len(names) == len(set(names)), "docs/cli.md lists a command twice"
    assert dict(documented) == _parser_commands()

    count = len(_parser_commands())
    for path in (CLI_DOC, README):
        assert f"All {count} " in _read(path), f"{path.name} does not state the command count {count}"


def test_readme_core_commands_are_stable() -> None:
    commands = _parser_commands()
    for name, experimental in _documented_commands(_read(README)):
        assert name in commands, f"README lists unknown command engram {name}"
        assert not experimental and not commands[name], f"README core table lists experimental engram {name}"
