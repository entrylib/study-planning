"""One look and one vocabulary for the figures of study zero-bias.

Every figure script of the study draws with these colours, marks and labels, so that a reader who has read one figure
can read the next: a measure keeps its colour, a line is what the derivations give and a hollow marker what was
computed, the grey band is the set of admissible forecasts, and the axes are named with the terms the claims define
(bias tolerance, relative bias, constrained target, penalty weight). A headline states what the figure shows in one
sentence; the line under it says what the marks are.
"""
import re
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

# categorical slots of the reference palette, in fixed order
SLOT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT, TEXT2, GRID, SURFACE = "#191919", "#666666", "#e7e7e7", "#ffffff"
BAND = "#8a8a8a"  # the admissible forecasts, drawn as a wash
MEASURE_COLOUR = {"RMSE": SLOT[0], "MAE": SLOT[1], "MAPE": SLOT[2], "sMAPE": SLOT[3], "msMAPE": SLOT[4]}
LOWER_UPPER = LinearSegmentedColormap.from_list("lower_upper", [SLOT[0], "#efefef", SLOT[7]])  # diverging: blue, red

# the vocabulary of the axes
TOL = "bias tolerance δ"
RB = "relative bias of the constrained target"
ARB = "absolute relative bias"
POSITION = "where the constrained target lies"
WEIGHT = "penalty weight λ"
N = "number of actuals n"
MARKS = ["o", "s", "^", "D", "v", "P"]


def use():
    plt.rcParams.update({
        "font.size": 9.5, "axes.edgecolor": TEXT2, "axes.labelcolor": TEXT, "axes.labelsize": 9.5,
        "xtick.color": TEXT2, "ytick.color": TEXT2, "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.7, "axes.axisbelow": True,
        "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9.5, "axes.titlelocation": "left",
        "lines.linewidth": 2.0, "lines.solid_capstyle": "round", "legend.frameon": False, "legend.fontsize": 8.5,
        "figure.dpi": 100, "text.color": TEXT,
    })


def colour(measure):
    """A measure keeps its colour in every figure (msMAPE whatever its nu)."""
    return MEASURE_COLOUR["msMAPE" if measure.startswith("msMAPE") else measure]


def computed(ax, x, y, color, label=None, marker="o", ms=5.5, **kw):
    """What was computed: hollow markers."""
    return ax.plot(x, y, marker, ls="none", color=color, mfc=SURFACE, mew=1.5, ms=ms, label=label, zorder=3, **kw)[0]


def derived(ax, x, y, color, label=None, lw=2.0, **kw):
    """What the derivations give: a line."""
    return ax.plot(x, y, "-", color=color, lw=lw, label=label, zorder=2, **kw)[0]


def reference(ax, y=None, x=None, label=None, **kw):
    """A reference line (the mean, a threshold): dashed, in the secondary text colour."""
    style = dict(color=TEXT2, lw=1.5, ls=(0, (4, 3)), zorder=1.5, label=label)
    style.update(kw)
    return ax.axhline(y, **style) if x is None else ax.axvline(x, **style)


def cone(ax, dmax, label_ends=True):
    """The admissible forecasts against the tolerance: relative bias between -delta and +delta."""
    d = [0, dmax]
    ax.fill_between(d, [0, -dmax], [0, dmax], color=BAND, alpha=0.14, lw=0, zorder=0.5)
    for s in (-1, 1):
        ax.plot(d, [0, s * dmax], color=TEXT2, lw=1.0, zorder=1)
    if label_ends:
        lo, hi = ax.get_ylim()
        for end, text in ((-dmax, "lower end, −δ"), (dmax, "upper end, +δ")):
            if lo <= end <= hi:  # clear of a marker drawn at the end itself
                ax.annotate(text, (dmax, end), xytext=(9, 0), textcoords="offset points", ha="left", va="center",
                            fontsize=8.5, color=TEXT2, annotation_clip=False)


def band_key(label="admissible forecasts", color=BAND):
    return Patch(facecolor=color, alpha=0.14, edgecolor="none", label=label)


def ends_band(ax):
    """The admissible forecasts on an axis of positions (ends_axis): the area between the lower and the upper end."""
    ax.axhspan(-1, 1, color=BAND, alpha=0.14, lw=0, zorder=0.5)


def marks_key(derived_label="derived", computed_label="computed"):
    """Legend entries that say what a line and a marker are."""
    out = []
    if derived_label:
        out.append(Line2D([], [], color=TEXT2, lw=2, label=derived_label))
    if computed_label:
        out.append(Line2D([], [], color=TEXT2, marker="o", ls="none", mfc=SURFACE, mew=1.5, ms=5.5,
                          label=computed_label))
    return out


def ends_axis(ax, lim=1.45):
    """A vertical axis that reads as a position in the admissible interval: lower end, the mean, upper end."""
    ax.set_ylim(-lim, lim)
    ax.set_yticks([-1, 0, 1])
    ax.set_yticklabels(["lower end\n(relative bias −δ)", "the mean", "upper end\n(relative bias +δ)"])
    ax.set_ylabel(POSITION)


def headline(fig, title, sub=None, key=None, ncol=None):
    """The figure's message in one sentence, under it what the marks are, and the legend (key: handles) in rows below
    the axes, where it covers no data. Call after the axes are drawn."""
    w, h = fig.get_size_inches()
    t = _balanced(title, max(30, int(w * 9.6)))
    s = _balanced(sub, max(40, int(w * 13.8))) if sub else None
    nt, ns = t.count("\n") + 1, (s.count("\n") + 1 if s else 0)
    top = 0.10 + 0.20 * nt + (0.06 + 0.165 * ns if s else 0) + 0.12
    bottom = 0.0
    if key:
        ncol = ncol or max(1, min(len(key), int(w // 2.3)))
        rows = [key[i:i + ncol] for i in range(0, len(key), ncol)]
        bottom = 0.14 + sum(0.07 + 0.17 * max(k.get_label().count("\n") + 1 for k in r) for r in rows)
    rect = (0, bottom / h, 1, 1 - top / h)
    fig.tight_layout(rect=rect)
    _fit_ylabels(fig, rect)
    if key:
        fig.legend(handles=key, loc="lower left", bbox_to_anchor=(0.012, 0.02 / h), ncol=ncol, fontsize=8.5,
                   frameon=False, columnspacing=1.8, handlelength=1.9, borderaxespad=0, borderpad=0)
    fig.text(0.012, 1 - 0.08 / h, t, ha="left", va="top", fontsize=11, fontweight="bold", linespacing=1.25)
    if s:
        fig.text(0.012, 1 - (0.08 + 0.20 * nt + 0.07) / h, s, ha="left", va="top", fontsize=9, color=TEXT2,
                 linespacing=1.3)


def _balanced(text, width):
    """Wrap to at most `width` characters, in lines of about one length: no line of one or two words at the end, and
    no line break inside "δ = 0.05"."""
    text = re.sub(r" ([=<>≤≥]) ", "\u00a0\\1\u00a0", text)
    n = len(textwrap.wrap(text, width))
    if n > 1:
        for wd in range(max(len(x) for x in text.split(" ")), width + 1):
            if len(textwrap.wrap(text, wd)) == n:
                width = wd
                break
    return textwrap.fill(text, width)


def _fit_ylabels(fig, rect):
    """A label of the vertical axis taller than its axes is put on two lines; if one still reaches above the room
    the axes have, the axes are lowered by as much. tight_layout does neither."""
    r = fig.canvas.get_renderer()
    wrapped = False
    for ax in fig.axes:
        lab = ax.yaxis.label
        txt = lab.get_text()
        if txt and "\n" not in txt and lab.get_window_extent(r).height > 0.98 * ax.get_window_extent(r).height:
            words = txt.split(" ")
            k = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(txt) / 2))
            lab.set_text(" ".join(words[:k]) + "\n" + " ".join(words[k:]))
            wrapped = True
    if wrapped:
        fig.tight_layout(rect=rect)
    H = fig.bbox.height
    over = max((ax.yaxis.label.get_window_extent(r).y1 / H for ax in fig.axes if ax.yaxis.label.get_text()),
               default=0) - rect[3]
    if over > 0:
        sp = fig.subplotpars
        fig.subplots_adjust(top=sp.top - over - 0.01)


def handles(ax):
    return ax.get_legend_handles_labels()[0]


WIDE = 9.6  # the widest a figure is drawn, in inches: wider ones are shrunk on a page until their text is too small
