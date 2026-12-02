"""Tables for the Phase-23 manuscript, generated from Phase-21 outputs (no hand-typed numbers)."""
import json, math
import numpy as np, pandas as pd
def sci(x):
    if x == 0 or not np.isfinite(x): return '$0$' if x == 0 else '--'
    ex = math.floor(math.log10(abs(x))); return f"${x/10**ex:.2f}\\times10^{{{ex}}}$"
d = pd.read_csv('PER_KEY_EXACT_DISTRIBUTIONS.csv')
sel = d[(d.rho.astype(str).isin(['4', '4.0', 'q257'])) & (d.m.isin([64, 128, 256]))]
L = ['\\begin{tabular}{lrrlrlr}\\toprule law & $m$ & $q$ & DFR & $P(\\mathrm{DFR}(e)>\\text{mean})$ & median & CV \\\\ \\midrule']
for r in sel.itertuples():
    L.append(f"{r.law} & {r.m} & {r.q} & {sci(r.exact_dfr)} & {sci(r.P_gt_mean)} & {sci(r.median)} & {sci(r.cv)} \\\\")
L.append('\\bottomrule\\end{tabular}')
open('manuscript/revised_tables/perkey_phase21.tex', 'w').write('\n'.join(L).replace('sparse{-2,0,2}', '$\\{-2,0,2\\}$') + '\n')
s = json.load(open('phase21/analysis_summary.json'))
L = ['\\begin{tabular}{lrrrr}\\toprule method & evaluated & median $|\\log_{10}|$ & max $|\\log_{10}|$ & within $\\pm10\\%$ \\\\ \\midrule']
for k, lab in [('normal_cc', 'normal, cont.\\ corr.'), ('lr_hybrid', 'LR hybrid'), ('lr_cc1', 'LR CC1'), ('lr_cc2', 'LR CC2'), ('spmf', 'summed SP pmf')]:
    o = s[k]; L.append(f"{lab} & {o['n']} & {o['median_abs_log10']:.2g} & {o['max_abs_log10']:.3g} & {100*o['share_within_10pct']:.1f}\\% \\\\")
L.append('\\bottomrule\\end{tabular}')
open('manuscript/revised_tables/q4.tex', 'w').write('\n'.join(L) + '\n')
print(open('manuscript/revised_tables/q4.tex').read())
