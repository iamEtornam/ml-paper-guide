# ml-paper-guide

An agent skill for writing, auditing and illustrating machine learning papers in LaTeX. It uses the open `SKILL.md` format, so it works in Claude Code, the Claude apps, Codex, OpenCode, Antigravity and other agents that read that format. It applies two guides written by [Zhuang Liu](https://liuzhuang13.github.io/) for his research group at Princeton:

- [Writing Guide](https://github.com/zlab-princeton-internal/writing-guide)
- [Figure & Table Guide](https://github.com/zlab-princeton-internal/figure-guide)

The skill restates every rule from both guides with a rule ID, tells the agent how to apply them when drafting or reviewing, and ships two scripts that also work without any agent: a checker for `.tex` and `.bib` files and a matplotlib style helper.

This is an unofficial adaptation. It is not written or endorsed by Zhuang Liu or his lab.

## What it does

| You ask the agent to | The skill makes it |
|---|---|
| Draft or revise a section | Follow the structure, length, tone and citation rules, and propose minimal edits to existing text |
| Audit a draft or judge readiness | Run the checker, confirm each finding, read the paper against both rule sets, and report must-fix and should-fix items with rule IDs |
| Make a plot | Use Arial or Helvetica, caption-sized text, round ticks, a landscape shape, and vector PDF output |
| Make a diagram or table | Keep one idea per figure, black text and borders, no vertical table lines, captions below |
| Clean a bibliography | Remove duplicates and page or volume fields, fix entry types and venue names, and refuse to invent entries |
| Prepare a submission | Walk the conference, arXiv, code release and dissemination checklists |

## Install

The repository root is the skill folder. Install it by putting a copy named `ml-paper-guide` where your agent looks for skills. The folder name must stay `ml-paper-guide`, because some agents require it to match the `name` in `SKILL.md`.

### One clone for several agents

Codex, OpenCode and Antigravity all read user-level skills from `~/.agents/skills`:

```bash
git clone https://github.com/iamEtornam/ml-paper-guide ~/.agents/skills/ml-paper-guide
```

Claude Code reads `~/.claude/skills`. Link the same clone there so there is one copy to update:

```bash
mkdir -p ~/.claude/skills
ln -s ~/.agents/skills/ml-paper-guide ~/.claude/skills/ml-paper-guide
```

Update later with `git -C ~/.agents/skills/ml-paper-guide pull`. Restart the agent if the skill does not appear.

### Where each agent looks

| Agent | For all your projects | For one project |
|---|---|---|
| Claude Code | `~/.claude/skills/ml-paper-guide` | `.claude/skills/ml-paper-guide` |
| Codex | `~/.agents/skills/ml-paper-guide` | `.agents/skills/ml-paper-guide` |
| OpenCode | `~/.config/opencode/skills/ml-paper-guide`, `~/.agents/skills/ml-paper-guide` or `~/.claude/skills/ml-paper-guide` | `.opencode/skills/ml-paper-guide`, `.agents/skills/ml-paper-guide` or `.claude/skills/ml-paper-guide` |
| Antigravity | `~/.gemini/config/skills/ml-paper-guide` or `~/.agents/skills/ml-paper-guide` | `.agents/skills/ml-paper-guide` |

These paths come from each tool's documentation as read on 17 December 2026: [Claude Code](https://code.claude.com/docs/en/skills), [Codex](https://learn.chatgpt.com/docs/build-skills), [OpenCode](https://opencode.ai/docs/skills) and [Antigravity](https://antigravity.google/docs/skills). They change between releases, so check the linked page if a path does not work. For an agent not listed here, look up its skills folder and clone into it.

### With the skills CLI

The [`skills`](https://github.com/vercel-labs/skills) CLI from Vercel Labs installs a skill from a GitHub repository into the agents it finds on your machine:

```bash
npx skills add iamEtornam/ml-paper-guide       # into the current project
npx skills add iamEtornam/ml-paper-guide -g    # for all your projects
```

Add `-a <agent-id>` to target one agent, for example `-a claude-code`. The CLI collects anonymous usage data unless you set `DISABLE_TELEMETRY=1` or `DO_NOT_TRACK=1`. This route has not been tested with this repository.

### Claude apps

Zip the folder so that `ml-paper-guide/SKILL.md` sits inside the archive, then upload it where you manage your skills. Whether uploads are allowed depends on your plan and organization settings.

```bash
cd .. && zip -r ml-paper-guide.skill ml-paper-guide -x "*/.git/*" "*/__pycache__/*"
```

## Use the scripts directly

### Paper checker

Needs Python 3.9 or later and no packages.

```bash
python scripts/check_paper.py path/to/project           # folder with main.tex
python scripts/check_paper.py path/to/main.tex --json   # machine-readable
python scripts/check_paper.py paper/ --words-per-line 9 # two-column template
```

Sample output:

```
ERROR (2)
  [C.13] main.tex:12  Citation key "ghost2020" is not in any .bib file.
  [C.11] refs.bib:14  dup: same title as entry "he2016".

WARNING (5)
  [L.7] main.tex:6  Contraction "doesn't". Write it out.
  [S.4] main.tex:9  Section title has 7 words (limit 4): "A Very Long Section Title Indeed Here".
  [C.6] main.tex:12  No space before the citation.
  [V.12] main.tex:21  Table column spec {l|c} has vertical lines. Remove them.
  [C.4] refs.bib:1  he2016: remove pages.

INFO (1)
  [C.10] main.tex  References cited: 2. The guide expects 60 or more.
```

It exits with status 1 when there is an error-level finding, 0 otherwise, and 2 on bad input, so it can run in CI.

What it checks:

| Area | Rules |
|---|---|
| Project layout | single `main.tex`, stray `.tex` and `.bib` files, leftover comments and to-do macros |
| Structure | title length, subsubsections, sections with one subsection, estimated paragraph and abstract length |
| Language | contractions, dashes, praise words, AI-sounding words, uncited "widely believed" claims, malformed "e.g." |
| Numbers | excess decimal places, mixed math and plain-text numbers |
| Figures and tables | raster images, captions above content, vertical table lines, unreferenced labels, caption font |
| Citations | missing space before a citation, `\citep` used as a sentence part, citations out of time order, undefined keys |
| Bibliography | duplicate keys and titles, page and volume fields, full conference names, wrong entry types, arXiv entries to recheck, uncited entries |

### Plot helper

Needs matplotlib.

```python
import sys
sys.path.insert(0, "scripts")
import paper_plot as pp

pp.apply_style(font_size=9)           # Arial or Helvetica, black text, faint dashed grid
fig, ax = pp.new_figure(width=3.25)   # inches, wider than tall
ax.plot(x, y, label="Ours")
pp.round_ticks(ax, axis="y")          # 30, 50, 70 and not 30.3, 50.8, 71.3
pp.save(fig, "figures/accuracy.pdf")  # vector PDF, cropped tight
```

`apply_style` warns when neither Arial nor Helvetica is installed and returns the font it fell back to.

## Limits

- The checker matches patterns in source. Expect some false positives, and confirm each finding before acting on it.
- Paragraph and abstract lengths are estimated from word counts, because typeset lines are not visible in source.
- Font size inside figures, widow lines, page count and figure placement need the compiled PDF. The checker lists these as reminders and does not test them.
- The checker cannot tell whether a reference exists. Verify every `.bib` entry against the publisher or Google Scholar.
- The plot helper implements the written figure rules. It is not the lab's own Colab plot template, which the writing guide links to.
- The list of AI-sounding words goes beyond the single example ("delve") that the guide gives.
- The checker has been run on its own test fixtures and one public LaTeX template. It has not been tested on a large set of real papers.
- The skill was built and checked in a Claude environment. In Codex, OpenCode and Antigravity it follows the documented install paths but has not been run there.

## Repository layout

```
SKILL.md                      entry point: modes, core rules, audit report format
references/writing-rules.md   writing guide restated, with the source's rule IDs
references/figure-rules.md    figure guide restated, with IDs assigned here
scripts/check_paper.py        LaTeX and BibTeX checker
scripts/paper_plot.py         matplotlib defaults for paper figures
tests/test_scripts.py         tests for both scripts
```

Two notes on rule IDs. The writing guide reuses the prefixes G and C for different sections, so this skill writes the LLM-use rules as LLM.0 to LLM.5 and the code-release rules as CR.1 to CR.6. The figure guide has no rule numbers, so the IDs in `references/figure-rules.md` were assigned here.

## Tests

```bash
python -m unittest discover -s tests -v
```

The plot tests are skipped when matplotlib is not installed.

## Attribution and license

The rules come from the two guides by Zhuang Liu linked at the top. Each guide says it is intended for his group members and that others are welcome to adopt or adapt it. Neither source repository has a license file. The reference files here restate the rules as of the source commits dated 16 December 2026, and the example images from the figure guide are not copied into this repository.

The code and text written for this repository are released under the [MIT License](LICENSE). That license covers this adaptation only. The underlying rules remain Zhuang Liu's work, so keep the attribution above when you reuse them.
