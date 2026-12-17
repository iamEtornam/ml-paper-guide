# Writing rules

Restated from Zhuang Liu's writing guide (https://github.com/zlab-princeton-internal/writing-guide). Rule IDs match the source so a finding can be traced back to it. The source reuses two prefixes: G appears in both the focus section and the LLM section, and C appears in both the citations section and the code release section. Here the LLM rules are written LLM.0 to LLM.5 and the code release rules CR.1 to CR.6 to avoid the clash.

The source asks authors to read the whole guide before writing, and warns that bringing a complete draft up to these rules has taken past students at least five days of full-time work.

## Contents

- Focus: readers, core contribution, evidence (G)
- Structure and flow (S)
- Citations and related work (C)
- Language style and tone (L)
- Numbers and precision (N)
- Terminology, abbreviations and consistency (T)
- Project hygiene and tooling (P)
- Appendix (AP)
- LLM use (LLM)
- Conference submission (SUB)
- arXiv submission (A)
- Code release (CR)
- Dissemination (D)
- Useful LaTeX

## Focus: readers, core contribution, evidence

**G.1 Write for the reader.** This is the governing rule. The reader should take in the paper with as little effort as possible. One direct consequence: do not introduce new terminology unless it is unavoidable, because each new term has to be decoded every time it appears. Most good papers introduce one new term.

**G.2 State the most significant contributions explicitly.** They should fit in two or three sentences. Say them plainly and in a structured way in the abstract and the introduction, and restate them elsewhere in the paper. A bulleted contribution list at the end of the introduction is optional.

**G.3 Most experiments should be evidence for the core contribution.** Side analyses and interesting phenomena come second. The evidence has to be strong enough to convince: several datasets or settings, and comparison with every essential baseline.

**G.4 Do not overclaim.** A smaller, accurate contribution is preferred over an exaggerated one. When unsure, choose the more rigorous statement, which often means attaching conditions to a conclusion.

**G.5 Give the core contribution enough length and detail.** Whichever section carries the contribution (method, benchmark construction, empirical analysis) should be long and detailed enough to match its importance. The exception is a paper whose point is simplicity.

## Structure and flow

**S.1 Related work goes before the conclusion by default.** Placing it right after the introduction interrupts the path from motivation to method. Move it forward only when the reader needs that background to follow the method, and first check whether the background fits in the introduction. ConvNeXt (arXiv 2201.03545) is the cited example of related work at the end.

**S.2 Paragraphs are mostly 5 to 8 lines, not counting citations.** Nine lines is near the limit. Each paragraph makes one point that a reader could summarize in one short sentence. If they could not, split it. Merge a paragraph of fewer than 3 lines into a neighbor.

**S.3 Keep the abstract short.** At most 15 to 17 lines in a single-column format. The reference paper (arXiv 2403.08632) uses 10.

**S.4 Section and subsection titles are 1 to 4 words.** No subsubsections. A summarizing sentence belongs at the start of the text, possibly in bold, and not in the title.

**S.5 Do not compress the paper early.** Ignore the page limit until the last 24 hours. Until then the paper should look good, uncrowded and easy to read.

**S.6 No method-level detail in the introduction.** The introduction gives the problem, the motivation and the contributions. Which data version, which tool, which hyperparameters belong in the method section. If a phrase in the introduction needs context the reader does not yet have, move it later.

**S.7 Prefer specific titles over generic labels.** "Analysis", "Applications" and "Interpretability" are forgettable. If a section has a central question or finding, use it: "Where Is the Signal?" in place of "Interpretability", "Grounding Agent Reviews" in place of "Applications". Question titles suit analysis sections. S.4 still applies, so the title stays within 4 words.

**S.8 The conclusion adds something the abstract lacks.** A brief restatement of results is fine, but the section must add implications, interpretation or forward-looking discussion. Titling it "Conclusion and Discussion" helps.

**S.9 No widow line.** Do not let a single line from one section spill onto the next page. Rewrite to pull it back or push more text forward.

**S.10 Show failure cases.** This matters most for VLM, VQA and generation work. Put them in the appendix, or in the main body if there is room. A paper that shows only successes is less credible.

**S.11 No section with exactly one subsection.** Remove the subsection heading or add a second subsection.

## Citations and related work

**C.1 Cite precisely, and use `\citet` and `\citep` correctly.** Each citation should be relevant to the statement and more relevant than the papers left uncited.

- `\citep`: the citation is not part of the sentence. "as shown in prior work `\citep{tong2024}`" renders as "as shown in prior work (Tong et al., 2024)".
- `\citet`: the citation is part of the sentence. "`\citet{tong2024}` show that" renders as "Tong et al. (2024) show that".
- Test: delete the citation. If the sentence is still grammatical, use `\citep`. If it breaks, use `\citet`.
- List multiple citations in time order: (A et al., 2023; B et al., 2025).

**C.2 In related work, use `\paragraph{}` for topic headings**, not subsections.

**C.3 Keep citation density even.** Not too many, not too few, and not concentrated in some places while absent from others.

**C.4 Citation format follows the reference paper (arXiv 2403.08632).**

- For conferences such as CVPR and ICML, give only the short abbreviation, not the full conference name.
- Delete page, volume and similar fields from every entry.
- Use `@inproceedings` for conference papers and `@article` for arXiv papers.
- If a paper has a published version, cite that instead of the arXiv version.
- Take BibTeX from Google Scholar, which is closest to this format, and then edit it to match. Avoid BibTeX from arXiv or Semantic Scholar, whose formats are inconsistent.

**C.5 For any formatting doubt, copy what the reference paper did.** Use a soft color for citation links. No red, pink or light green. The blue of the reference paper works, and its LaTeX source can be downloaded from arXiv.

**C.6 Put a space between text and citation.** These are easy to miss even when looking for them.

**C.7 Related work is short.** Two or three solid paragraphs of 6 to 8 lines, not counting citations. Four is about the maximum.

**C.8 Set paragraph spacing so paragraphs are neither too far apart nor too close.**

**C.9 Keep capitalization consistent in `\textbf{}` paragraph titles.**

**C.10 Have at least 60 references.** Mainstream topics commonly need 90 or more.

**C.11 No duplicate reference entries.** This happens more often than expected.

**C.12 Cite the right paper.** Two different papers can share a method name.

**C.13 Every reference must exist.** Each .bib entry must correspond to a real paper that is published or publicly available, with correct title, authors and year. Do not trust an LLM-generated entry without checking it. A fabricated or wrong entry is a serious error.

## Language style and tone

**L.1 Cut or shorten wherever meaning is preserved.** "X is a method that does Y" becomes "X does Y".

**L.2 Avoid cliched, AI-sounding words** such as "delve". Use plain, specific words.

**L.3 Mix long and short sentences.** Do not overuse "which", "that", "and", or trailing "-ing" clauses (highlighting, demonstrating). Start a new sentence in those cases.

**L.4 Use simple present tense consistently within each section.** Related work may use past tense, though simple present also works there.

**L.5 No praise words for the contribution.** "Novel", "critical" and "great" do not raise the reader's opinion of the work. "New" and "comprehensive" are fine when they apply.

**L.6 Do not bold or capitalize without need.** Many capitals look messy. A capital is usually not required after a hyphen or a colon.

**L.7 No contractions.** Write "is not" and "do not".

**L.8 Run Grammarly on the Overleaf project** and confirm it is checking grammar and spelling.

**L.9 At most a couple of dashes in the paper** (`---`, `--` or `-` used as a dash), unless one is truly needed. Remove any dash an AI tool introduced.

**L.10 No "commonly assumed" or "widely believed" without a citation.** A reviewer can ask who assumes it. Cite a source that establishes the assumption or rephrase. Example: replace "substantially more than commonly assumed" with "a substantial portion of X is recoverable".

## Figures and tables

See `figure-rules.md`.

## Numbers and precision

**N.1 Use the right precision.** In almost all cases 81.2% is enough and 81.23% is not needed.

**N.2 Typeset numbers consistently.** Either in math mode (`$82.8$`) or not (82.8), the same way throughout.

## Terminology, abbreviations and consistency

**T.1 Give the full name at an abbreviation's first appearance.** The exception is a name that comes with a citation to the specific prior work.

**T.2 Use "i.e." and "e.g." correctly.**

**T.3 Be consistent.**

- Italicize "e.g." everywhere or nowhere.
- Do not alternate between short and long dashes.
- Use one spelling for each name. Not "GPT-5-thinking" in one place and "GPT-5 (thinking)" in another.

## Project hygiene and tooling

**P.1 Use the lab's plot template** (a Colab notebook linked from the source guide). Note how it handles ticks, font sizes, grids and legends. Colors may be changed. This skill's `scripts/paper_plot.py` is a separate implementation of the written figure rules and is not a copy of that template.

**P.2 Sync Overleaf with Dropbox**, using the Dropbox desktop app. Figures update without manual upload, and there is a backup if Overleaf is down.

**P.3 Keep the paper in a single .tex file.** Do not split into abstract.tex, intro.tex and so on, so that Overleaf search covers the whole paper. Delete unused .tex files.

**P.4 Define LaTeX commands for the method name and its short form**, because the name may change.

**P.5 One .tex file in the root, named `main.tex`.** No `paper_v2.tex`, `submission_icml.tex` or `old_draft.tex`. If there are venue-specific versions, keep only the active one as `main.tex`, back up the others locally and delete them from Overleaf.

**P.6 Remove outdated files.** Old figures, unused .bib files, earlier submissions and `rebuttal.tex` should be gone from the project before sharing or submitting. Back up locally first.

## Appendix

**AP.1 The appendix follows the same writing and layout standards as the main body.**

**AP.2 An appendix longer than 5 pages starts with a table of contents.** Use `\minitoc` or a manual list of `\hyperref` links.

**AP.3 No page holding one small figure and a lot of whitespace.** Combine it with another figure, add text around it, or resize it.

**AP.4 No excess whitespace around figures.**

**AP.5 Keep paragraph formatting consistent.** For example, either break the line after a bold heading or continue on the same line, and do the same throughout.

**AP.6 Appendix paragraphs should not all be 1 to 3 lines.** They can be shorter than in the main body but should still be real paragraphs.

**AP.7 Consider `\newpage` at section boundaries.** In a figure-heavy appendix, moving one figure can disturb every later page, and a page break at section boundaries contains that. Do not use it where it would leave the previous page more than half empty.

## LLM use

**LLM.0 Do not paste whole LLM-written paragraphs.** Take suggestions only.

**LLM.1 Use judgment about each suggestion.**

**LLM.2 Run a full proofreading pass.** Give the model both the PDF and the .tex file with at least this instruction: find all grammar and punctuation errors, typos and inconsistencies, going through the paper very carefully.

**LLM.3 Use several models for that pass**, and rerun strong models in fresh conversations, since second and third runs find new problems.

**LLM.4 Run a paragraph-by-paragraph pass**, including all captions and the appendix, asking for revision suggestions that are minimal and made only when clearly necessary.

**LLM.5 Run a requirements pass.** Give the model the PDF, the .tex file and the full guide, and ask it to check the paper against the guide item by item.

## Conference submission

**SUB.1 No grammar errors, spelling errors or typos, including in captions.** Captions are edited at the last minute and need rechecking after every edit.

**SUB.2 No paragraph ending in a line of 1 to 3 words.** Shorten the paragraph slightly.

**SUB.3 Place each figure and table where it is easiest to read**, usually right below the text describing the corresponding experimental setting.

**SUB.4 Check the appendix.** No appendix section or subsection may consist of a table or plot with no text.

**SUB.5 Make the main text exactly the page limit**, not a line under and not a line over.

**SUB.6 Make sure the OpenReview abstract is current**, not the version entered at registration.

**SUB.7 Remove LaTeX from the OpenReview abstract**, such as `\citet{}`, `\emph{}` and custom method-name macros.

**SUB.8 Remove all author comments from the PDF.**

**SUB.9 Submit a complete page-limit version 30 minutes before the deadline.**

## arXiv submission

**A.1 Agree on primary and cross-listed categories** (cs.CV, cs.LG, cs.CL and so on) with collaborators and the PI.

**A.2 Keep the arXiv abstract page in sync with the PDF abstract**, and check that math, citations and links display correctly there.

**A.3 If the paper is accepted or published, say so in the arXiv comments field.**

**A.4 Use Overleaf's "Submit to arXiv" feature.** A first-time submitter should get help from a collaborator, or have a collaborator submit.

**A.5 The source guide gives arXiv's daily cutoff as 2 pm ET, with the paper appearing around 9 pm ET.** Confirm the current schedule on arXiv's own help pages before relying on it.

**A.6 The full LaTeX source becomes public on arXiv.** Remove unneeded files and unused figures, and delete all comments from `main.tex`.

**A.7 Code and models are normally released under the lab's GitHub and Hugging Face accounts.** Lab-specific. Others should use their own organization's accounts.

**A.8 Start the appendix with `\section*{\Large Appendix}`.** Do not call it "supplementary materials".

## Code release

**CR.1 Make links in the repository clickable and use proper Markdown in the README.**

**CR.2 Add the conference details after acceptance.**

**CR.3 Include the paper title, institutions, authors, arXiv link, license, acknowledgements and BibTeX citation.**

**CR.4 Put the commands for the most important code in the main README.**

**CR.5 Use a coding agent to improve file organization, file naming and the repository name.**

**CR.6 Use a coding agent to improve the README structure.**

## Dissemination

The source stresses this section: many people learn about a paper from material other than the paper.

**D.1 Release code and models on GitHub.** See code release above.

**D.2 Write a Twitter/X thread.** Draft it, have collaborators and the PI review it before posting, and put a screenshot of the paper (for example the first page) in the first post.

**D.3 Post on LinkedIn.**

**D.4 Make a project website, a blog post, or both.** If only one, the blog post is usually the better choice.

**D.5 Record a short presentation video**, about 5 minutes of narrated slides, and upload it to YouTube. A polished promotional video is optional and suits some projects more than others.

**D.6 Give talks.** Accept invitations and seek out seminars and reading groups.

## Useful LaTeX

Paragraph heading with tighter spacing (the source gives only the opening of this redefinition, so complete it to suit the template):

```latex
\renewcommand{\paragraph}[1]{\vspace{1.25mm}\noindent\textbf{#1}}
```

Link colors:

```latex
\definecolor{citecolor}{HTML}{0071BC} % citation links
\definecolor{linkcolor}{HTML}{ED1C24} % internal links (refs, TOC)
\usepackage[pagebackref=false, breaklinks=true, colorlinks,
            citecolor=citecolor, linkcolor=linkcolor, bookmarks=false]{hyperref}
```

URL line breaks:

```latex
\usepackage{url}
\def\UrlBreaks{\do\/\do-}
```

Author comments (remove before submission, SUB.8):

```latex
\newcommand{\ab}[1]{{\color{orange}[AB: #1]}}
```

Caption size (from the figure guide):

```latex
\captionsetup{font=footnotesize}
```
