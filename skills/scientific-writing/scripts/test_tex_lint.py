"""Tests for skills/scientific-writing/scripts/tex_lint.py."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "tex_lint.py"


class TexLintTests(unittest.TestCase):
    def lint(self, text: str, *flags: str) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.tex"
            path.write_text(text, encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(path), *flags], capture_output=True, text=True, check=False
            )
        return proc.returncode, proc.stdout

    def test_flags_table_and_reference_rules(self) -> None:
        for source, expected in (
            (r"\resizebox{\linewidth}{!}{\begin{tabular}{l}a\end{tabular}}", "distort"),
            ("\\scalebox{0.8}{%\n\\begin{tabular}{l}a\\end{tabular}}", "distort"),
            (r"\begin{tabular}{l|r} a & b \end{tabular}", "vertical"),
            (r"\begin{tabularx}{\linewidth}{|X|r|} a \end{tabularx}", "vertical"),
            (r"\resizebox{\textwidth}{!}{\footnotesize\begin{tabular}{l}a\end{tabular}}", "distort"),
            ("\\scalebox{1}{" + "x" * 400 + r"\begin{tabular}{l}a\end{tabular}}", "distort"),
            (r"\begin{tabular}{l!{\vrule}r} a & b \end{tabular}", "vertical"),
            ("\\hline", "toprule"),
            (r"\bibitem{a} A", ".bib"),
        ):
            with self.subTest(source):
                code, out = self.lint(source)
                self.assertEqual(code, 1)
                self.assertIn(expected, out)

    def test_accepts_booktabs_comments_and_separators(self) -> None:
        source = (
            "% \\hline\nx \\\\% \\hline\n"
            + r"\begin{tabular}[t]{@{|}l r@{}}\toprule $|x|$ & 5\% \\ \bottomrule\end{tabular}"
            + "\n\\begin{figure}\\resizebox{\\linewidth}{!}{\\input{a}}\\end{figure}"
        )
        self.assertEqual(self.lint(source)[0], 0)

    def test_abnt_rules_follow_the_class(self) -> None:
        cls = "\\documentclass[a4paper]{UFCdoc}\n"
        good = r"\begin{ufcfigure}{1cm}\caption{a}\fonte{b}\end{ufcfigure}"
        self.assertEqual(self.lint(cls + good)[0], 0)
        self.assertIn("ufcfigure, not figure", self.lint(cls + r"\begin{figure}x\end{figure}")[1])
        self.assertIn("no \\fonte", self.lint(r"\begin{ufctable}{1cm}\caption{a}\end{ufctable}", "--abnt")[1])
        self.assertIn("above", self.lint(cls + r"\begin{ufctable}{1cm}\fonte{b}\caption{a}\end{ufctable}")[1])


if __name__ == "__main__":
    unittest.main()
