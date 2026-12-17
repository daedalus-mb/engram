"""Check that built engram-kg distributions ship templates/ and integrations/.

Usage: python .github/scripts/check_dist.py DIST_DIR [--expect-version X.Y.Z]
"""

from __future__ import annotations

import argparse
from pathlib import Path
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
    with tarfile.open(sdist) as tf:
        # Strip the leading "engram_kg-X.Y.Z/" directory.
        sdist_names = {name.split("/", 1)[1] for name in tf.getnames() if "/" in name}

    problems = [f"wheel missing {m}" for m in _missing(wheel_names, WHEEL_REQUIRED)]
    problems += [f"sdist missing {m}" for m in _missing(sdist_names, SDIST_REQUIRED)]

    if args.expect_version:
        for artifact in (wheel, sdist):
            if f"-{args.expect_version}" not in artifact.name:
                problems.append(f"{artifact.name} does not carry version {args.expect_version}")

    if problems:
        for problem in problems:
            print(f"ERROR: {problem}", file=sys.stderr)
        return 1
    print(f"OK: {wheel.name} and {sdist.name} include templates/ and integrations/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
