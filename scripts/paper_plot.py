"""Matplotlib defaults for paper figures, following references/figure-rules.md.

    import paper_plot as pp

    pp.apply_style(font_size=9)
    fig, ax = pp.new_figure(width=3.25)
    ax.plot(x, y, label="Ours")
    pp.round_ticks(ax, axis="y")
    pp.save(fig, "figures/accuracy.pdf")

This is an independent implementation of the written rules. It is not the lab's
Colab template that writing rule P.1 refers to.
"""
from __future__ import annotations

import warnings
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from cycler import cycler
from matplotlib import font_manager
from matplotlib.ticker import MaxNLocator

# PL.5: the guide's recommended starting colors.
PALETTE = ("#483e8c", "#1b76d2", "#dc8969")

# F.1: Arial or Helvetica. Anything after the first two is a fallback that
# apply_style warns about.
PREFERRED_FONTS = ("Arial", "Helvetica")
FALLBACK_FONTS = ("Liberation Sans", "Arimo", "Nimbus Sans", "DejaVu Sans")


def _installed(name: str) -> bool:
    try:
        font_manager.findfont(name, fallback_to_default=False)
    except ValueError:
        return False
    return True


def apply_style(font_size: float = 9.0, palette: tuple[str, ...] = PALETTE) -> str:
    """Set rcParams for paper figures and return the font family that will be used.

    font_size is in points and applies to all figure text (F.2). Pick the caption
    size of the paper or slightly larger, and create figures at their final width
    so the size is not rescaled in LaTeX.
    """
    if font_size <= 0:
        raise ValueError("font_size must be positive.")
    if not palette:
        raise ValueError("palette must contain at least one color.")
    available = [name for name in PREFERRED_FONTS + FALLBACK_FONTS if _installed(name)]
    chosen = available[0] if available else "sans-serif"
    if chosen not in PREFERRED_FONTS:
        warnings.warn(
            f"Neither Arial nor Helvetica is installed. Using {chosen}. The figure guide "
            "asks for Arial or Helvetica, so install one of them or tell the author which "
            "font was used.",
            stacklevel=2,
        )
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": available + ["sans-serif"],
        "font.size": font_size,
        "axes.titlesize": font_size,
        "axes.labelsize": font_size,
        "xtick.labelsize": font_size,
        "ytick.labelsize": font_size,
        "legend.fontsize": font_size,
        "figure.titlesize": font_size,
        "font.weight": "normal",
        "axes.titleweight": "normal",
        "axes.labelweight": "normal",
        # V.3: pure black text and borders.
        "text.color": "black",
        "axes.labelcolor": "black",
        "axes.edgecolor": "black",
        "xtick.color": "black",
        "ytick.color": "black",
        "axes.linewidth": 0.6,
        # PL.3: faint dashed grid behind the data.
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.linestyle": "--",
        "grid.linewidth": 0.5,
        "grid.alpha": 0.4,
        "axes.prop_cycle": cycler(color=list(palette)),
        "lines.linewidth": 1.5,
        "legend.frameon": False,
        # FM.1: embed TrueType fonts so PDF text stays selectable and editable.
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.01,
    })
    return chosen


def new_figure(width: float = 3.25, aspect: float = 0.68, nrows: int = 1, ncols: int = 1,
               **subplots_kwargs):
    """Create a figure whose panels are wider than tall (PL.2).

    width is the full figure width in inches as it will appear in the paper.
    aspect is the height to width ratio of each panel and must be below 1 unless
    you pass a larger value on purpose (for example for a heatmap), which warns.
    Returns (fig, ax) exactly as plt.subplots does.
    """
    if width <= 0 or aspect <= 0 or nrows < 1 or ncols < 1:
        raise ValueError("width and aspect must be positive, nrows and ncols at least 1.")
    if aspect >= 1:
        warnings.warn("aspect >= 1 gives a square or portrait panel. The figure guide asks "
                      "for line and scatter plots that are wider than tall.", stacklevel=2)
    height = width / ncols * aspect * nrows
    subplots_kwargs.setdefault("constrained_layout", True)
    return plt.subplots(nrows, ncols, figsize=(width, height), **subplots_kwargs)


def round_ticks(ax, axis: str = "y", max_ticks: int = 5) -> None:
    """Place ticks on round values such as 30, 50, 70 (PL.6)."""
    if axis not in ("x", "y", "both"):
        raise ValueError("axis must be 'x', 'y' or 'both'.")
    if max_ticks < 2:
        raise ValueError("max_ticks must be at least 2.")
    for name in ("x", "y"):
        if axis in (name, "both"):
            target = ax.xaxis if name == "x" else ax.yaxis
            target.set_major_locator(MaxNLocator(nbins=max_ticks, steps=[1, 2, 5, 10]))


def save(fig, path: str | Path) -> Path:
    """Save as a tightly cropped vector PDF (FM.1, FM.3) and return the path."""
    out = Path(path)
    if out.suffix.lower() != ".pdf":
        raise ValueError(f"Figures must be saved as .pdf, got '{out.name}'.")
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, bbox_inches="tight", pad_inches=0.01)
    return out
