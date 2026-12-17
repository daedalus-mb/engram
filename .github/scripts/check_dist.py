"""Check built engram-kg distributions before they are published.

Checks that the wheel and sdist ship templates/ and integrations/, and that the
README in the wheel metadata has no relative links or images left, since PyPI
cannot resolve them.

Usage: python .github/scripts/check_dist.py DIST_DIR [--expect-version X.Y.Z]
"""

from __future__ import annotations

import argparse
import email
from pathlib import Path
import re
import sys
import tarfile
import zipfile

WHEEL_REQUIRED = (
    "engram/__init__.py",
    "engram/cli.py",
    "engram/templates/AGENTS.md",
    "engram/templates/schema/engram.yaml",
    "engram/templates/schema/engram.schema.json",
    "engram/templates/schema/allowlist.yaml",
    "engram/templates/nodes/concept.md",
    "engram/templates/hooks/post-commit",
    "engram/integrations/common/AGENTS.snippet.md",
    "engram/integrations/opencode/commands/engram/validate.md",
    "engram/integrations/github-actions/engram-ci.yml",
)

SDIST_REQUIRED = (
    "pyproject.toml",
    "src/engram/__init__.py",
    "templates/AGENTS.md",
    "templates/schema/engram.yaml",
    "integrations/common/AGENTS.snippet.md",
    "integrations/opencode/commands/engram/validate.md",
)


def _one(dist: Path, pattern: str) -> Path:
    found = sorted(dist.glob(pattern))
    if len(found) != 1:
        sys.exit(f"expected exactly one {pattern} in {dist}, found {[p.name for p in found]}")
    return found[0]


_FENCED_CODE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.MULTILINE | re.DOTALL)
_INLINE_CODE = re.compile(r"`[^`\n]*`")
_MD_TARGET = re.compile(r"\]\(([^)\s]+)")
_HTML_ATTR = re.compile(r"\b(src|href)=\"([^\"]*)\"")
_IMG_SRC = re.compile(r"<img\b[^>]*?\bsrc=\"([^\"]*)\"")
_ABSOLUTE = ("http://", "https://", "#", "mailto:")
_REPO_URL = re.compile(r"https://(?:raw\.githubusercontent\.com/kasimlohar/engram|github\.com/kasimlohar/engram/blob)/([^/]+)/")


def _readme_problems(wheel: zipfile.ZipFile, version: str | None) -> list[str]:
    """Return relative or unpinned links left in the wheel's README metadata."""
    metadata = next(n for n in wheel.namelist() if n.endswith(".dist-info/METADATA"))
    message = email.message_from_bytes(wheel.read(metadata))
    # Metadata 2.1+ stores the long description in the message body.
    readme = str(message.get_payload())
    if not readme.strip():
        return ["wheel METADATA has no README description"]

    prose = _INLINE_CODE.sub("", _FENCED_CODE.sub("", readme))
    problems = []
    targets = _MD_TARGET.findall(prose) + [value for _, value in _HTML_ATTR.findall(prose)]
    for target in targets:
        if not target.startswith(_ABSOLUTE):
            problems.append(f"README metadata keeps relative link {target!r}")
    for src in _IMG_SRC.findall(prose):
        if not src.startswith("https://raw.githubusercontent.com/"):
            problems.append(f"README metadata <img> is not served from raw.githubusercontent.com: {src!r}")
    if version:
        for ref in _REPO_URL.findall(prose):
            if ref != f"v{version}":
                problems.append(f"README metadata links to {ref!r} instead of tag v{version}")
    return problems


def _missing(names: set[str], required: tuple[str, ...]) -> list[str]:
    return [req for req in required if req not in names]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("dist", type=Path)
    parser.add_argument("--expect-version")
    args = parser.parse_args()

    wheel = _one(args.dist, "engram_kg-*.whl")
    sdist = _one(args.dist, "engram_kg-*.tar.gz")

    with zipfile.ZipFile(wheel) as zf:
        wheel_names = set(zf.namelist())
        readme_problems = _readme_problems(zf, args.expect_version)
    with tarfile.open(sdist) as tf:
        # Strip the leading "engram_kg-X.Y.Z/" directory.
        sdist_names = {name.split("/", 1)[1] for name in tf.getnames() if "/" in name}

    problems = [f"wheel missing {m}" for m in _missing(wheel_names, WHEEL_REQUIRED)]
    problems += [f"sdist missing {m}" for m in _missing(sdist_names, SDIST_REQUIRED)]
    problems += readme_problems

    if args.expect_version:
        for artifact in (wheel, sdist):
            if f"-{args.expect_version}" not in artifact.name:
                problems.append(f"{artifact.name} does not carry version {args.expect_version}")

    if problems:
        for problem in problems:
            print(f"ERROR: {problem}", file=sys.stderr)
        return 1
    print(f"OK: {wheel.name} and {sdist.name} include templates/ and integrations/, and the README has absolute links")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
