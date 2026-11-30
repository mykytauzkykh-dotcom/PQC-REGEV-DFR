"""Build all figures from data/raw and data/processed (PNG, SVG, PDF).  python3 -m figures.make_figures
Palette: validated categorical order (blue, orange, aqua, yellow, magenta, green) from the dataviz
reference palette; contrast WARN mitigated by legends + distinct marker shapes + CSV tables."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.spatial import Voronoi, voronoi_plot_2d

from src import lattice_geometry as lg
from src import noise_distributions as nd
from src.lwe import correct_region_bounds

ROOT = Path(__file__).resolve().parents[1]
RAW, PROC, OUT = ROOT / "data/raw", ROOT / "data/processed", ROOT / "figures"
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
MK = ["o", "s", "^", "D", "v", "P"]
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2,
                     "legend.frameon": False, "figure.dpi": 150, "savefig.bbox": "tight"})


def save(fig, name):
    for ext in ("png", "svg", "pdf"):
        fig.savefig(OUT / f"{name}.{ext}")
    plt.close(fig)


def raw(n):
    return pd.read_csv(RAW / f"{n}.csv")


def mcproc():
    return pd.read_csv(PROC / "mc_vs_exact.csv")


def fig1_noise():
    d = raw("E1_noise_vs_dfr"); mc = mcproc()
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    for i, (dist, name) in enumerate((("cbd", "CBD(η)"), ("dgauss", "discrete Gaussian, same variance"))):
        s = d[d.dist == dist]
        ax.plot(s.var_e, s.log10_dfr, color=C[i], marker=MK[i], ms=6, label=f"exact: {name}")
        mm = mc[(mc.source == "E1_noise_vs_dfr") & (mc.kind == "main") & (mc.label.isin(s.label))]
        mm = mm.merge(s[["label", "var_e"]], on="label")
        ax.errorbar(mm.var_e + (0.03 if i else -0.03), np.log10(mm.estimate),
                    yerr=[np.log10(mm.estimate) - np.log10(mm.wilson_lo), np.log10(mm.wilson_hi) - np.log10(mm.estimate)],
                    fmt="none", ecolor=TXT, elinewidth=1, capsize=2, label="Monte Carlo, 95% Wilson CI" if i == 0 else None)
    ax.set_xlabel("Var(e)  (CBD: η/2)"); ax.set_ylabel("log10 DFR")
    ax.set_title("E1  DFR vs noise level  (q = 257, m = 256)", loc="left", color=TXT)
    ax.legend(); save(fig, "fig01_dfr_vs_noise")


def fig2_dimension():
    d = raw("E2_dimension_threshold")
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
    s = d[d.grid == "m"].copy()
    lg10 = s.log10_dfr.replace(-np.inf, np.nan)
    axs[0].plot(s.m[lg10.notna()], lg10.dropna(), color=C[0], marker="o", ms=5, label="exact DFR > 0")
    z = s[s.dfr == 0]
    axs[0].scatter(z.m, np.full(len(z), lg10.min() - 3), marker="v", color=C[1], s=40, label="DFR = 0 exactly")
    axs[0].axvline(63 / 2, color=TXT2, ls="--", lw=1)
    axs[0].text(30, -8, "threshold\nmB = M* = 63 ", color=TXT2, fontsize=8, ha="right")
    axs[0].set_xscale("log", base=2); axs[0].set_xlabel("m (number of LWE samples)"); axs[0].set_ylabel("log10 DFR")
    axs[0].set_title("Threshold crossing, CBD(2), q = 257", loc="left"); axs[0].legend(loc="center right")
    t = d[d.grid == "n"]
    axs[1].plot(t.n, t.log10_dfr, color=C[0], marker="o", ms=5)
    for r in t.itertuples():
        axs[1].annotate(f"m={r.m}", (r.n, r.log10_dfr), textcoords="offset points", xytext=(4, -10), fontsize=7, color=TXT2)
    axs[1].set_xscale("log", base=2); axs[1].set_xlabel("n  (m = ⌈1.1(n+1)log₂q⌉)"); axs[1].set_ylabel("log10 DFR")
    axs[1].set_title("Dimension acts only through m (Thm 3.4)", loc="left")
    save(fig, "fig02_dfr_vs_dimension")


def fig3_modulus():
    a = raw("E3a_modulus_fixed_noise"); b = raw("E3b_modulus_fixed_ratio")
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
    axs[0].plot(a.q, a.log10_dfr, color=C[0], marker="o", ms=5)
    axs[0].set_xscale("log"); axs[0].set_xlabel("q"); axs[0].set_ylabel("log10 DFR")
    axs[0].set_title("E3a  fixed absolute noise CBD(4), m = 256", loc="left")
    axs[1].plot(b.q, b.dfr * 1e3, color=C[1], marker="s", ms=5, label="numerical (FFT path)")
    mc = mcproc(); mm = mc[(mc.source == "E3b_modulus_fixed_ratio") & (mc.kind == "main")]
    axs[1].errorbar(mm.q * 1.03, mm.estimate * 1e3, yerr=[(mm.estimate - mm.wilson_lo) * 1e3, (mm.wilson_hi - mm.estimate) * 1e3],
                    fmt="o", ms=3, color=TXT, capsize=2, lw=1, label="Monte Carlo, 95% Wilson CI")
    axs[1].set_xscale("log"); axs[1].set_xlabel("q"); axs[1].set_ylabel("DFR × 10³")
    axs[1].set_xticks([257, 521, 1031, 2053, 4093], ["257", "521", "1031", "2053", "4093"]); axs[1].minorticks_off()
    axs[1].set_title("E3b  fixed ratio sd(S)/q = 0.08 (discrete Gaussian)", loc="left"); axs[1].legend()
    save(fig, "fig03_dfr_vs_modulus")


def fig4_distributions():
    d = pd.read_csv(PROC / "distribution_comparison.csv")
    e4 = raw("E4_distribution_comparison")
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.6))
    dists = [("uniform", nd.uniform(3)), ("cbd", nd.cbd(8)), ("dgauss", nd.discrete_gaussian(nd.solve_width_for_variance("dgauss", 4))),
             ("rgauss", nd.rounded_gaussian(nd.solve_width_for_variance("rgauss", 4)))]
    names = {"uniform": "uniform", "cbd": "centred binomial", "dgauss": "discrete Gaussian", "rgauss": "rounded Gaussian"}
    for i, (k, e) in enumerate(dists):
        x = e.support(); p = e.pmf_float(); sel = np.abs(x) <= 9
        axs[0].plot(x[sel] + (i - 1.5) * 0.08, p[sel], color=C[i], marker=MK[i], ms=4, lw=1, label=f"{names[k]} (kurt {float(e.kurtosis()):.2f})")
    axs[0].set_xlabel("e"); axs[0].set_ylabel("P(e)"); axs[0].set_title("Laws with Var(e) = 4", loc="left")
    axs[0].set_ylim(0, 0.27); axs[0].legend(fontsize=7, loc="upper right", ncol=2)
    for i, var in enumerate((2, 4, 10)):
        s = e4[e4.var_target == var]
        pv = s.pivot_table(index="q", columns="dist", values="log10_dfr")
        tos = s.groupby("q").t_over_sd.first()
        for j, k in enumerate(("uniform", "cbd", "rgauss")):
            axs[1].plot(tos, pv[k] - pv["dgauss"], color=C[[0, 1, 3][j]], marker=MK[i], ms=4, lw=1,
                        label=f"{names[k]}" if i == 0 else None)
    axs[1].axhline(0, color=TXT2, lw=1)
    axs[1].set_xlabel("decision margin / sd(S)"); axs[1].set_ylabel("log10 DFR − log10 DFR(discrete Gaussian)")
    axs[1].set_title("Equal-variance comparison (markers: Var 2 ○, 4 □, 10 △)", loc="left"); axs[1].legend(fontsize=7)
    save(fig, "fig04_noise_distribution_comparison")


def fig5_exact_vs_empirical():
    mc = mcproc(); mm = mc[(mc.kind == "main")]
    fig, ax = plt.subplots(figsize=(4.8, 4.4))
    lo, hi = np.log10(mm.exact.min()) - 0.3, np.log10(mm.exact.max()) + 0.3
    ax.plot([lo, hi], [lo, hi], color=TXT2, lw=1, ls="--", label="estimate = exact")
    for i, src in enumerate(mm.source.unique()):
        s = mm[mm.source == src]
        ax.errorbar(np.log10(s.exact), np.log10(s.estimate),
                    yerr=[np.log10(s.estimate) - np.log10(s.wilson_lo), np.log10(s.wilson_hi) - np.log10(s.estimate)],
                    fmt=MK[i], color=C[i], ms=5, lw=1, capsize=2, label=src.split("_")[0])
    ax.set_xlabel("log10 exact DFR"); ax.set_ylabel("log10 Monte Carlo estimate")
    ax.set_title("Exact vs empirical (main MC runs)", loc="left"); ax.legend(fontsize=7)
    save(fig, "fig05_exact_vs_empirical")


def fig6_approx_error():
    d = pd.read_csv(PROC / "approx_vs_exact.csv"); d = d[d.dfr > 0]
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.8))
    for i, (mth, nm) in enumerate((("normal", "normal"), ("normal_cc", "normal + cont. corr."), ("saddlepoint", "saddlepoint (LR)"))):
        axs[0].scatter(d.log10_dfr, d[f"log10ratio_{mth}"], s=14, color=C[i], marker=MK[i], label=nm, edgecolors="white", linewidths=0.4)
    axs[0].axhline(0, color=TXT2, lw=1); axs[0].set_xlabel("log10 exact DFR"); axs[0].set_ylabel("log10(approx / exact)")
    axs[0].set_title("Approximations (0 = exact)", loc="left"); axs[0].legend(fontsize=7)
    for i, (mth, nm) in enumerate((("chernoff", "Chernoff bound"), ("hoeffding", "Hoeffding bound"))):
        s = d[d[mth] < 1]
        axs[1].scatter(s.log10_dfr, s[f"log10ratio_{mth}"], s=14, color=C[3 + i], marker=MK[3 + i], label=nm, edgecolors="white", linewidths=0.4)
    axs[1].set_xlabel("log10 exact DFR"); axs[1].set_ylabel("log10(bound / exact)  (≥ 0)")
    axs[1].set_title("Upper bounds (points with bound < 1)", loc="left"); axs[1].legend(fontsize=7)
    save(fig, "fig06_approximation_error")


def fig7_is():
    s = pd.read_csv(PROC / "is_summary.csv").sort_values("exact")
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
    axs[0].scatter(np.log10(s.exact), np.log10(s.variance_reduction), color=C[0], s=30)
    axs[0].axhline(3, color=TXT2, ls="--", lw=1); axs[0].text(np.log10(s.exact).min(), 3.15, "H6 target 10³", color=TXT2, fontsize=8)
    axs[0].set_xlabel("log10 exact DFR"); axs[0].set_ylabel("log10 variance reduction vs direct MC")
    axs[0].set_title("Importance sampling efficiency (M = 10⁵)", loc="left")
    axs[1].bar(range(len(s)), s.coverage, color=C[0], width=0.6)
    axs[1].axhline(0.95, color=TXT2, ls="--", lw=1)
    axs[1].set_xticks(range(len(s)), [f"CBD({r.eta}) m={r.m} q={r.q}\n{r.exact:.0e}" for r in s.itertuples()], rotation=60, fontsize=6, ha="right")
    axs[1].set_ylim(0.6, 1.02); axs[1].set_ylabel("coverage of 95% CI (50 reps)"); axs[1].set_xlabel("exact DFR of configuration")
    axs[1].set_title("Interval coverage per configuration", loc="left")
    save(fig, "fig07_rare_event_estimator")


def fig8_9_ntt():
    d = raw("E8_ntt_benchmark"); d = d[d.q == 12289]
    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    for i, (mth, nm) in enumerate((("schoolbook_negacyclic", "schoolbook X^n+1"), ("ntt_negacyclic", "NTT X^n+1"),
                                   ("schoolbook_cyclic", "schoolbook X^n−1"), ("ntt_cyclic", "NTT X^n−1"))):
        s = d[d.method == mth]; ax.plot(s.n, s.median_s, color=C[i], marker=MK[i], ms=5, label=nm)
    ax.set_xscale("log", base=2); ax.set_yscale("log"); ax.set_xlabel("n"); ax.set_ylabel("median time (s), pure Python")
    ax.set_title("E8  multiplication time, q = 12289", loc="left"); ax.legend(fontsize=7); save(fig, "fig08_ntt_runtime")
    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    for i, kind in enumerate(("negacyclic", "cyclic")):
        a = d[d.method == f"schoolbook_{kind}"].set_index("n").median_s; b = d[d.method == f"ntt_{kind}"].set_index("n").median_s
        ax.plot(a.index, a / b, color=C[i], marker=MK[i], ms=5, label=kind)
    ax.axhline(1, color=TXT2, lw=1); ax.set_xscale("log", base=2); ax.set_xlabel("n"); ax.set_ylabel("speed-up (schoolbook / NTT)")
    ax.set_title("E8  NTT speed-up", loc="left"); ax.legend(); save(fig, "fig09_ntt_speedup")


def fig10_geometry():
    d = raw("E7_lattice_geometry")
    fig, axs = plt.subplots(1, 4, figsize=(13, 3.4))
    for k, (name, B) in enumerate(lg.BASES.items()):
        ax = axs[k]; pts = lg.lattice_points(B, 4)
        vor = Voronoi(pts)
        voronoi_plot_2d(vor, ax=ax, show_points=False, show_vertices=False, line_colors=GRID.replace("e6", "b0"), line_width=0.8)
        ax.scatter(pts[:, 0], pts[:, 1], color=TXT, s=8, zorder=3)
        s = d[(d.basis == name) & (d.sigma == 0.3)]
        ok = s.nearest_correct == 1
        ax.scatter(s.x[ok], s.y[ok], s=6, color=C[0], label="rounds to correct point", zorder=2)
        ax.scatter(s.x[~ok], s.y[~ok], s=12, color=C[1], marker="x", label="rounds to wrong point", zorder=4)
        for v in B:
            ax.annotate("", xy=v, xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=C[5], lw=1.5))
        ax.set_xlim(-2.6, 2.6); ax.set_ylim(-2.6, 2.6); ax.set_aspect("equal")
        ax.set_title(f"{name}: error rate {1-ok.mean():.2f}", loc="left", fontsize=9)
        if k == 0:
            ax.legend(fontsize=6, loc="lower left")
    ax = axs[3]; q = 17; h = q // 2; a0, b0 = correct_region_bounds(q)
    ang = 2 * np.pi * np.arange(q) / q
    C0 = {x % q for x in range(-a0, b0 + 1)}
    for x in range(q):
        col = C[0] if x in C0 else C[1]
        ax.scatter(np.sin(ang[x]), np.cos(ang[x]), s=60, color=col, marker="o" if x in C0 else "s", zorder=3)
        ax.text(1.18 * np.sin(ang[x]), 1.18 * np.cos(ang[x]), str(x), ha="center", va="center", fontsize=7, color=TXT2)
    ax.add_patch(plt.Circle((0, 0), 1, fill=False, color=GRID))
    ax.set_xlim(-1.4, 1.4); ax.set_ylim(-1.4, 1.4); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Decoding regions on Z_{q}: ○ → 0, □ → 1 (h = {h})", loc="left", fontsize=9)
    fig.suptitle("E7  geometric illustration (not an exact model of the scheme)", x=0.01, ha="left", color=TXT2, fontsize=9)
    save(fig, "fig10_lattice_geometry")


def fig11_per_key():
    pk = raw("E5_per_key"); s = pd.read_csv(PROC / "per_key_summary.csv")
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
    for i, eta in enumerate((2, 4, 6, 8)):
        v = np.log10(np.sort(pk[pk.eta == eta].dfr_key.clip(lower=1e-300)))
        axs[0].plot(v, np.linspace(0, 1, len(v)), color=C[i], label=f"CBD({eta})")
    axs[0].set_xlabel("log10 DFR(e) of a key"); axs[0].set_ylabel("fraction of keys (ECDF)")
    axs[0].set_title("Per-key DFR, 1000 keys each (q=257, m=256)", loc="left"); axs[0].legend(fontsize=7)
    axs[1].errorbar(np.log10(s.dfr_avg_exact.clip(lower=1e-300)), s.cv, yerr=[s.cv - s.cv_lo, s.cv_hi - s.cv],
                    fmt="o", color=C[0], capsize=2, lw=1)
    for r in s.itertuples():
        axs[1].annotate(f"η={r.eta}", (np.log10(max(r.dfr_avg_exact, 1e-300)), r.cv), textcoords="offset points", xytext=(4, 4), fontsize=7)
    axs[1].set_xlabel("log10 exact DFR_avg"); axs[1].set_ylabel("CV of DFR(e) across keys (bootstrap 95%)")
    axs[1].set_title("Key heterogeneity grows as DFR falls", loc="left")
    save(fig, "fig11_per_key_dfr")


if __name__ == "__main__":
    for f in (fig1_noise, fig2_dimension, fig3_modulus, fig4_distributions, fig5_exact_vs_empirical, fig6_approx_error,
              fig7_is, fig8_9_ntt, fig10_geometry, fig11_per_key):
        try:
            f(); print("ok", f.__name__)
        except FileNotFoundError as e:
            print("skip", f.__name__, e)
