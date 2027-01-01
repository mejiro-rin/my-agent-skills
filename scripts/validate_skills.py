#!/usr/bin/env python3

from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / "skills"
SKILL_NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VERSION_PATTERN = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")


def read_version(path: Path) -> str:
    """Read the quoted version from the metadata block used in this repository."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("缺少 YAML frontmatter")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        raise ValueError("缺少 YAML frontmatter 结束标记")
    frontmatter = lines[1:end]
    starts = [i for i, line in enumerate(frontmatter) if line == "metadata:"]
    if len(starts) != 1:
        raise ValueError("必须包含一个 metadata 块")
    values = []
    for line in frontmatter[starts[0] + 1:]:
        if line.strip() and not line.startswith(" "):
            break
        if re.match(r"^  version:", line):
            match = re.fullmatch(r'  version: "([^"]+)"', line)
            if not match:
                raise ValueError('version 必须使用双引号，例如 version: "0.1.0"')
            values.append(match.group(1))
    if len(values) != 1 or not VERSION_PATTERN.fullmatch(values[0]):
        raise ValueError("metadata.version 必须是唯一的 MAJOR.MINOR.PATCH 版本号")
    return values[0]


def release_notes(skill_dir: Path, version: str) -> str:
    """Extract the current version's changelog section."""
    changelog = skill_dir / "CHANGELOG.md"
    if not changelog.is_file():
        raise ValueError("缺少 CHANGELOG.md")
    content = changelog.read_text(encoding="utf-8")
    heading = re.compile(r"^## \[" + re.escape(version) + r"\] - (\d{4}-\d{2}-\d{2})\s*$", re.M)
    matches = list(heading.finditer(content))
    if len(matches) != 1:
        raise ValueError(f"CHANGELOG.md 必须包含一个版本标题 ## [{version}] - YYYY-MM-DD")
    section = content[matches[0].end():]
    section = re.split(r"^## ", section, maxsplit=1, flags=re.M)[0].strip()
    if not section or not re.search(r"^\s*[-*] \S", section, re.M):
        raise ValueError("当前版本的变更日志必须包含变更条目")
    return section


def parse_frontmatter(path: Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("缺少 YAML frontmatter 起始标记")

    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise ValueError("缺少 YAML frontmatter结束标记")

    fields: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, separator, value = line.partition(":")
        if not separator:
            raise ValueError(f"frontmatter 行无法解析：{line}")
        fields[key.strip()] = value.strip().strip("\"'")

    return fields


def validate() -> list[str]:
    errors: list[str] = []

    if not SKILLS_DIR.is_dir():
        return [f"{SKILLS_DIR.relative_to(ROOT)}: skills 目录不存在"]

    skill_dirs = sorted(path for path in SKILLS_DIR.iterdir() if path.is_dir())
    if not skill_dirs:
        return ["skills: 未发现任何 Skill 目录"]

    for skill_dir in skill_dirs:
        skill_name = skill_dir.name
        relative_dir = skill_dir.relative_to(ROOT)

        if not SKILL_NAME_PATTERN.fullmatch(skill_name):
            errors.append(f"{relative_dir}: 目录名必须使用小写字母、数字和连字符")

        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            errors.append(f"{relative_dir}: 缺少 SKILL.md")
            continue

        try:
            fields = parse_frontmatter(skill_file)
        except (OSError, UnicodeDecodeError, ValueError) as error:
            errors.append(f"{skill_file.relative_to(ROOT)}: {error}")
            continue

        for field in ("name", "description"):
            if not fields.get(field):
                errors.append(f"{skill_file.relative_to(ROOT)}: 缺少或为空的 frontmatter 字段 `{field}`")

        if fields.get("name") and fields["name"] != skill_name:
            errors.append(
                f"{skill_file.relative_to(ROOT)}: frontmatter name `{fields['name']}` "
                f"与目录名 `{skill_name}` 不一致"
            )

        try:
            version = read_version(skill_file)
            release_notes(skill_dir, version)
        except (OSError, UnicodeDecodeError, ValueError) as error:
            errors.append(f"{relative_dir}: {error}")

    result = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "*.DS_Store", "**/.DS_Store", "*._.DS_Store", "**/._.DS_Store"],
        check=False,
        capture_output=True,
        text=True,
    )
    cache_files = sorted(path.strip() for path in result.stdout.splitlines() if path.strip())
    for cache_file in cache_files:
        errors.append(f"{cache_file}: 不应提交系统缓存文件")

    return errors


def main() -> int:
    errors = validate()
    if errors:
        print("Skill 校验失败：", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print("Skill 校验通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
