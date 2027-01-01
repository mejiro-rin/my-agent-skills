from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_skills import read_version, release_notes


class SkillReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.skill_dir = Path(self.temp.name)
        self.skill_file = self.skill_dir / "SKILL.md"

    def test_reads_version_from_metadata(self):
        self.skill_file.write_text(
            '---\nname: example\ndescription: Example\nmetadata:\n  version: "1.2.3"\n---\n',
            encoding="utf-8",
        )
        self.assertEqual(read_version(self.skill_file), "1.2.3")

    def test_rejects_invalid_or_missing_versions(self):
        for metadata in ('version: "1.2.3"', 'metadata:\n  version: "01.2.3"',
                         'metadata:\n  version: "1.2"', 'metadata:\n  version: 1.2.3',
                         'metadata:\n  version: "1.2.3"\n  version: "1.2.4"'):
            with self.subTest(metadata=metadata):
                self.skill_file.write_text(f"---\n{metadata}\n---\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_version(self.skill_file)

    def test_notes_include_only_requested_version(self):
        (self.skill_dir / "CHANGELOG.md").write_text(
            "# Changelog\n\n## [Unreleased]\n\n## [1.2.3] - 2027-01-01\n"
            "\n### Fixed\n\n- 修复关系。\n\n## [1.2.2] - 2026-12-01\n\n- 旧内容。\n",
            encoding="utf-8",
        )
        self.assertEqual(release_notes(self.skill_dir, "1.2.3"), "### Fixed\n\n- 修复关系。")
        with self.assertRaises(ValueError):
            release_notes(self.skill_dir, "1.2.4")


if __name__ == "__main__":
    unittest.main()
