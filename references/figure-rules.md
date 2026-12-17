# Figure and table rules

Restated from Zhuang Liu's figure and table guide (https://github.com/zlab-princeton-internal/figure-guide). The source has no rule numbers, so the IDs below (F for font, FM for format, V for visual style, and so on) were assigned here for reference in audits. The source repository holds example images for many of these rules under `examples/`. They are screenshots from published papers and are not bundled with this skill, so open the repository to see them.

## Contents

- General principle (GP)
- Font (F)
- Format and export (FM)
- Visual style (V)
- Diagrams and teasers (DG)
- Content (CT)
- Pseudocode and code (PC)
- Layout (LY)
- Variety and rhythm (VR)
- Plots (PL)
- References (RF)
- Tools and AI use (TL)

## General principle

**GP.1 The key figures and tables carry the paper.** A reader should understand the core claims by scanning them, at most glancing at the captions, without reading the body text. If the most important figure cannot be understood without the text, it is not clear enough.

**GP.2 Important figures and tables get detailed captions.** No one-line caption for a core result.

## Font

The source calls these the most frequently repeated feedback.

**F.1 Use Arial or Helvetica for all text in figures**: diagrams, flowcharts, plots, axis labels. No serif fonts such as Times New Roman, unless a different font is a deliberate and better-looking choice.

**F.2 Figure text is about the caption's size.** Check legends, titles, ticks, axis labels and every other piece of text. Slightly larger than the caption is fine. Much smaller is never acceptable, and it is the most common mistake. Check in the compiled PDF at 100% zoom.

**F.3 Do not bold text in diagrams and flowcharts.** At most bold a few specific words. Never bold a whole category of text.

## Format and export

**FM.1 Export figures as vector PDF.** No PNG or JPG for plots. A vector PDF stays sharp at any zoom and its text is selectable. Photographs and generated image samples are raster by nature and are not what this rule targets.

**FM.2 A PDF made from HTML must be vector.** Rendering HTML to PNG and converting the PNG to PDF gives a blurry raster PDF. Print from headless Chrome and crop:

```bash
chrome --headless --print-to-pdf=out.pdf --no-pdf-header-footer file.html
pdfcrop out.pdf out_cropped.pdf
```

**FM.3 Crop all surrounding whitespace**, and let the figure use the full available width unless space is left on purpose. In matplotlib: `plt.savefig(..., bbox_inches='tight')`. For PDFs from HTML: `pdfcrop`, which ships with TeX Live.

**FM.4 Sync Overleaf with Dropbox** so that locally generated figures appear in the project without manual upload.

## Visual style

**V.1 Boxes and rectangles in diagrams have thin black borders.**

**V.2 Arrows are thin, pure black, sharp and without outlines.** The default thin arrow in PowerPoint or Keynote is the reference.

**V.3 Text and borders are pure black by default.** Gray may mark secondary elements when black is already the primary color. Gray must not be the darkest color in the figure. Gray borders and arrows make a figure look like a webpage.

**V.4 Text fits its box.** No large gap on all four sides. The text should come close to the box edges on at least one axis.

**V.5 Consider boxes with a dark background and white text.** The cited example is the DyT paper (arXiv 2503.10622).

**V.6 Replace unnecessary dividing lines with colored background blocks.**

**V.7 Adjust the spacing between figure and caption and between caption and body text by hand.** It is often too large or too small.

**V.8 Captions go below figures and tables**, unless the venue requires otherwise.

**V.9 Captions are visibly smaller than body text.** Use `\captionsetup{font=footnotesize}`, or at least `font=small`. A reader scanning the page should tell caption from body at once.

**V.10 A figure's interior is neither sparse nor crowded.** Keep arrows short, roughly filling the gap between boxes. Avoid two distant boxes joined by a tiny arrow.

**V.11 Large boxes close on all four sides even when split across pages.** This applies to colored prompt blocks and similar. Each fragment should look complete.

**V.12 No vertical lines in tables.** The source points to "Kaiming's papers" as the model, which presumably means Kaiming He.

## Diagrams and teasers

**DG.1 Express the core idea in one simple figure.** No multi-row, multi-column pipeline with every component annotated and colored. The cited example is Figure 1 of MoCo (arXiv 1911.05722).

**DG.2 Use side-by-side comparison** of the prior method and the new one so the difference is immediate. Cited examples: MoCo's comparison of three mechanisms with consistent structure, and Wanda's left and right comparison with concrete numbers (arXiv 2306.11695).

**DG.3 HTML diagrams must not look like webpages.** No bold text, no ALL-CAPS phrases, no gray dividing lines, no gray text. Black text and normal capitalization.

**DG.4 When designing in HTML, lay out three or four options side by side before committing.** Comparing parallel designs on one page is faster than adjusting one design repeatedly. This applies to layout, color scheme and element positions.

## Content

**CT.1 Vision generation work must show generated samples**, not only tables and plots.

**CT.2 Show concrete examples**: dataset samples, environment screenshots, model outputs. This matters most for data-centric work.

## Pseudocode and code

**PC.1 If the method is simple enough, include pseudocode or real code** such as PyTorch for the core algorithm. The cited example is Wanda's algorithm listing.

**PC.2 Use real code for simple methods and pseudocode for more conceptual descriptions.**

## Layout

**LY.1 Important figures take the full width.** Do not pair a key figure with an unrelated plot to save space. One row conveys one concept. If there is a single important figure, make a related companion for the row.

**LY.2 Less important figures** (ablations, side analyses) can share a row, two per row.

**LY.3 If a figure cannot fill a row, use `wrapfigure`** to set it beside text.

**LY.4 Figures sit within half a page of their first reference.** Figures 1 and 2 may be placed early for framing. From the experiments section on, keep figures near their references.

**LY.5 The gap between side-by-side figures is centered on the page**, or close to it. Do not let y-axis labels and ticks push everything right. Shrink the figures or leave whitespace on the right. A shared caption is also centered.

**LY.6 Side-by-side subfigures are vertically aligned.** Their visual centers, counting titles and labels, should look level. Give them the same structure (both with a title on top, or neither). With separate (a) and (b) captions, the first lines align and the line counts are similar.

**LY.7 No narrow or sparse figure at the top of a page with whitespace on both sides.** Use `wrapfigure`, or place the figure mid-page with text above and below.

**LY.8 Never two consecutive pages without a figure or table.** Even one such page should be rare.

## Variety and rhythm

**VR.1 Use several figure types** (line plots, bar charts, heatmaps, diagrams) and vary table sizes, without forcing variety.

**VR.2 Interleave figures and tables.** Do not put all figures on one page and all tables on another.

**VR.3 Spread kinds of visual content through the paper.** Not one large figure up front followed only by tables and plots. Mix in image-heavy figures, qualitative samples and diagrams. The cited example of good arrangement is Cambrian-1 (arXiv 2406.16860).

## Plots

**PL.1 Use matplotlib by default.**

**PL.2 Line and scatter plots are slightly wider than tall.** No squares, and no portrait orientation.

**PL.3 Consider faint dashed grid lines** behind line plots.

**PL.4 Bars are sharp rectangles.** No rounded corners.

**PL.5 Choose colors with care and iterate.** Recommended starting colors: `#483e8c`, `#1b76d2`, `#dc8969`. The DyT and MoCo papers are also given as color references.

**PL.6 Y-axis ticks are round numbers.** Values such as 30.3, 71.1 and 96.9 look careless. Set ticks to clean values such as 30, 50, 70.

**PL.7 Heatmap colors are hard to get right.** The source's reference example uses a red, yellow, green scheme. Note that red and green are the pair most often confused in color vision deficiency, so if the heatmap must be readable by everyone, print the values in the cells or pick a different scheme and tell the user about the trade-off. This caution is added here and is not in the source.

## References

**RF.1 Every figure and table is referenced at least once in the text.**

## Tools and AI use

**TL.1 Plots: matplotlib.**

**TL.2 Flowcharts and diagrams that can be expressed in code** (pipelines, flowcharts, architecture overviews): prefer HTML and CSS or Python written with a coding agent over PowerPoint or Keynote. Code-based figures are easier to iterate on, share and edit. Store the source file next to the PDF in the repository.

**TL.3 Use PowerPoint or Keynote for diagrams that need heavy manual arrangement.** Do not use Google Slides, whose output quality the source rates as poor.

**TL.4 Do not rely on image-generation models to produce figures.** Coding the diagram and iterating by prompting is fine.
