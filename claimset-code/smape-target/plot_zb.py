"""Figures of H57 and H58 (plan PL26), computed exactly from the laws of zb_check.py (sums over the support of count
laws, quadrature for gamma actuals).

    python3 plot_zb.py OUT_DIR

writes OUT_DIR/figures and OUT_DIR/zb_curves.csv:

figures/kinks.png        H57 (a)-(c): zero-inflated counts. Left, expected sMAPE and msMAPE (nu = 1) against the
                         forecast: continuous, with a kink at each positive atom. Right, their right and left derivatives: equal
                         between the atoms, with an upward jump 2a(f,f)P(y = f) at each; the minimiser is the atom where
                         the derivative crosses zero.
figures/zero_pull.png    H57 (d): the target (minimiser over f >= 0) against the share of zero actuals. On f > 0 zeros
                         leave the derivative of expected sMAPE unchanged and add P(y = 0) nu/(f + nu)^2 to that of
                         msMAPE; sMAPE's target moves only through its jump at f = 0 (C7).
figures/msmape_gap.png   H58: left, |E s_nu - E s| against the forecast for four laws, under their bounds P(y < nu);
                         right, P(y < 1) against the coefficient of variation for gamma, lognormal and inverse Gaussian
                         actuals with mean 100, the table's values marked.
"""
import csv
import math
import os
import sys

import matplotlib
import numpy as np
from scipy import integrate, optimize, stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zb_check import a, a_nu, s, s_nu, sgn_m, sgn_p  # noqa: E402

INK, MUTED, GRID = "#0b0b0b", "#6b6a66", "#e6e5e1"
BLUE, ORANGE, GREEN, PURPLE = "#1c5cab", "#d9730d", "#2e7d32", "#7b3fa0"
NU = 1.0


def style(ax):
    ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)


def zero_inflated(p, kmax=80):
    """y = BZ, B Bernoulli(p), Z = 1 + NB(2, 0.4): the zero-inflated counts of zb_check.py."""
    k = np.arange(kmax)
    pz = stats.nbinom.pmf(k, 2, 0.4)
    ys = np.concatenate([[0.0], k + 1.0]); ps = np.concatenate([[1 - p], p * pz])
    return ys, ps / ps.sum()


def poisson(lam, kmax=80):
    ys = np.arange(kmax, dtype=float); ps = stats.poisson.pmf(ys, lam)
    return ys, ps / ps.sum()


def L(ys, ps, f, nu=None):
    return float(np.sum(ps * (s(ys, f) if nu is None else s_nu(ys, f, nu))))


def D(ys, ps, f, side, nu=None):
    sg = sgn_p(ys, f) if side > 0 else sgn_m(ys, f)
    return float(np.sum(ps * (a(ys, f) if nu is None else a_nu(ys, f, nu)) * sg))


def argmin_pos(ys, ps, nu=None, lo=0.01):
    """The minimiser over f >= lo: the expected term is piecewise smooth between atoms, so scan the atoms and a fine
    grid, then refine."""
    grid = np.unique(np.concatenate([ys[(ys >= lo) & (ys < 40)], np.linspace(lo, 40, 4000)]))
    vals = [L(ys, ps, f, nu) for f in grid]
    i = int(np.argmin(vals)); f0 = grid[i]
    if np.any(np.isclose(ys, f0)):
        return f0
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    return optimize.minimize_scalar(lambda f: L(ys, ps, f, nu), bounds=(lo, hi), method="bounded",
                                    options={"xatol": 1e-9}).x


def kinks(out, rows):
    ys, ps = zero_inflated(0.7)
    fs = np.linspace(0.05, 8, 1600)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
    for nu, col, lab in ((None, BLUE, "sMAPE"), (NU, ORANGE, f"msMAPE (ν = {NU:g})")):
        Ls = [L(ys, ps, f, nu) for f in fs]
        ax1.plot(fs, Ls, color=col, lw=2, label=f"expected {lab} term")
        atoms = np.arange(1, 9)
        ax1.plot(atoms, [L(ys, ps, f, nu) for f in atoms], "o", color=col, ms=4.5)
        m = argmin_pos(ys, ps, nu)
        ax1.plot([m], [L(ys, ps, m, nu)], "D", color=col, mfc="white", mew=1.8, ms=8)
        for f in fs:
            rows.append(dict(figure="kinks", law="zero-inflated p=0.7", measure=lab, f=f, value=L(ys, ps, f, nu),
                             right=D(ys, ps, f, 1, nu), left=D(ys, ps, f, -1, nu)))
        # one-sided derivatives: step plot with the jump at each atom
        for k in range(0, 8):
            seg = np.linspace(max(k, 0.05) + 1e-9, k + 1 - 1e-9, 200)
            ax2.plot(seg, [D(ys, ps, g, 1, nu) for g in seg], color=col, lw=2,
                     label=f"{lab}: derivative" if k == 0 else None)
        for k in range(1, 9):
            r, l = D(ys, ps, k, 1, nu), D(ys, ps, k, -1, nu)
            ax2.plot([k, k], [l, r], color=col, lw=1, ls=":")
            ax2.plot([k], [l], "o", color=col, mfc="white", ms=4.5); ax2.plot([k], [r], "o", color=col, ms=4.5)
    ax1.text(7.9, 0.75, "dots: atoms of the actuals (kinks)\ndiamonds: minimisers", ha="right", va="top",
             fontsize=8.5, color=MUTED)
    ax1.set_xlabel("forecast f"); ax1.set_ylabel("expected term"); ax1.legend(fontsize=9, frameon=False)
    ax1.set_title("Expected terms: continuous, kinked at the atoms", fontsize=10, loc="left"); style(ax1)
    ax2.axhline(0, color=INK, lw=0.9)
    py2 = ps[2]
    ax2.annotate(f"jump at f = 2: 2a(2,2)P(y = 2)\n= P(y = 2)/2 = {py2 / 2:.3f}", (2, D(ys, ps, 2, 1)),
                 (2.6, 0.12), fontsize=8.5, color=BLUE, arrowprops=dict(arrowstyle="->", color=BLUE))
    ax2.set_ylim(-0.32, 0.22)
    ax2.set_xlabel("forecast f"); ax2.set_ylabel("one-sided derivative")
    ax2.legend(fontsize=9, frameon=False, loc="lower right")
    ax2.set_title("Derivatives: left (open) and right (filled) differ only at atoms", fontsize=10, loc="left")
    style(ax2)
    fig.suptitle("H57. Zero-inflated counts (30% zeros, otherwise 1 + NB(2, 0.4)): one-sided derivatives with an "
                 "upward jump at each positive atom", fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(os.path.join(out, "figures", "kinks.png"), dpi=160); plt.close(fig)


def target(ys, ps, nu=None):
    """The minimiser over f >= 0. Expected sMAPE jumps down at f = 0 by P(y = 0) (a zero forecast scores 0 on a zero
    actual and 1 on the rest), so f = 0 is compared with the best positive forecast (C7); expected msMAPE is
    continuous at 0 (C20 (c)) and is searched from 0."""
    if nu is not None:
        return argmin_pos(ys, ps, nu, lo=0.0)
    m = argmin_pos(ys, ps)
    return 0.0 if L(ys, ps, 0.0) < L(ys, ps, m) else m


def zero_pull(out, rows):
    p0s = np.linspace(0, 0.9, 91)
    fig, ax = plt.subplots(figsize=(8.8, 5))
    for nu, col, lab in ((None, BLUE, "sMAPE"), (0.5, GREEN, "msMAPE, ν = 0.5"), (NU, ORANGE, "msMAPE, ν = 1"),
                         (2.5, PURPLE, "msMAPE, ν = 2.5")):
        ms = []
        for p0 in p0s:
            ys, ps = zero_inflated(1 - p0)
            ms.append(target(ys, ps, nu))
            rows.append(dict(figure="zero_pull", law=f"zero-inflated, zero share {p0:.2f}", measure=lab, f="",
                             value=ms[-1], right="", left=""))
        ax.plot(p0s, ms, "-o", color=col, lw=1.8 if nu else 2.6, ms=3, label=lab, zorder=3 if nu is None else 2)
    ys, ps = zero_inflated(1.0)
    sp = L(ys, ps, argmin_pos(ys, ps))
    th = (1 - sp) / (2 - sp)
    ax.axvline(th, color=BLUE, ls=":", lw=1.2)
    ax.annotate(f"sMAPE: (1 − s₊)/(2 − s₊) = {th:.3f} (C7).\nThe jump of expected sMAPE at f = 0,\n"
                "not its slope, moves the target", (th, 1.5), (0.03, 1.1), fontsize=8.5, color=BLUE,
                arrowprops=dict(arrowstyle="->", color=BLUE))
    ax.set_xlabel("share of zero actuals P(y = 0)"); ax.set_ylabel("target (minimiser over f ≥ 0)")
    ax.legend(fontsize=9, frameon=False, loc="upper right", bbox_to_anchor=(1, 0.9)); style(ax)
    ax.text(0.99, 0.1, "nonzero actuals: 1 + NB(2, 0.4)", transform=ax.transAxes, ha="right", fontsize=8.5,
            color=MUTED)
    fig.suptitle("H57 (d). On f > 0, zero actuals leave the slope of expected sMAPE unchanged (they add a constant, "
                 "C27)\nand add P(y = 0)ν/(f + ν)² to that of msMAPE; sMAPE's target moves only by its jump at f = 0",
                 fontsize=10, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(os.path.join(out, "figures", "zero_pull.png"), dpi=160); plt.close(fig)


def gamma_gap(f, cv, nu, mean=100.0):
    """|E s_nu - E s| for gamma actuals: the terms agree for y >= nu, so integrate over (0, nu) only."""
    k = 1 / cv ** 2; law = stats.gamma(k, scale=mean / k)
    g = lambda y: float(s_nu(y, f, nu) - s(y, f)) * law.pdf(y)  # noqa: E731
    pts = [x for x in (f,) if 0 < x < nu]
    # substitute y = nu u^(1/k) to remove the density's singularity at 0
    h = lambda u: float(s_nu(nu * u ** (1 / k), f, nu) - s(nu * u ** (1 / k), f))  # noqa: E731
    val, _ = integrate.quad(h, 0, 1, points=[(x / nu) ** k for x in pts] or None, limit=200)
    return abs(val * law.cdf(nu)), law.cdf(nu)


def gap(out, rows):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.9))
    fs = np.geomspace(1e-4, 100, 601)
    laws = [("Poisson(0.5)", poisson(0.5), BLUE), ("zero-inflated, 30% nonzero", zero_inflated(0.3), PURPLE),
            ("Poisson(4)", poisson(4), GREEN)]
    for name, (ys, ps), col in laws:
        d = [abs(L(ys, ps, f, NU) - L(ys, ps, f)) for f in fs]
        b = float(ps[ys < NU].sum())
        ax1.plot(fs, d, color=col, lw=2, label=f"{name}: P(y < 1) = {b:.3f}")
        ax1.axhline(b, color=col, ls="--", lw=1)
        rows += [dict(figure="msmape_gap", law=name, measure="|E s_nu - E s|, nu = 1", f=f, value=v, right="",
                      left="") for f, v in zip(fs, d)]
    fg = fs
    gg = [gamma_gap(f, 3, NU) for f in fg]
    b = gg[0][1]
    ax1.plot(fg, [v for v, _ in gg], color=ORANGE, lw=2, label=f"gamma, mean 100, CV 3: P(y < 1) = {b:.3f}")
    ax1.axhline(b, color=ORANGE, ls="--", lw=1)
    rows += [dict(figure="msmape_gap", law="gamma mean 100 CV 3", measure="|E s_nu - E s|, nu = 1", f=f, value=v,
                  right="", left="") for f, (v, _) in zip(fg, gg)]
    ax1.set_xscale("log"); ax1.set_xlim(1e-4, 100); ax1.set_ylim(0, 0.75)
    ax1.set_xlabel("forecast f"); ax1.set_ylabel("|E sMAPE − E msMAPE| (terms, ν = 1)")
    ax1.legend(fontsize=8.3, frameon=False, loc="lower left", bbox_to_anchor=(0, 0.04))
    ax1.set_title("The gap stays under its bound P(y < ν) (dashed)", fontsize=10, loc="left"); style(ax1)

    cs = np.linspace(0.1, 3, 300)
    fams = {"gamma": (lambda c: stats.gamma.cdf(1, 1 / c ** 2, scale=100 * c ** 2), ORANGE),
            "lognormal": (lambda c: stats.lognorm.cdf(1, math.sqrt(math.log1p(c ** 2)),
                                                      scale=100 * math.exp(-math.log1p(c ** 2) / 2)), BLUE),
            "inverse Gaussian": (lambda c: stats.invgauss.cdf(1, c ** 2, scale=100 / c ** 2), GREEN)}
    for name, (F, col) in fams.items():
        v = np.array([F(c) for c in cs])
        ax2.plot(cs, v, color=col, lw=2, label=name)
        tc = [0.5, 1, 1.5, 2, 3]
        ax2.plot(tc, [F(c) for c in tc], "o", color=col, ms=5)
        rows += [dict(figure="p_below_one", law=f"{name} mean 100", measure="P(y < 1)", f=c, value=x, right="",
                      left="") for c, x in zip(cs, v)]
    ax2.annotate("0.496", (3, fams["gamma"][0](3)), (2.55, 0.06), fontsize=8.5, color=ORANGE,
                 arrowprops=dict(arrowstyle="->", color=ORANGE))
    ax2.set_yscale("log"); ax2.set_ylim(1e-12, 1.5)
    ax2.set_xlabel("coefficient of variation"); ax2.set_ylabel("P(y < 1), actuals with mean 100")
    ax2.legend(fontsize=9, frameon=False, loc="lower right")
    ax2.set_title("How large the bound gets: dots are the table's values", fontsize=10, loc="left"); style(ax2)
    fig.suptitle("H58. msMAPE and sMAPE differ in expectation by at most P(y < ν), which is not always small",
                 fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(os.path.join(out, "figures", "msmape_gap.png"), dpi=160); plt.close(fig)


def main(out):
    os.makedirs(os.path.join(out, "figures"), exist_ok=True)
    rows = []
    kinks(out, rows); zero_pull(out, rows); gap(out, rows)
    with open(os.path.join(out, "zb_curves.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["figure", "law", "measure", "f", "value", "right", "left"])
        w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
