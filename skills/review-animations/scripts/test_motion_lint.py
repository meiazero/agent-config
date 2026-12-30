"""Tests for skills/review-animations/scripts/motion_lint.py."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "motion_lint.py"


class MotionLintTests(unittest.TestCase):
    def lint(self, name: str, text: str) -> tuple[int, list[str]]:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / name
            path.write_text(text, encoding="utf-8")
            proc = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True, check=False)
        rules = [line.split(": ")[1] for line in proc.stdout.splitlines() if not line.startswith("ok")]
        return proc.returncode, rules

    def test_flags_each_rule(self) -> None:
        css = (
            "a { transition: all 1s; }\nb { transform: scale(0); }\nc { animation: x 1s ease-in; }\n"
            "d:hover { transform: scale(1.1); }\nbody { user-select: none; }\n"
        )
        self.assertEqual(
            self.lint("a.css", css),
            (1, ["transition-all", "scale-zero", "ease-in", "ungated-hover", "page-user-select"]),
        )
        self.assertEqual(
            self.lint("a.html", '<meta content="maximum-scale=1, user-scalable=no">')[1], ["zoom-disabled"]
        )
        self.assertEqual(
            self.lint("a.tsx", "runOnJS(f)();\nPanResponder.create();\n<m.div initial={{ scale: 0 }} />")[1],
            ["run-on-js", "pan-responder", "scale-zero"],
        )

    def test_accepts_the_correct_forms(self) -> None:
        css = (
            "a { transition: opacity 1s ease-in-out; transform: scale(0.95); }\n/* transition: all */\n"
            "@media (hover: hover) and (pointer: fine) { a:hover { transform: scale(1.1); } }\n"
            "a:hover { color: red; }\nbutton { user-select: none; }\n"
            "b { transition: all 1s; } /* motion-lint-ignore: demo */\n"
        )
        self.assertEqual(self.lint("a.css", css), (0, []))

    def test_glob_string_does_not_open_a_comment(self) -> None:
        source = 'const g = "src/*.tsx";\nconst s = { transition: "all 0.2s" };\n/** transition: all */\n'
        self.assertEqual(self.lint("a.js", source), (1, ["transition-all"]))

    def test_named_paths_are_linted_but_nested_build_output_is_not(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            build = Path(tmp) / "build"
            (build / "node_modules").mkdir(parents=True)
            for path in (build / "a.css", build / "node_modules" / "b.css"):
                path.write_text("a { transition: all 1s; }\n", encoding="utf-8")
            for target in (build, build / "a.css"):
                proc = subprocess.run(
                    [sys.executable, str(SCRIPT), str(target)], capture_output=True, text=True, check=False
                )
                self.assertEqual((proc.returncode, len(proc.stdout.splitlines())), (1, 1))

    def test_no_files_is_not_a_pass(self) -> None:
        self.assertEqual(self.lint("a.txt", "transition: all")[0], 2)


if __name__ == "__main__":
    unittest.main()
