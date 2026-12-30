#!/usr/bin/env python3
"""Validate BrandPilot AI repository structure and local README links."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "SKILL.md",
    "README.md",
    "references/brand-strategy-and-positioning.md",
    "references/naming-and-verbal-identity.md",
    "references/visual-identity-and-guidelines.md",
    "scripts/validate_skill.py",
    ".github/workflows/validate-skill.yml",
    "LICENSE",
]


def fail(message: str) -> None:
    print(f"ERROR: {message}")
    sys.exit(1)


def main() -> None:
    for relative in REQUIRED:
        if not (ROOT / relative).is_file():
            fail(f"Missing required file: {relative}")

    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", skill, re.DOTALL)
    if not match:
        fail("SKILL.md must start with YAML frontmatter")
    frontmatter = match.group(1)
    name = re.search(r"^name:\s*([^\n]+)\s*$", frontmatter, re.MULTILINE)
    description = re.search(r"^description:\s*(.+?)\s*$", frontmatter, re.MULTILINE)
    if not name or name.group(1).strip().strip("'\"") != "brandpilot-ai-skill":
        fail("Frontmatter name must be brandpilot-ai-skill")
    if not description or not description.group(1).strip():
        fail("Frontmatter description must be non-empty")
    if len(description.group(1).strip().strip("'\"")) > 1024:
        fail("Frontmatter description must be 1024 characters or fewer")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if not re.search(r"^#\s+.+", readme, re.MULTILINE):
        fail("README.md must contain a top-level heading")
    for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", readme):
        if target.startswith(("https://", "http://", "#", "mailto:")):
            continue
        local = target.split("#", 1)[0]
        if local and not (ROOT / local).exists():
            fail(f"Broken README link: {target}")

    print("BrandPilot AI validation passed.")


if __name__ == "__main__":
    main()
