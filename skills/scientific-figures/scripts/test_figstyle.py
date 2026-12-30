# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib", "numpy"]
# ///
"""Checks the venue, palette, look, and LaTeX options of assets/orx_figstyle.py."""

import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).parents[1] / "assets"))
import orx_figstyle as fs


class StyleTest(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def audit(self, width, xlabel="Época", ylabel="Perda (nats)"):
        """Draw one line per cycle color, save it, and return the audit text."""
        fig, ax = fs.figure(width=width)
        for i in range(len(mpl.rcParams["axes.prop_cycle"])):
            ax.plot([0, 1, 2], [i, i + 0.5, i + 0.7])
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        err = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stderr(err):
            for path in fs.save(fig, f"{tmp}/fig"):
                self.assertGreater(Path(path).stat().st_size, 0)
        return err.getvalue()

    def test_defaults_undo_every_option(self):
        fs.use_style()
        before = dict(mpl.rcParams)
        fs.use_style(venue="ieee", palette="muted", linestyles=True, boxed=True, usetex=True)
        fs.use_style()
        after = dict(mpl.rcParams)
        # The preamble is inert while text.usetex is off.
        before.pop("text.latex.preamble"), after.pop("text.latex.preamble")
        self.assertEqual(before, after)

    def test_every_palette_draws_with_line_styles(self):
        for name, colors in fs.PALETTES.items():
            with self.subTest(name):
                fs.use_style(palette=name, linestyles=True)
                self.assertEqual(mpl.rcParams["axes.prop_cycle"].by_key()["color"], colors)
                styles = mpl.rcParams["axes.prop_cycle"].by_key()["linestyle"]
                self.assertEqual(len(set(map(str, styles))), len(colors))
                self.assertNotIn("width", self.audit(fs.COLUMN))

    def test_explicit_color_keeps_the_line_style(self):
        fs.use_style(linestyles=True)
        _, ax = fs.figure()
        styles = [ax.plot([0, 1], [i, i], color="k")[0].get_linestyle() for i in range(3)]
        self.assertEqual(styles, ["-", "--", ":"])

    def test_venue_sets_text_size_and_accepted_widths(self):
        for venue, size, width in (("ieee", 8, fs.IEEE_COLUMN), ("nature", 7, fs.NATURE_WIDE)):
            with self.subTest(venue):
                fs.use_style(venue=venue)
                self.assertEqual(mpl.rcParams["xtick.labelsize"], size)
                self.assertNotIn("width", self.audit(width))
                self.assertIn("width", self.audit(fs.COLUMN))

    def test_soft_fills_draw_bars_with_their_outline_and_hatch(self):
        fs.use_style()
        _, ax = fs.figure()
        for i, (name, (fill, edge, hatch)) in enumerate(fs.SOFT.items()):
            bar = ax.bar([i], [1], **fs.soft(name))[0]
            self.assertEqual(mpl.colors.to_hex(bar.get_facecolor()).upper(), fill)
            self.assertEqual(mpl.colors.to_hex(bar.get_edgecolor()).upper(), edge)
            self.assertEqual(bar.get_hatch() or "", hatch)

    def test_si_ticks_label_the_value_they_mark(self):
        fs.use_style()
        _, ax = fs.figure()
        fs.si_ticks(ax)
        label = ax.xaxis.get_major_formatter()
        for value, text in (
            (0, "0"),
            (0.25, "0.25"),
            (1250, "1.25k"),
            (-1750, "-1.75k"),
            (2500, "2.5k"),
            (100250, "100.25k"),
            (131072, "131.072k"),
            (999999.9999999999, "1M"),
            (340e6, "340M"),
            (7e9, "7B"),
        ):
            self.assertEqual(label(value, 0), text)

    def test_boxed_draws_the_full_frame(self):
        fs.use_style(boxed=True)
        _, ax = fs.figure()
        self.assertTrue(ax.spines["top"].get_visible() and ax.spines["right"].get_visible())

    @unittest.skipUnless(shutil.which("latex") and shutil.which("dvipng"), "LaTeX not installed")
    def test_usetex_renders_accents_and_still_flags_missing_labels(self):
        for venue, width in ((None, fs.COLUMN), ("ieee", fs.IEEE_COLUMN)):
            for family in ("serif", "sans"):
                with self.subTest(venue=venue, family=family):
                    fs.use_style(venue=venue, family=family, usetex=True)
                    self.assertTrue(mpl.rcParams["text.usetex"])
                    self.assertIn("clean", self.audit(width))
                    self.assertIn("no x label", self.audit(width, xlabel=""))


if __name__ == "__main__":
    unittest.main()
