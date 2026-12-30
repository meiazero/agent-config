"""Tests for the skill metadata and script reference rules in scripts/check-docs.py."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "check-docs.py"


class CheckDocsTests(unittest.TestCase):
    def check(self, skill: str) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "skills" / "demo"
            (folder / "scripts").mkdir(parents=True)
            (folder / "scripts" / "run").touch()
            (folder / "SKILL.md").write_text(skill, encoding="utf-8")
            proc = subprocess.run(
                ["uv", "run", "--quiet", "--script", str(SCRIPT), tmp], capture_output=True, text=True, check=False
            )
        return proc.returncode, proc.stderr

    def test_valid_skill_passes(self) -> None:
        self.assertEqual(self.check("---\nname: demo\ndescription: Do it.\n---\nRun `scripts/run <x>`.\n"), (0, ""))

    def test_path_with_other_characters_is_not_cut(self) -> None:
        for root in ("~/Projects/tools/agent-config", "<agent-config>"):
            self.assertEqual(
                self.check(f"---\nname: demo\ndescription: Do it.\n---\nRun `{root}/scripts/run@local`.\n"), (0, "")
            )

    def test_reports_metadata_and_missing_script(self) -> None:
        code, err = self.check(
            f"---\nname: other\ndescription: {'a' * 1025}\n---\n"
            "Run `scripts/gone` and `~/Projects/tools/agent-config/scripts/gone2` "
            "or `<agent-config>/scripts/gone3 .`.\n"
        )
        self.assertEqual(code, 1)
        for expected in (
            "must match its directory",
            "longer than 1024",
            "missing script: scripts/gone",
            "missing repo file: scripts/gone2",
            "missing repo file: scripts/gone3",
        ):
            self.assertIn(expected, err)


if __name__ == "__main__":
    unittest.main()
