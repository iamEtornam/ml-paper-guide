---
name: ml-paper-guide
description: Write, revise, audit and prepare machine learning research papers in LaTeX, and make their figures and tables, to the standards of Zhuang Liu's lab guides (Princeton) for writing and for figures. Covers paper structure, paragraph and abstract length, section titles, citations and .bib hygiene, language and tone, number precision, terminology consistency, appendix layout, matplotlib plots, diagrams, captions, figure placement, and the submission, arXiv, code release and dissemination checklists. Bundles a LaTeX and BibTeX checker and a matplotlib style helper. Use this whenever the user drafts, edits or reviews a conference or arXiv paper (NeurIPS, ICML, ICLR, CVPR, ACL and similar), asks whether a paper is ready to submit, asks for a figure, plot, diagram, teaser or table for a paper, shares a .tex or .bib file or an Overleaf project, or asks to fix citations or captions, even if they never name the guide. Not for course reports in APA style, blog posts, bios, slides or product dashboards.
license: MIT
---

# ML paper guide

This skill applies two guides written by Zhuang Liu for his research group at Princeton: the writing guide and the figure and table guide. The rules are restated in `references/`. The original text and its example images live in the source repositories listed at the end.

The guides rest on one idea: the paper is written for the reader. A reader should grasp the core contribution in two or three sentences from the abstract and introduction, and should be able to follow the main claims by scanning the key figures and tables with their captions. Most rules below are consequences of that idea, so when a case is not covered, choose whatever costs the reader less effort.

## Pick the mode

Work out which of these the user wants, then read only the reference file that mode needs.

| The user wants | Read | Run |
|---|---|---|
| Draft or revise text (abstract, intro, method, related work, conclusion, appendix) | `references/writing-rules.md` | nothing required |
| Audit a draft or answer "is this ready?" | both reference files | `scripts/check_paper.py` |
| Make or fix a plot | `references/figure-rules.md` | `scripts/paper_plot.py` |
| Make or fix a diagram, teaser or table | `references/figure-rules.md` | nothing required |
| Clean a .bib file or fix citations | `references/writing-rules.md`, citations section | `scripts/check_paper.py` |
| Submit to a venue or to arXiv, release code, announce the paper | `references/writing-rules.md`, last four sections | `scripts/check_paper.py` |

## Rules that apply in every mode

These are the ones authors break most often. They are short enough to hold in mind while working.

Text:

1. State the core contribution explicitly in two or three sentences, in the abstract and again in the introduction. Do not make the reader infer it.
2. Do not overclaim. Add the conditions a conclusion depends on. Avoid praise words for the work itself (novel, critical, great). "New" and "comprehensive" are acceptable when true.
3. One point per paragraph, 5 to 8 typeset lines, 9 at most. Merge paragraphs under 3 lines.
4. Section and subsection titles are 1 to 4 words, specific to the finding where possible. No subsubsections. No section with a single subsection.
5. Related work goes before the conclusion unless the reader cannot follow the method without it.
6. Introduce at most one new term. Spell out every abbreviation at first use.
7. No contractions. At most a couple of dashes in the whole paper. Simple present tense. Cut every word that carries no meaning.
8. Use `\citet` when the citation is part of the sentence and `\citep` when the sentence is complete without it. Put a space before every citation.
9. Every .bib entry must be a real paper with correct title, authors and year. Never write a .bib entry from memory. Look the paper up, prefer the published version over arXiv, and say so plainly when an entry could not be verified.
10. Report results to one decimal place unless more is needed (81.2%, not 81.23%).

Figures and tables:

1. All figure text in Arial or Helvetica, never a serif font.
2. Figure text is about the size of the caption text in the compiled PDF at 100% zoom. Slightly larger is fine. Much smaller is the most common defect.
3. Export plots and diagrams as vector PDF, cropped tight. No PNG or JPG for plots.
4. Text, borders and arrows are pure black by default. Gray is only for secondary elements.
5. Tables have no vertical lines. Captions go below, in a smaller font than body text.
6. Y-axis ticks are round numbers. Line and scatter plots are wider than tall.
7. A key figure takes the full width and expresses one idea. Important figures get detailed captions.
8. Every figure and table is referenced in the text and sits within about half a page of its first reference.

## Drafting and revising text

Read `references/writing-rules.md` before writing.

The guide tells authors not to paste whole LLM-written paragraphs into a paper and to take suggestions only. Follow that in how you help:

- When the user gives existing text, propose the smallest edits that fix real problems. Show each change as before and after with the rule it serves. Do not rewrite a paragraph that only needs two words changed.
- When the user asks for new text, write it, and say that it is a draft for them to rework in their own voice.
- Do not invent results, numbers, baselines or citations to make a paragraph read better. Leave a visible placeholder such as `[RESULT]` or `[CITE: paper on X]` and list the placeholders at the end.

Lengths in the rules are typeset lines, which you cannot see from source. In a single-column template a line holds about 13 to 15 words, and in a two-column template about 8 to 10. Use these as estimates and tell the user they are estimates.

## Auditing a draft

1. Run the checker on the project folder or the main .tex file:

   ```bash
   python scripts/check_paper.py path/to/project
   python scripts/check_paper.py path/to/main.tex --json
   ```

   It needs Python 3.9 or later and no packages. It reads the .tex source (following `\input` and `\include`) and the .bib files. It reports findings with a severity, a rule ID, and a file and line. Use `--words-per-line 9` for a two-column template.

2. Treat the output as leads. The checker matches patterns, so confirm each finding against the source before you report it, and drop false positives.

3. Then read the paper against both reference files for what a pattern match cannot judge: whether the contribution is stated clearly, whether experiments support the core claim, overclaiming, paragraph focus, citation relevance, figure clarity, and caption quality.

4. If a compiled PDF is available, look at the pages. Font size inside figures, widow lines, whitespace around figures, figure placement, page count, and pages with no figure or table can only be judged from the PDF. If there is no PDF, say that these were not checked.

5. Report in this shape:

   ```
   Verdict: one or two sentences on readiness.

   Must fix
   - [Rule ID] location: problem. Suggested fix.

   Should fix
   - [Rule ID] location: problem. Suggested fix.

   Not checked
   - What could not be verified and why.
   ```

   Order items by how much they affect the reader, with the core-contribution and evidence rules first and formatting last. Quote the rule ID from the reference files so the user can look it up.

## Making plots

Read the plots section of `references/figure-rules.md`, then use the helper so the defaults are right from the start:

```python
import sys
sys.path.insert(0, "path/to/skill/scripts")
import paper_plot as pp

pp.apply_style(font_size=9)           # Arial or Helvetica, black text, faint dashed grid
fig, ax = pp.new_figure(width=3.25)   # inches, landscape by default
ax.plot(x, y, label="Ours")
pp.round_ticks(ax, axis="y")          # clean tick values
pp.save(fig, "figures/accuracy.pdf")  # vector PDF, cropped tight
```

Set `width` to the width the figure will have in the paper, so that `font_size` is the size the reader sees. If the figure is scaled in LaTeX, the text scales with it and the size check no longer holds.

`apply_style` warns when neither Arial nor Helvetica is installed. Do not ignore the warning. Tell the user which font was used instead. On Linux, Liberation Sans and Arimo have the same metrics as Arial but are different fonts.

The writing guide points to a lab plot template on Google Colab (rule P.1). This helper is an independent implementation of the written rules. It was not derived from that template, so if the user has the template, prefer it.

## Making diagrams, teasers and tables

Read `references/figure-rules.md`. Key habits:

- Start from the one idea the figure must convey. A side-by-side comparison of the old approach and the new one is often the clearest form.
- For HTML diagrams, show three or four layout options on one page before refining one. Keep the academic look: black text, normal capitalization, no bold, thin black box borders, thin black arrows, no gray dividers.
- Produce a vector PDF from HTML with headless Chrome, then crop:

  ```bash
  chrome --headless --print-to-pdf=out.pdf --no-pdf-header-footer file.html
  pdfcrop out.pdf out_cropped.pdf
  ```

  Rendering HTML to PNG and converting that to PDF gives a raster PDF, which is wrong.
- Keep the source file (HTML or Python) next to the exported PDF.
- Do not generate the figure with an image model.
- After exporting, check the PDF: confirm fonts with `pdffonts file.pdf` when it is installed, and look at the rendered figure.

## When rules conflict

- The venue's template and instructions win over this guide (caption position, page limits, citation style).
- The user's explicit instruction wins over this guide. Say which rule the instruction departs from, once, and then follow the instruction.
- Some rules are specific to the original lab: releasing under the lab's GitHub and Hugging Face accounts, asking the PI, the Dropbox sync, the lab's Colab plot template. For other users, read "PI" as the advisor or senior author and treat the tooling rules as suggestions.
- A few rules are taste, stated as rules (recommended colors, dark boxes with white text, 60 or more references). Apply them as defaults and do not present them as universal standards.

## Sources

- Writing guide: https://github.com/zlab-princeton-internal/writing-guide
- Figure and table guide: https://github.com/zlab-princeton-internal/figure-guide (includes the example images the rules refer to)

Both are by Zhuang Liu. Each states that it is intended for his group members and that others are welcome to adopt or adapt it. Neither repository has a license file. The reference files here restate the rules as of the commits dated 16 December 2026. Check the repositories for later changes.
