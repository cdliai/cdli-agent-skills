"""Sanity-check every skill folder before it ships.

Each top-level directory with a SKILL.md must have YAML frontmatter whose
`name` matches the folder name and whose `description` is present and
short enough for agent runtimes to load (1024 characters).
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def check(skill_md: Path) -> list[str]:
    folder = skill_md.parent.name
    text = skill_md.read_text(encoding="utf-8")
    match = FRONTMATTER.match(text)
    if not match:
        return [f"{folder}: SKILL.md has no --- frontmatter block at the top"]

    fields = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip()

    problems = []
    if fields.get("name") != folder:
        problems.append(f"{folder}: name is {fields.get('name')!r}, expected {folder!r}")
    description = fields.get("description", "")
    if not description:
        problems.append(f"{folder}: description is missing")
    elif len(description) > 1024:
        problems.append(f"{folder}: description is {len(description)} chars (max 1024)")
    return problems


def main() -> int:
    skills = sorted(ROOT.glob("*/SKILL.md"))
    if not skills:
        print("no skills found")
        return 1
    problems = [p for s in skills for p in check(s)]
    for p in problems:
        print(f"error: {p}")
    print(f"checked {len(skills)} skills, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
