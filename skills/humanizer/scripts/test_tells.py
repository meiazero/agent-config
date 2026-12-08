"""Tests for skills/humanizer/scripts/tells.py."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "tells.py"
SPEC = importlib.util.spec_from_file_location("tells", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
tells = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tells)


class TellsTests(unittest.TestCase):
    def test_scans_prose_between_leading_horizontal_rules(self) -> None:
        for prose in ("Vibrant tapestry intro — here.", "Note: this tapestry — here."):
            with self.subTest(prose=prose):
                sample = "---\n\n" + prose + "\n\n---\n\nBody line.\n"
                result = subprocess.run(
                    [sys.executable, str(SCRIPT_PATH), "--check"],
                    input=sample,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("<stdin>:3:§8:", result.stdout)
                self.assertIn("<stdin>:3:§15:", result.stdout)

    def test_skips_frontmatter_nested_fences_and_numeric_en_dash(self) -> None:
        sample = (
            "---\n"
            "title: Vibrant Tapestry — Demo\n"
            "---\n\n"
            "## Running API tests\n\n"
            "The project ran from 1989–1995 with `--fix` enabled. Press ⎋ to close.\n\n"
            "````markdown\n"
            "```python\n"
            "# inner fence must not close outer fence\n"
            "```\n"
            "Additionally, this vibrant tapestry — inside outer fence — is still code.\n"
            "````\n"
        )
        self.assertEqual(tells.scan_text(sample, "doc.md", skip_frontmatter=True), [])
        result = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--check", "--skip-frontmatter"],
            input=sample,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_detects_mechanical_tells_and_link_target_placeholders(self) -> None:
        sample = (
            "## Strategic Negotiations And Global Partnerships\n\n"
            "Additionally, this vibrant tapestry — announced today — blends **A**, **B**, and **C**.\n"
            "He said “hello” 1️⃣ [Citation](https://example.com/source1) "
            "https://example.org/?utm_source=chatgpt.com\n"
        )
        findings = tells.scan_text(sample, "doc.md")
        tags = {line.split(":")[2] for line in findings}
        self.assertEqual(tags, {"§8", "§15", "§16", "§18", "§19", "§20", "§25", "§26"})
        self.assertTrue(any("§19" in f for f in tells.scan_text("Fast forward ⏩ now.\n", "doc.md")))

    def test_cli_check_exit_codes(self) -> None:
        bad = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--check"],
            input="See [Citation](https://example.com/source1).\n",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(bad.returncode, 1)
        self.assertIn("§25", bad.stdout)

        ok = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "--check"],
            input="Plain prose with no tells.\n",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ok.returncode, 0)


if __name__ == "__main__":
    unittest.main()
