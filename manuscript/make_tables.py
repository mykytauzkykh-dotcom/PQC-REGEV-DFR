"""Generate LaTeX tables for the manuscript from data (no hand-typed numbers)."""
import json, math
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[1]; OUT = R / "manuscript" / "tables"; OUT.mkdir(exist_ok=True)
def sci(x, d=3):
    if x == 0: return "$0$"
    e = math.floor(math.log10(abs(x))); m = x / 10 ** e
    return f"${m:.{d-1}f}\\times10^{{{e}}}$" if (e < -2 or e > 4) else f"${x:.{d}g}$"
def lg(v): return "$-\\infty$" if v == -np.inf or (isinstance(v, float) and math.isinf(v)) else f"${v:.2f}$"
mc = pd.read_csv(R / "data/processed/mc_vs_exact.csv")
e1 = pd.read_csv(R / "data/raw/E1_noise_vs_dfr.csv")
rows = []
for r in e1.itertuples():
    m = mc[(mc.source == "E1_noise_vs_dfr") & (mc.kind == "main") & (mc.label == r.label)]
    if len(m):
        m = m.iloc[0]; mcs = f"{int(m.fail)}/{int(m.N)}"; ci = f"[{sci(m.wilson_lo)}, {sci(m.wilson_hi)}]"
    else:
        mcs, ci = "---", "---"
    rows.append(f"{r.label} & {r.var_e:g} & {sci(r.dfr)} & {mcs} & {ci} \\\\")
(OUT / "e1.tex").write_text("\\begin{tabular}{lrlrl}\\toprule law & $\\mathrm{Var}(e)$ & exact DFR & MC failures/$N$ & Wilson 95\\% \\\\ \\midrule\n" + "\n".join(rows) + "\n\\bottomrule\\end{tabular}\n")
e2 = pd.read_csv(R / "data/raw/E2_dimension_threshold.csv")
s = e2[e2.grid == "m"]
rows = [f"{int(r.m)} & {int(r.m*2)} & {lg(r.log10_dfr) if r.dfr>0 else '$-\\infty$ (exactly 0)'} \\\\" for r in s.itertuples()]
(OUT / "e2.tex").write_text("\\begin{tabular}{rrl}\\toprule $m$ & $mB$ & $\\log_{10}$ DFR \\\\ \\midrule\n" + "\n".join(rows) + "\n\\bottomrule\\end{tabular}\n")
a = pd.read_csv(R / "data/processed/approx_vs_exact.csv"); a = a[a.dfr > 0]
rows = []
for c, n in (("normal", "normal"), ("normal_cc", "normal, cont.\\ corr."), ("saddlepoint", "saddlepoint (LR)"), ("chernoff", "Chernoff bound"), ("hoeffding", "Hoeffding bound")):
    v = a[f"log10ratio_{c}"]
    rows.append(f"{n} & {v.median():+.3f} & {v.min():+.2f} & {v.max():+.2f} & {100*(v.abs()<math.log10(1.1)).mean():.1f}\\% \\\\")
(OUT / "approx.tex").write_text("\\begin{tabular}{lrrrr}\\toprule method & median & min & max & within $\\pm10\\%$ \\\\ \\midrule\n" + "\n".join(rows) + "\n\\bottomrule\\end{tabular}\n")
i = pd.read_csv(R / "data/processed/is_summary.csv").sort_values("exact")
rows = [f"CBD({int(r.eta)}) & {int(r.m)} & {int(r.q)} & {sci(r.exact)} & {r.coverage:.2f} & {sci(r.variance_reduction,2)} & {r.mean_relerr*100:.2f}\\% \\\\" for r in i.itertuples()]
(OUT / "is.tex").write_text("\\begin{tabular}{lrrlrll}\\toprule $\\chi$ & $m$ & $q$ & exact DFR & coverage & var.\\ reduction & rel.\\ s.e. \\\\ \\midrule\n" + "\n".join(rows) + "\n\\bottomrule\\end{tabular}\n")
p = pd.read_csv(R / "data/processed/per_key_summary.csv")
rows = [f"{int(r.eta)} & {sci(r.dfr_avg_exact)} & {sci(r.median) if r.median>0 else '$<10^{-300}$'} & {sci(r.q99)} & {r.cv:.1f} [{r.cv_lo:.1f}, {r.cv_hi:.1f}] & {r.mean_over_exact:.3g} \\\\" for r in p.itertuples()]
(OUT / "perkey.tex").write_text("\\begin{tabular}{rlllll}\\toprule $\\eta$ & $\\mathrm{DFR}_{\\mathrm{avg}}$ & median $\\mathrm{DFR}(e)$ & 99\\% quantile & CV [boot.\\ 95\\%] & sample mean / exact \\\\ \\midrule\n" + "\n".join(rows) + "\n\\bottomrule\\end{tabular}\n")
print("tables written:", sorted(x.name for x in OUT.iterdir()))
