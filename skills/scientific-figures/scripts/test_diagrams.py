"""Compiles every TikZ template in references/ and checks its printed width."""

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).parents[1]
PREAMBLE = (SKILL / "assets/orx-tikz-preamble.tex").read_text()
SERIF = PREAMBLE.replace(r"\usepackage{tgheros}", r"\usepackage{tgtermes,newtxmath}").replace(
    r"\newcommand{\orxfont}{\sffamily}", r"\newcommand{\orxfont}{\rmfamily}"
)
WIDTHS = {"COLUMN": 234, "TEXT": 396, "WIDE": 486}  # points, as in orx_figstyle.py
BLOCK = re.compile(r"```latex\n((?:(?!```).)*?\\begin\{tikzpicture\}.*?)```", re.S)


def templates():
    for ref in ("diagram.md", "structures.md"):
        for block in BLOCK.findall((SKILL / "references" / ref).read_text()):
            named = re.match(r"% (figs/\S+\.tex): (\w+)", block)
            yield (named[1], named[2], block) if named else (ref, "TEXT", block)


@unittest.skipUnless(shutil.which("pdflatex") and shutil.which("pdfinfo"), "LaTeX not installed")
class DiagramTest(unittest.TestCase):
    def test_templates_compile_within_their_width(self):
        found = list(templates())
        self.assertEqual(len(found), 7)
        self.assertNotEqual(PREAMBLE, SERIF)
        for name, width, body in found:
            for face, preamble in (("sans", PREAMBLE), ("serif", SERIF)):
                with self.subTest(name, face=face), tempfile.TemporaryDirectory() as tmp:
                    Path(tmp, "fig.tex").write_text(preamble + body)
                    run = subprocess.run(
                        ["pdflatex", "-halt-on-error", "-interaction=nonstopmode", "fig.tex"],
                        cwd=tmp, capture_output=True, text=True, errors="replace",
                    )
                    self.assertEqual(run.returncode, 0, run.stdout[-1500:])
                    info = subprocess.run(
                        ["pdfinfo", "fig.pdf"], cwd=tmp, capture_output=True, text=True
                    ).stdout
                    points = float(re.search(r"Page size:\s+([\d.]+)", info)[1])
                    self.assertLessEqual(points, WIDTHS[width] + 1)


if __name__ == "__main__":
    unittest.main()
