"""Tests for skills/humanizer/scripts/tells.py."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "tells.py"
SPEC = importlib.util.spec_from_file_location("tells", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
tells = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tells)


class TellsTests(unittest.TestCase):
    def test_skips_frontmatter_fenced_code_and_numeric_en_dash(self) -> None:
        sample = (
            "---\n"
            "title: Vibrant Tapestry — Demo\n"
            "---\n\n"
            "## Running API tests\n\n"
            "The project ran from 1989–1995 with `--fix` enabled.\n\n"
            "```python\n"
            "# delve into vibrant — tapestry 🚀\n"
            "```\n"
        )
        self.assertEqual(tells.scan_text(sample, "doc.md"), [])

    def test_detects_mechanical_tells(self) -> None:
        sample = (
            "## Strategic Negotiations And Global Partnerships\n\n"
            "Additionally, this vibrant tapestry — announced today — blends **A**, **B**, and **C**.\n"
            "He said “hello” 🚀 [Your Name] https://example.com/?utm_source=chatgpt.com\n"
        )
        findings = tells.scan_text(sample, "doc.md")
        tags = {line.split(":")[2] for line in findings}
        self.assertEqual(tags, {"§8", "§15", "§16", "§18", "§19", "§20", "§25", "§26"})


if __name__ == "__main__":
    unittest.main()
