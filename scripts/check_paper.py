#!/usr/bin/env python3
"""Check a LaTeX paper project against the mechanically checkable rules of the
ML paper guide (see references/writing-rules.md and references/figure-rules.md).

Usage:
    python check_paper.py PATH [--json] [--words-per-line N] [--max-per-rule N]

PATH is a project folder or a .tex file. The script reads .tex source (following
\\input and \\include) and the .bib files it references. It needs only the Python
standard library.

Findings are pattern matches. They are leads to confirm, and some will be false
positives. Rules about the compiled PDF (font sizes inside figures, widow lines,
page count, figure placement) cannot be checked from source and are listed at the
end of the report as reminders.

Exit status: 0 when no error-level finding, 1 when at least one, 2 on bad input.
"""
from __future__ import annotations

import argparse
import bisect
import json
import math
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

SEVERITIES = ("error", "warning", "info")

# Words the guide names (L.5) and a short list in the spirit of L.2. Only "delve"
# is named by the guide for L.2. The rest of that list is this script's addition.
PRAISE_WORDS = ("novel", "critical", "great")
AI_WORDS = ("delve", "delves", "delving", "tapestry", "pivotal", "intricate",
            "underscores", "underscoring", "showcasing", "testament")
CONTRACTION_RE = re.compile(
    r"\b(?:[A-Za-z]+n't|(?:it|that|there|here|what|let|who)'s|"
    r"[A-Za-z]+'(?:re|ve|ll)|(?:I|we|you|they|he|she|it)'d|I'm)\b",
    re.IGNORECASE,
)
UNCITED_CLAIM_RE = re.compile(
    r"\b(?:commonly|widely|generally|often)\s+(?:assumed|believed|accepted|thought|held)\b"
    r"|\bit\s+is\s+well[- ]known\b|\bconventional\s+wisdom\b",
    re.IGNORECASE,
)
CITE_RE = re.compile(r"\\([Cc]ite[A-Za-z]*)\*?\s*((?:\[[^\]]*\]\s*)*)\{([^}]*)\}")
REF_RE = re.compile(
    r"\\(?:[cC]ref|[cC]refrange|ref|autoref|[vV]ref|eqref|[sS]ubref|nameref)\*?\s*\{([^}]*)\}")
FLOAT_RE = re.compile(
    r"\\begin\{(figure|table|wrapfigure|wraptable)(\*?)\}(.*?)\\end\{\1\2\}", re.DOTALL)
SECTION_RE = re.compile(r"\\(section|subsection|subsubsection)\*?\s*(?:\[[^\]]*\])?\s*\{")
NON_PROSE_ENVS = (
    "figure", "table", "wrapfigure", "wraptable", "equation", "align", "gather",
    "multline", "eqnarray", "tabular", "tabularx", "algorithm", "algorithmic",
    "lstlisting", "verbatim", "minted", "itemize", "enumerate", "description",
    "abstract", "thebibliography", "tikzpicture",
)


@dataclass
class Finding:
    severity: str
    rule: str
    file: str
    line: int
    message: str


class Source:
    """Flattened .tex source with comments removed and a position to line map."""

    def __init__(self) -> None:
        self.origin: list[tuple[str, int]] = []  # (file, line number) per flat line
        self.lines: list[str] = []
        self.comment_lines = 0
        self.inputs: list[str] = []
        self.missing_inputs: list[tuple[str, int, str]] = []
        self.text = ""
        self._starts: list[int] = []

    def finish(self) -> None:
        self.text = "\n".join(self.lines)
        pos = 0
        for line in self.lines:
            self._starts.append(pos)
            pos += len(line) + 1

    def where(self, pos: int) -> tuple[str, int]:
        if not self.origin:
            return ("", 0)
        idx = max(0, bisect.bisect_right(self._starts, pos) - 1)
        return self.origin[idx]


def strip_comment(line: str) -> tuple[str, bool]:
    """Remove a LaTeX comment from one line. Returns (text, had_comment)."""
    match = re.search(r"(?<!\\)(?:\\\\)*%", line)
    if not match:
        return line, False
    cut = match.end() - 1
    return line[:cut], True


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def load_tex(main: Path, root: Path) -> Source:
    src = Source()
    seen: set[Path] = set()

    def rel(path: Path) -> str:
        try:
            return str(path.relative_to(root))
        except ValueError:
            return str(path)

    def walk(path: Path) -> None:
        resolved = path.resolve()
        if resolved in seen:  # guards against \input cycles
            return
        seen.add(resolved)
        for number, raw in enumerate(read_text(path).splitlines(), start=1):
            line, had_comment = strip_comment(raw)
            if had_comment:
                src.comment_lines += 1
            pieces = re.split(r"(\\(?:input|include)\s*\{[^}]+\})", line)
            for piece in pieces:
                included = re.fullmatch(r"\\(?:input|include)\s*\{([^}]+)\}", piece)
                if not included:
                    if piece.strip() or len(pieces) == 1:
                        src.origin.append((rel(path), number))
                        src.lines.append(piece)
                    continue
                name = included.group(1).strip()
                target = root / name
                if target.suffix != ".tex":
                    target = target.with_name(target.name + ".tex")
                if target.is_file():
                    src.inputs.append(name)
                    walk(target)
                else:
                    src.missing_inputs.append((rel(path), number, name))

    walk(main)
    src.finish()
    return src


def read_braced(text: str, start: int) -> tuple[str, int] | None:
    """Read a balanced {...} group that opens at text[start]. Returns (content, end)."""
    if start >= len(text) or text[start] != "{":
        return None
    depth = 0
    i = start
    while i < len(text):
        char = text[i]
        if char == "\\":
            i += 2
            continue
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i], i + 1
        i += 1
    return None


def blank(text: str, pattern: re.Pattern[str]) -> str:
    """Replace matches with spaces, keeping newlines so positions stay valid."""
    return pattern.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)


def prose_view(text: str) -> str:
    """Body text with math, citation keys, labels, paths and URLs blanked out."""
    view = text
    for pattern in (
        re.compile(r"\\begin\{(equation|align|gather|multline|eqnarray|verbatim|lstlisting|minted)"
                   r"(\*?)\}.*?\\end\{\1\2\}", re.DOTALL),
        re.compile(r"\$\$.*?\$\$", re.DOTALL),
        re.compile(r"(?<!\\)\$[^$\n]*(?<!\\)\$"),
        re.compile(r"\\\(.*?\\\)", re.DOTALL),
        re.compile(r"\\\[.*?\\\]", re.DOTALL),
        re.compile(r"\\(?:[Cc]ite[A-Za-z]*|[cC]ref|ref|autoref|eqref|label|includegraphics|url|"
                   r"bibliography|bibliographystyle|usepackage|input|include)\*?"
                   r"\s*(?:\[[^\]]*\]\s*)*\{[^}]*\}"),
        re.compile(r"\\href\s*\{[^}]*\}"),
    ):
        view = blank(view, pattern)
    return view


def plain_words(fragment: str) -> list[str]:
    """Words of a LaTeX fragment with commands and braces removed."""
    fragment = re.sub(r"\\[A-Za-z@]+\*?(?:\[[^\]]*\])?", " ", fragment)
    fragment = re.sub(r"[{}~\\]", " ", fragment)
    return [w for w in fragment.split() if re.search(r"[A-Za-z0-9]", w)]


class Checker:
    def __init__(self, src: Source, root: Path, main: Path, words_per_line: int) -> None:
        self.src = src
        self.root = root
        self.main = main
        self.wpl = words_per_line
        self.findings: list[Finding] = []
        text = src.text
        begin = text.find(r"\begin{document}")
        end = text.find(r"\end{document}")
        self.body_start = begin + len(r"\begin{document}") if begin >= 0 else 0
        self.body_end = end if end >= 0 else len(text)
        self.prose = prose_view(text)

    # -- helpers ---------------------------------------------------------
    def add(self, severity: str, rule: str, pos: int | None, message: str,
            file: str | None = None, line: int = 0) -> None:
        if pos is not None:
            file, line = self.src.where(pos)
        self.findings.append(Finding(severity, rule, file or "", line, message))

    def in_body(self, pos: int) -> bool:
        return self.body_start <= pos < self.body_end

    def body_matches(self, pattern: re.Pattern[str], text: str | None = None):
        for match in pattern.finditer(self.src.text if text is None else text):
            if self.in_body(match.start()):
                yield match

    # -- project layout (P.3, P.5, P.6, A.6) -------------------------------
    def check_project(self) -> None:
        root_tex = sorted(p.name for p in self.root.glob("*.tex"))
        if self.main.name != "main.tex":
            self.add("warning", "P.5", None,
                     f"Main file is {self.main.name}. The guide wants it named main.tex.",
                     file=self.main.name)
        if len(root_tex) > 1:
            self.add("warning", "P.5", None,
                     "More than one .tex file in the project root: " + ", ".join(root_tex)
                     + ". Keep only main.tex and remove outdated versions.",
                     file=self.main.name)
        if self.src.inputs:
            self.add("info", "P.3", None,
                     "Paper is split across files with \\input or \\include ("
                     + ", ".join(sorted(set(self.src.inputs))[:6])
                     + "). The guide prefers a single .tex file.", file=self.main.name)
        for file, line, name in self.src.missing_inputs:
            self.add("error", "P.6", None, f"\\input target not found: {name}",
                     file=file, line=line)
        if self.src.comment_lines:
            self.add("info", "A.6", None,
                     f"Source lines containing LaTeX comments: {self.src.comment_lines}. arXiv "
                     "publishes the full source, so delete comments before an arXiv submission.",
                     file=self.main.name)
        for match in self.body_matches(re.compile(r"\\(?:todo|TODO|fixme|FIXME)\b")):
            self.add("warning", "SUB.8", match.start(),
                     "Author comment or to-do macro in the body. Remove before submission.")

    # -- sections (S.4, S.11, A.8) -----------------------------------------
    def check_sections(self) -> None:
        text = self.src.text
        sections: list[tuple[str, str, int]] = []
        for match in self.body_matches(SECTION_RE):
            group = read_braced(text, match.end() - 1)
            if group is None:
                continue
            sections.append((match.group(1), group[0], match.start()))
        for level, title, pos in sections:
            words = plain_words(title)
            shown = " ".join(words)
            if level == "subsubsection":
                self.add("warning", "S.4", pos, f"Subsubsection \"{shown}\". The guide allows none.")
                continue
            if len(words) > 4:
                self.add("warning", "S.4", pos,
                         f"{level.capitalize()} title has {len(words)} words (limit 4): \"{shown}\".")
            if re.search(r"supplementa(?:ry|l)", title, re.IGNORECASE):
                self.add("warning", "A.8", pos,
                         f"Title \"{shown}\" uses \"supplementary\". Call it Appendix.")
        current: tuple[str, int] | None = None
        count = 0
        for level, title, pos in sections + [("section", "", -1)]:
            if level == "section":
                if current is not None and count == 1:
                    self.add("warning", "S.11", current[1],
                             f"Section \"{' '.join(plain_words(current[0]))}\" has exactly one "
                             "subsection. Remove the heading or add another subsection.")
                current, count = (title, pos), 0
            elif level == "subsection":
                count += 1

    # -- language (L.2, L.5, L.7, L.9, L.10, T.2, T.3) ----------------------
    def check_language(self) -> None:
        prose = self.prose
        for match in self.body_matches(CONTRACTION_RE, prose):
            self.add("warning", "L.7", match.start(),
                     f"Contraction \"{match.group(0)}\". Write it out.")
        praise = re.compile(r"\b(" + "|".join(PRAISE_WORDS) + r")\b", re.IGNORECASE)
        for match in self.body_matches(praise, prose):
            self.add("warning", "L.5", match.start(),
                     f"Praise word \"{match.group(0)}\". Check that it does not describe your "
                     "own contribution.")
        ai_words = re.compile(r"\b(" + "|".join(AI_WORDS) + r")\b", re.IGNORECASE)
        for match in self.body_matches(ai_words, prose):
            self.add("warning", "L.2", match.start(),
                     f"AI-sounding word \"{match.group(0)}\". Use a plain, specific word.")

        dash = re.compile(r"---|(?<![-\d])--(?![-\d])|(?<=\d)--(?=[A-Za-z])|(?<=[A-Za-z])--(?=\d)"
                          r"|\u2014|\u2013|(?<=\w) - (?=\w)")
        no_tables = blank(prose, re.compile(
            r"\\begin\{(tabular\*?|tabularx)\}.*?\\end\{\1\}", re.DOTALL))
        dashes = list(self.body_matches(dash, no_tables))
        if len(dashes) > 2:
            where = ", ".join(str(self.src.where(m.start())[1]) for m in dashes[:12])
            self.add("warning", "L.9", dashes[0].start(),
                     f"{len(dashes)} dashes in the text (the guide allows a couple). Lines: {where}"
                     + (" ..." if len(dashes) > 12 else "")
                     + ". Numeric ranges such as 1--5 are not counted.")
        kinds = {("em" if m.group(0) in ("---", "\u2014") else "en") for m in dashes}
        if len(kinds) > 1:
            self.add("info", "T.3", dashes[0].start(),
                     "Both short and long dashes are used. Pick one form.")

        for match in self.body_matches(UNCITED_CLAIM_RE, prose):
            start = max(self.src.text.rfind(". ", 0, match.start()),
                        self.src.text.rfind("\n\n", 0, match.start()), 0)
            stops = [p for p in (self.src.text.find(". ", match.end()),
                                 self.src.text.find("\n\n", match.end())) if p >= 0]
            stop = min(stops) if stops else len(self.src.text)
            if "\\cite" not in self.src.text[start:stop].lower():
                self.add("warning", "L.10", match.start(),
                         f"\"{match.group(0)}\" with no citation in the sentence. Cite a source "
                         "or rephrase.")

        for match in self.body_matches(
                re.compile(r"\b(?:eg|ie)\b\.?(?=[\s,])|\b(?:e\.g|i\.e)\b(?!\.)"), prose):
            self.add("warning", "T.2", match.start(),
                     f"Malformed abbreviation \"{match.group(0)}\". Write e.g. or i.e. with both "
                     "periods.")
        italic = re.compile(r"\\(?:emph|textit)\s*\{\s*(?:e\.g\.|i\.e\.),?\s*\}|\{\\it\s+(?:e\.g\.|i\.e\.)")
        italics = list(self.body_matches(italic))
        total = len(list(self.body_matches(re.compile(r"\b(?:e\.g\.|i\.e\.)"), prose)))
        if italics and total > len(italics):
            self.add("info", "T.3", italics[0].start(),
                     f"\"e.g.\" or \"i.e.\" is italic in {len(italics)} places and upright in "
                     f"{total - len(italics)}. Pick one style.")

    # -- numbers (N.1, N.2) --------------------------------------------------
    def check_numbers(self) -> None:
        for match in self.body_matches(re.compile(r"\b\d+\.\d{2,}\s*\\?%"), self.src.text):
            self.add("info", "N.1", match.start(),
                     f"\"{match.group(0)}\" has two or more decimals. One is usually enough.")
        math_numbers = sum(1 for _ in self.body_matches(re.compile(r"\$\s*\d+\.\d+\s*\\?%?\s*\$")))
        bare_numbers = sum(1 for _ in self.body_matches(re.compile(r"(?<![\w.$])\d+\.\d+(?![\w$])"),
                                                        self.prose))
        if math_numbers and bare_numbers:
            self.add("info", "N.2", None,
                     f"Decimal numbers appear both in math mode ({math_numbers}) and as plain text "
                     f"({bare_numbers}). Choose one. Table cells are included in the plain count.",
                     file=self.main.name)

    # -- figures and tables (FM.1, V.8, V.9, V.12, RF.1) ---------------------
    def check_floats(self) -> None:
        text = self.src.text
        labels: list[tuple[str, int, str]] = []
        float_count = 0
        for match in self.body_matches(FLOAT_RE):
            float_count += 1
            env, inner, base = match.group(1), match.group(3), match.start(3)
            kind = "table" if "table" in env else "figure"
            caption = inner.find("\\caption")
            content = re.search(r"\\includegraphics|\\begin\{(?:tabular|tabularx|tabular\*|tikzpicture)\}",
                                inner)
            if caption >= 0 and content and caption < content.start():
                self.add("warning", "V.8", base + caption,
                         f"Caption is above the {kind} content. The guide puts captions below, "
                         "unless the venue requires otherwise.")
            if caption < 0 and content:
                self.add("warning", "GP.2", match.start(), f"A {kind} has no caption.")
            for label in re.finditer(r"\\label\s*\{([^}]*)\}", inner):
                labels.append((label.group(1).strip(), base + label.start(), kind))
        for match in self.body_matches(
                re.compile(r"\\includegraphics\s*(?:\[[^\]]*\])?\s*\{([^}]+\.(?:png|jpe?g|gif|bmp))\}",
                           re.IGNORECASE)):
            self.add("warning", "FM.1", match.start(),
                     f"Raster image {match.group(1)}. Plots and diagrams must be vector PDF. "
                     "Photos and image samples are fine.")
        for match in self.body_matches(re.compile(r"\\begin\{(tabular\*?|tabularx)\}")):
            pos = match.end()
            optional = re.match(r"\s*\[[^\]]*\]", text[pos:])
            if optional:
                pos += optional.end()
            if match.group(1) != "tabular":
                width = read_braced(text, pos)
                if width is None:
                    continue
                pos = width[1]
            spec = read_braced(text, pos)
            if spec and "|" in spec[0]:
                self.add("warning", "V.12", match.start(),
                         f"Table column spec {{{spec[0]}}} has vertical lines. Remove them.")
        for match in self.body_matches(re.compile(r"\\vline\b")):
            self.add("warning", "V.12", match.start(), "\\vline draws a vertical line in a table.")

        referenced: set[str] = set()
        for match in REF_RE.finditer(text):
            referenced.update(key.strip() for key in match.group(1).split(","))
        for label, pos, kind in labels:
            if label and label not in referenced:
                self.add("warning", "RF.1", pos,
                         f"{kind.capitalize()} label \"{label}\" is never referenced in the text.")
        if float_count and not re.search(
                r"\\captionsetup\s*(?:\[[^\]]*\])?\s*\{[^}]*font\s*=\s*\{?[^}]*"
                r"(?:footnotesize|small|scriptsize)", text):
            self.add("info", "V.9", None,
                     "No \\captionsetup with a smaller caption font found. The guide suggests "
                     "\\captionsetup{font=footnotesize}. Some venue styles already set this.",
                     file=self.main.name)

    # -- length estimates (S.2, S.3) ---------------------------------------
    def check_lengths(self) -> None:
        text = self.src.text
        abstract = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.DOTALL)
        if abstract:
            words = len(plain_words(CITE_RE.sub(" ", abstract.group(1))))
            lines = math.ceil(words / self.wpl)
            if lines > 17:
                self.add("info", "S.3", abstract.start(),
                         f"Abstract is {words} words, about {lines} lines at {self.wpl} words per "
                         "line. The guide's limit is 15 to 17 lines. This is an estimate.")
        view = text
        for env in NON_PROSE_ENVS:
            view = blank(view, re.compile(
                r"\\begin\{" + env + r"(\*?)\}.*?\\end\{" + env + r"\1\}", re.DOTALL))
        view = blank(view, CITE_RE)
        view = blank(view, re.compile(
            r"^\s*\\(?:section|subsection|subsubsection|maketitle|title|author|date|appendix|"
            r"bibliography|bibliographystyle|newpage|clearpage|label|vspace|input)\b.*$",
            re.MULTILINE))
        long_ones: list[tuple[int, int]] = []
        short_ones: list[tuple[int, int]] = []
        pos = self.body_start
        for block in re.split(r"(\n[ \t]*\n)", view[self.body_start:self.body_end]):
            if block.strip():
                words = len(plain_words(block))
                lines = math.ceil(words / self.wpl)
                start = pos + (len(block) - len(block.lstrip()))
                if lines > 9:
                    long_ones.append((start, lines))
                elif words >= 5 and lines < 3:
                    short_ones.append((start, lines))
            pos += len(block)
        for group, label, advice in (
                (long_ones, "longer than 9", "Split them so each makes one point."),
                (short_ones, "shorter than 3", "Merge them into neighbors.")):
            if group:
                where = ", ".join(f"{self.src.where(p)[1]} (~{n})" for p, n in group[:10])
                self.add("info", "S.2", group[0][0],
                         f"Paragraphs that look {label} lines at {self.wpl} words per line: "
                         f"{len(group)}. Starting lines (estimated length): {where}"
                         + (" ..." if len(group) > 10 else "") + f". {advice} Estimates only.")

    # -- citations in the text (C.1, C.6) ------------------------------------
    def check_citations(self, bib: dict[str, "BibEntry"], bib_found: bool) -> set[str]:
        text = self.src.text
        cited: set[str] = set()
        for match in self.body_matches(re.compile(r"(?<=[A-Za-z0-9.,;:)\]}])\\[Cc]ite[A-Za-z]*\*?[\[{]")):
            self.add("warning", "C.6", match.start(), "No space before the citation.")
        for match in self.body_matches(re.compile(r"(?:\A|[.!?]\s+|\n\s*\n\s*)(\\citep)\b")):
            self.add("info", "C.1", match.start(1),
                     "\\citep at the start of a sentence. If the citation is the subject, "
                     "use \\citet.")
        for match in self.body_matches(re.compile(r"\b(?:by|from|following)[~\s]+(\\citep)\b")):
            self.add("info", "C.1", match.start(1),
                     "\\citep after a preposition. If the citation is part of the sentence, "
                     "use \\citet.")
        for match in CITE_RE.finditer(text):
            if match.group(1).lower() == "citestyle":
                continue
            keys = [k.strip() for k in match.group(3).split(",") if k.strip()]
            cited.update(keys)
            if not self.in_body(match.start()):
                continue
            if bib_found:
                for key in keys:
                    if key not in bib:
                        self.add("error", "C.13", match.start(),
                                 f"Citation key \"{key}\" is not in any .bib file.")
            years = [bib[k].year for k in keys if k in bib and bib[k].year]
            if len(years) == len(keys) and len(keys) > 1 and years != sorted(years):
                self.add("info", "C.1", match.start(),
                         "Citations not in time order: "
                         + ", ".join(f"{k} ({bib[k].year})" for k in keys) + ".")
        return cited

    def run_tex_checks(self) -> None:
        self.check_project()
        self.check_sections()
        self.check_language()
        self.check_numbers()
        self.check_floats()
        self.check_lengths()


# -- BibTeX -------------------------------------------------------------------
@dataclass
class BibEntry:
    kind: str
    key: str
    fields: dict[str, str]
    file: str
    line: int

    @property
    def year(self) -> int | None:
        match = re.search(r"\d{4}", self.fields.get("year", "") or self.fields.get("date", ""))
        return int(match.group(0)) if match else None


def parse_bib(text: str, file: str) -> tuple[list[BibEntry], list[tuple[int, str]]]:
    """Tolerant BibTeX parser. Returns (entries, problems as (line, message))."""
    entries: list[BibEntry] = []
    problems: list[tuple[int, str]] = []
    i, n = 0, len(text)

    def line_of(pos: int) -> int:
        return text.count("\n", 0, pos) + 1

    while True:
        at = text.find("@", i)
        if at < 0:
            break
        head = re.match(r"@\s*([A-Za-z]+)\s*([{(])", text[at:])
        if not head:
            i = at + 1
            continue
        kind = head.group(1).lower()
        i = at + head.end()
        if kind in ("comment", "string", "preamble"):
            group = read_braced(text, i - 1) if head.group(2) == "{" else None
            i = group[1] if group else i
            continue
        key_match = re.match(r"\s*([^,\s{}]*)\s*,", text[i:])
        if not key_match:
            problems.append((line_of(at), f"Could not read the key of an @{kind} entry."))
            continue
        key = key_match.group(1)
        i += key_match.end()
        fields: dict[str, str] = {}
        while i < n:
            skip = re.match(r"[\s,]*", text[i:])
            i += skip.end() if skip else 0
            if i >= n:
                problems.append((line_of(at), f"Entry \"{key}\" is not closed."))
                break
            if text[i] in "})":
                i += 1
                break
            name = re.match(r"([A-Za-z][\w-]*)\s*=\s*", text[i:])
            if not name:
                problems.append((line_of(i), f"Entry \"{key}\": could not parse near "
                                             f"\"{text[i:i + 25].strip()}\"."))
                nxt = text.find("\n@", i)
                i = n if nxt < 0 else nxt
                break
            i += name.end()
            parts: list[str] = []
            while i < n:
                if text[i] == "{":
                    group = read_braced(text, i)
                    if group is None:
                        problems.append((line_of(i), f"Entry \"{key}\": unbalanced braces."))
                        i = n
                        break
                    parts.append(group[0])
                    i = group[1]
                elif text[i] == '"':
                    close = i + 1
                    depth = 0
                    while close < n and (text[close] != '"' or depth > 0):
                        depth += {"{": 1, "}": -1}.get(text[close], 0)
                        close += 1
                    parts.append(text[i + 1:close])
                    i = min(close + 1, n)
                else:
                    bare = re.match(r"[^\s,})#]+", text[i:])
                    if not bare:
                        break
                    parts.append(bare.group(0))
                    i += bare.end()
                joiner = re.match(r"\s*#\s*", text[i:])
                if not joiner:
                    break
                i += joiner.end()
            fields[name.group(1).lower()] = " ".join("".join(parts).split())
        entries.append(BibEntry(kind, key, fields, file, line_of(at)))
    return entries, problems


def find_bib_files(src: Source, root: Path) -> tuple[list[Path], list[str]]:
    names: list[str] = []
    for match in re.finditer(r"\\(?:bibliography|addbibresource)\s*(?:\[[^\]]*\])?\s*\{([^}]*)\}",
                             src.text):
        names.extend(part.strip() for part in match.group(1).split(",") if part.strip())
    found: list[Path] = []
    missing: list[str] = []
    for name in names:
        path = root / (name if name.endswith(".bib") else name + ".bib")
        if path.is_file():
            found.append(path)
        else:
            missing.append(name)
    if not names:
        found = sorted(root.glob("*.bib"))
    return found, missing


def check_bib(checker: Checker) -> tuple[dict[str, BibEntry], bool]:
    root = checker.root
    files, missing = find_bib_files(checker.src, root)
    add = checker.add
    for name in missing:
        add("error", "P.6", None, f"Bibliography file not found: {name}", file=checker.main.name)
    extra = sorted(p.name for p in root.glob("*.bib") if p not in files)
    if extra and files:
        add("info", "P.6", None, "Unused .bib files in the project root: " + ", ".join(extra),
            file=checker.main.name)
    by_key: dict[str, BibEntry] = {}
    by_title: dict[str, BibEntry] = {}
    arxiv_only: list[str] = []
    for path in files:
        name = str(path.relative_to(root))
        entries, problems = parse_bib(read_text(path), name)
        for line, message in problems:
            add("error", "C.13", None, message, file=name, line=line)
        for entry in entries:
            def note(severity: str, rule: str, message: str, entry: BibEntry = entry) -> None:
                add(severity, rule, None, f"{entry.key}: {message}", file=entry.file, line=entry.line)

            if entry.key in by_key:
                note("error", "C.11", f"duplicate key (first at line {by_key[entry.key].line}).")
            else:
                by_key[entry.key] = entry
            title = re.sub(r"[^a-z0-9]", "", entry.fields.get("title", "").lower())
            if title:
                if title in by_title and by_title[title].key != entry.key:
                    note("error", "C.11", f"same title as entry \"{by_title[title].key}\".")
                else:
                    by_title.setdefault(title, entry)
            absent = [f for f in ("title", "author", "year") if not entry.fields.get(f)]
            if absent and not (absent == ["year"] and entry.fields.get("date")):
                note("warning", "C.13", "missing " + ", ".join(absent) + ".")
            extra_fields = [f for f in ("pages", "volume", "number") if entry.fields.get(f)]
            if extra_fields:
                note("warning", "C.4", "remove " + ", ".join(extra_fields) + ".")
            venue = entry.fields.get("booktitle", "")
            fields = entry.fields
            where = " ".join(fields.get(f, "") for f in ("journal", "booktitle", "howpublished"))
            preprint_only = not fields.get("journal") and not fields.get("booktitle") and (
                "arxiv" in (fields.get("archiveprefix", "") + fields.get("eprinttype", "")).lower())
            is_arxiv = "arxiv" in where.lower() or preprint_only
            if is_arxiv:
                arxiv_only.append(entry.key)
                if entry.kind != "article":
                    note("warning", "C.4", f"arXiv paper typed @{entry.kind}. Use @article.")
            elif entry.kind == "inproceedings" and venue and (
                    len(venue.split()) > 2 or re.search(r"proceedings|conference|symposium|workshop on",
                                                        venue, re.IGNORECASE)):
                note("warning", "C.4", f"booktitle \"{venue}\" is a full name. Use the short "
                                       "venue abbreviation.")
            elif entry.kind == "article" and re.search(
                    r"\b(?:CVPR|ICCV|ECCV|ICML|ICLR|NeurIPS|NIPS|ACL|EMNLP|NAACL|AAAI|IJCAI|KDD)\b",
                    entry.fields.get("journal", "")):
                note("warning", "C.4", "conference paper typed @article. Use @inproceedings.")
    if arxiv_only:
        add("info", "C.4", None,
            f"arXiv entries: {len(arxiv_only)}. Check each for a published version: "
            + ", ".join(arxiv_only[:15]) + (" ..." if len(arxiv_only) > 15 else ""),
            file=str(files[0].relative_to(root)) if files else checker.main.name)
    return by_key, bool(files)


def check_bib_usage(checker: Checker, bib: dict[str, BibEntry], cited: set[str],
                    bib_found: bool) -> None:
    if not bib_found:
        checker.add("info", "C.13", None, "No .bib file found, so references were not checked.",
                    file=checker.main.name)
        return
    used = {k for k in cited if k in bib}
    nocite_all = re.search(r"\\nocite\s*\{\s*\*\s*\}", checker.src.text) is not None
    count = len(bib) if nocite_all else len(used)
    if count < 60:
        checker.add("info", "C.10", None,
                    f"References cited: {count}. The guide expects 60 or more.",
                    file=checker.main.name)
    unused = sorted(set(bib) - cited)
    if unused and not nocite_all:
        checker.add("info", "P.6", None,
                    f".bib entries never cited ({len(unused)}): " + ", ".join(unused[:15])
                    + (" ..." if len(unused) > 15 else ""), file=checker.main.name)


# -- entry point --------------------------------------------------------------
REMINDERS = (
    "F.1, F.2: figure fonts are Arial or Helvetica and about caption size at 100% zoom.",
    "S.9, SUB.2: no widow lines and no paragraph ending in a line of 1 to 3 words.",
    "SUB.5: main text is exactly the page limit.",
    "LY.4, LY.8, SUB.3: figures sit near their references, and no two pages lack a figure or table.",
    "C.13, C.12: every reference exists and is the intended paper. Verify against the publisher "
    "or Google Scholar.",
    "G.2 to G.4: the contribution is stated clearly, supported by the experiments, and not overclaimed.",
)


def resolve_main(path: Path) -> Path:
    if path.is_file():
        if path.suffix != ".tex":
            raise ValueError(f"{path} is not a .tex file.")
        return path
    if not path.is_dir():
        raise ValueError(f"{path} does not exist.")
    candidate = path / "main.tex"
    if candidate.is_file():
        return candidate
    with_class = [p for p in sorted(path.glob("*.tex"))
                  if re.search(r"^[^%\n]*\\documentclass", read_text(p), re.MULTILINE)]
    if len(with_class) == 1:
        return with_class[0]
    if not with_class:
        raise ValueError(f"No .tex file with \\documentclass found in {path}.")
    raise ValueError("Several candidate main files: " + ", ".join(p.name for p in with_class)
                     + ". Pass one explicitly.")


def run(path: Path, words_per_line: int = 14) -> list[Finding]:
    main = resolve_main(path)
    root = main.parent
    src = load_tex(main, root)
    checker = Checker(src, root, main, words_per_line)
    checker.run_tex_checks()
    bib, bib_found = check_bib(checker)
    cited = checker.check_citations(bib, bib_found)
    check_bib_usage(checker, bib, cited, bib_found)
    order = {name: rank for rank, name in enumerate(SEVERITIES)}
    return sorted(checker.findings, key=lambda f: (order[f.severity], f.file, f.line, f.rule))


def render(findings: list[Finding], max_per_rule: int) -> str:
    out: list[str] = []
    for severity in SEVERITIES:
        group = [f for f in findings if f.severity == severity]
        if not group:
            continue
        out.append(f"{severity.upper()} ({len(group)})")
        shown: dict[str, int] = {}
        hidden: dict[str, int] = {}
        for finding in group:
            shown[finding.rule] = shown.get(finding.rule, 0) + 1
            if shown[finding.rule] > max_per_rule:
                hidden[finding.rule] = hidden.get(finding.rule, 0) + 1
                continue
            place = finding.file + (f":{finding.line}" if finding.line else "")
            out.append(f"  [{finding.rule}] {place}  {finding.message}")
        for rule, count in hidden.items():
            out.append(f"  [{rule}] ... and {count} more (raise --max-per-rule to see them)")
        out.append("")
    if not findings:
        out.append("No findings from the source checks.\n")
    out.append("NOT CHECKED BY THIS SCRIPT (needs the compiled PDF or human judgment)")
    out.extend(f"  {item}" for item in REMINDERS)
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check a LaTeX paper against the ML paper guide.")
    parser.add_argument("path", type=Path, help="project folder or main .tex file")
    parser.add_argument("--json", action="store_true", help="print findings as JSON")
    parser.add_argument("--words-per-line", type=int, default=14,
                        help="words per typeset line for length estimates (default 14, "
                             "about 9 for two-column templates)")
    parser.add_argument("--max-per-rule", type=int, default=10,
                        help="findings shown per rule and severity in text output (default 10)")
    args = parser.parse_args(argv)
    if args.words_per_line < 1 or args.max_per_rule < 1:
        parser.error("--words-per-line and --max-per-rule must be at least 1")
    try:
        findings = run(args.path, args.words_per_line)
    except (ValueError, OSError) as error:
        print(f"check_paper: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=2))
    else:
        print(render(findings, args.max_per_rule))
    return 1 if any(f.severity == "error" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
