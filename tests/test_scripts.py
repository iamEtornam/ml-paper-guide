"""Tests for scripts/check_paper.py and scripts/paper_plot.py.

Run from the skill folder:  python -m unittest discover -s tests -v
"""
from __future__ import annotations

import io
import sys
import tempfile
import unittest
import warnings
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_paper  # noqa: E402

BAD_TEX = r"""\documentclass{article}
\usepackage{natbib}
% an author comment that arXiv would publish
\begin{document}
\begin{abstract}
We present a novel method. It doesn't need labels.
\end{abstract}

\section{A Very Long Section Title Indeed Here}
\subsection{Only Child}
Our method is widely believed to be useful. It reaches 81.23\% accuracy, e.g, on
ImageNet\citep{he2016,vaswani2017} --- a result --- that --- matters. See \citep{ghost2020}.
Later work \citep{vaswani2017,he2016} agrees and we delve further here to add words.

\subsubsection{Too Deep}
Short one here now.

\section{Supplementary Material}
\begin{table}
\caption{Results.}\label{tab:unused}
\begin{tabular}{l|c}
a & 1.5 \\
\end{tabular}
\end{table}
\begin{figure}
\includegraphics{plot.png}
\caption{A plot.}\label{fig:used}
\end{figure}
Figure~\ref{fig:used} shows it. \todo{fix}
\bibliography{refs}
\end{document}
"""

BAD_BIB = r"""@inproceedings{he2016,
  title={Deep Residual Learning for Image Recognition},
  author={He, Kaiming and Zhang, Xiangyu},
  booktitle={Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition},
  pages={770--778},
  year={2016}
}
@article{vaswani2017,
  title={Attention Is All You Need},
  author={Vaswani, Ashish},
  journal={NeurIPS},
  year=2017
}
@inproceedings{dup,
  title={Deep residual learning for image recognition},
  author={He, Kaiming},
  booktitle={arXiv preprint arXiv:1512.03385},
  year={2015}
}
@misc{noauthor, title = "Something " # "joined", year = {2020}}
"""

CLEAN_TEX = r"""\documentclass{article}
\usepackage{natbib}
\usepackage{caption}
\captionsetup{font=footnotesize}
\begin{document}
\begin{abstract}
We study residual connections and report one finding.
\end{abstract}

\section{Introduction}
""" + " ".join(["Residual networks train well at depth \\citep{he2016}."] * 12) + r"""

\begin{figure}
\includegraphics{plot.pdf}
\caption{Accuracy against depth on two datasets, with three seeds per point.}\label{fig:acc}
\end{figure}

\section{Results}
""" + " ".join(["Figure~\\ref{fig:acc} shows accuracy of 81.2\\% at depth 50--101."] * 10) + r"""
\bibliography{refs}
\end{document}
"""

CLEAN_BIB = r"""@inproceedings{he2016,
  title={Deep Residual Learning for Image Recognition},
  author={He, Kaiming and Zhang, Xiangyu and Ren, Shaoqing and Sun, Jian},
  booktitle={CVPR},
  year={2016}
}
"""


def project(tex: str, bib: str | None, name: str = "main.tex", extra: dict[str, str] | None = None):
    folder = tempfile.TemporaryDirectory()
    root = Path(folder.name)
    (root / name).write_text(tex, encoding="utf-8")
    if bib is not None:
        (root / "refs.bib").write_text(bib, encoding="utf-8")
    for filename, content in (extra or {}).items():
        (root / filename).write_text(content, encoding="utf-8")
    return folder, root


def rules(findings, severity: str | None = None) -> set[str]:
    return {f.rule for f in findings if severity is None or f.severity == severity}


class BadProject(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder, cls.root = project(BAD_TEX, BAD_BIB, name="paper_v2.tex",
                                       extra={"old.tex": "old draft"})
        cls.findings = check_paper.run(cls.root / "paper_v2.tex")
        cls.messages = "\n".join(f"{f.rule} {f.message}" for f in cls.findings)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_expected_rules_fire(self):
        expected = {"P.5", "A.6", "SUB.8", "S.4", "S.11", "A.8", "L.7", "L.5", "L.2", "L.9",
                    "L.10", "T.2", "N.1", "V.8", "V.12", "FM.1", "RF.1", "V.9", "C.6", "C.1",
                    "C.13", "C.11", "C.4", "C.10", "P.6", "S.2"}
        self.assertEqual(expected - rules(self.findings), set())

    def test_specific_messages(self):
        for fragment in ("7 words", "Subsubsection", "exactly one", "doesn't", "novel", "delve",
                         "widely believed", "81.23", "tab:unused", "plot.png", "{l|c}",
                         "ghost2020", "same title", "remove pages", "full name",
                         "typed @inproceedings", "conference paper typed @article",
                         "not in time order", "noauthor: missing author"):
            self.assertIn(fragment, self.messages)

    def test_used_label_not_reported(self):
        self.assertNotIn("fig:used", self.messages)

    def test_missing_key_is_error_with_location(self):
        ghost = [f for f in self.findings if "ghost2020" in f.message]
        self.assertEqual([(f.severity, f.file, f.line) for f in ghost],
                         [("error", "paper_v2.tex", 12)])

    def test_cli_exit_status_and_json(self):
        out = io.StringIO()
        with redirect_stdout(out):
            status = check_paper.main([str(self.root / "paper_v2.tex"), "--json"])
        self.assertEqual(status, 1)
        self.assertIn('"rule": "C.13"', out.getvalue())


class CleanProject(unittest.TestCase):
    def test_no_warnings_or_errors(self):
        folder, root = project(CLEAN_TEX, CLEAN_BIB)
        with folder:
            findings = check_paper.run(root)
        loud = [f for f in findings if f.severity != "info"]
        self.assertEqual(loud, [])
        # A numeric range is not a dash, and 81.2% is the right precision.
        self.assertEqual(rules(findings) & {"L.9", "N.1", "S.2", "V.9"}, set())
        self.assertIn("C.10", rules(findings))  # one reference is fewer than 60


class EdgeCases(unittest.TestCase):
    def test_empty_file_and_missing_bib(self):
        folder, root = project("", None)
        with folder:
            findings = check_paper.run(root / "main.tex")
        self.assertEqual(rules(findings, "error"), set())
        self.assertIn("No .bib file found", "\n".join(f.message for f in findings))

    def test_escaped_percent_is_not_a_comment(self):
        self.assertEqual(check_paper.strip_comment(r"50\% of it % note"), (r"50\% of it ", True))
        self.assertEqual(check_paper.strip_comment(r"line break\\% note"), ("line break\\\\", True))
        self.assertEqual(check_paper.strip_comment(r"100\%"), (r"100\%", False))

    def test_input_files_are_followed_and_cycles_stop(self):
        main = "\\documentclass{article}\\begin{document}\n\\input{intro}\n\\input{gone}\n\\end{document}"
        folder, root = project(main, None, extra={"intro.tex": "We don't stop.\n\\input{intro}\n"})
        with folder:
            findings = check_paper.run(root)
        contraction = [f for f in findings if f.rule == "L.7"]
        self.assertEqual([(f.file, f.line) for f in contraction], [("intro.tex", 1)])
        self.assertIn("P.3", rules(findings))
        self.assertTrue(any("gone" in f.message and f.severity == "error" for f in findings))

    def test_malformed_bib_reports_and_continues(self):
        entries, problems = check_paper.parse_bib(
            "@article{a, title={Unclosed, year={2020}}\n@article{b, title={Fine}, year={2021}}", "x.bib")
        self.assertTrue(problems)
        entries, problems = check_paper.parse_bib(
            "@string{v = {CVPR}}\n@article{b, title={Fine}, year={2021},}", "x.bib")
        self.assertEqual([(e.key, e.year) for e in entries], [("b", 2021)])
        self.assertEqual(problems, [])

    def test_bad_paths_exit_2(self):
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(check_paper.main(["/nonexistent/paper"]), 2)
        with tempfile.TemporaryDirectory() as empty, redirect_stderr(err):
            self.assertEqual(check_paper.main([empty]), 2)
        self.assertIn("does not exist", err.getvalue())


try:
    import matplotlib
    matplotlib.use("Agg")
    import paper_plot
except ImportError:  # matplotlib is optional for the checker
    paper_plot = None


@unittest.skipIf(paper_plot is None, "matplotlib is not installed")
class PlotHelper(unittest.TestCase):
    def setUp(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            self.font = paper_plot.apply_style(font_size=9)

    def test_style_and_figure_shape(self):
        import matplotlib as mpl
        self.assertEqual(mpl.rcParams["pdf.fonttype"], 42)
        self.assertEqual(mpl.rcParams["grid.linestyle"], "--")
        fig, ax = paper_plot.new_figure(width=3.25)
        width, height = fig.get_size_inches()
        self.assertGreater(width, height)
        self.assertEqual(ax.xaxis.label.get_fontsize(), 9)

    def test_round_ticks_on_awkward_data(self):
        fig, ax = paper_plot.new_figure()
        ax.plot([0, 1, 2, 3], [30.3, 50.8, 71.3, 96.9])
        paper_plot.round_ticks(ax, "y")
        fig.canvas.draw()
        ticks = [t for t in ax.get_yticks()]
        self.assertTrue(all(float(t).is_integer() and t % 10 == 0 for t in ticks), ticks)

    def test_save_is_vector_pdf_only(self):
        fig, ax = paper_plot.new_figure()
        ax.bar(["a", "b"], [1, 2])
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                paper_plot.save(fig, Path(folder) / "plot.png")
            out = paper_plot.save(fig, Path(folder) / "nested" / "plot.pdf")
            data = out.read_bytes()
        self.assertTrue(data.startswith(b"%PDF"))
        self.assertNotIn(b"/Subtype /Image", data)

    def test_invalid_arguments(self):
        with self.assertRaises(ValueError):
            paper_plot.apply_style(font_size=0)
        with self.assertRaises(ValueError):
            paper_plot.new_figure(width=-1)
        fig, ax = paper_plot.new_figure()
        with self.assertRaises(ValueError):
            paper_plot.round_ticks(ax, axis="z")
        with self.assertWarns(UserWarning):
            paper_plot.new_figure(aspect=1.2)


if __name__ == "__main__":
    unittest.main()
