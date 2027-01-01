#!/usr/bin/env python3

import argparse
from pathlib import Path
import sys

from validate_skills import ROOT, SKILLS_DIR, SKILL_NAME_PATTERN, read_version, release_notes


def main() -> int:
    parser = argparse.ArgumentParser(description="读取指定 Skill 的发布信息")
    parser.add_argument("skill")
    parser.add_argument("field", choices=("version", "notes"))
    args = parser.parse_args()
    if not SKILL_NAME_PATTERN.fullmatch(args.skill):
        parser.error("Skill 名称格式无效")

    skill_dir: Path = SKILLS_DIR / args.skill
    if not skill_dir.is_dir() or skill_dir.resolve().parent != SKILLS_DIR.resolve():
        parser.error("Skill 目录不存在或不在 skills 下")
    try:
        version = read_version(skill_dir / "SKILL.md")
        notes = release_notes(skill_dir, version)
    except (OSError, UnicodeDecodeError, ValueError) as error:
        print(f"{skill_dir.relative_to(ROOT)}: {error}", file=sys.stderr)
        return 1
    print(version if args.field == "version" else notes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
