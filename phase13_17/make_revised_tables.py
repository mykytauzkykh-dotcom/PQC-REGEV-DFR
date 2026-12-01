"""Generate the revised manuscript tables from Phase-13 outputs (no hand-typed numbers)."""
import json, math
import pandas as pd, numpy as np
v = pd.read_csv('phase13_17/saddlepoint/variants.csv')
pos = v[np.isfinite(v.log10_exact)]
names = [('normal', 'normal'), ('normal_cc', 'normal, cont.\\ corr.'), ('lr_hybrid', 'LR hybrid (Phase-4 method)'),
         ('lr_cc1', 'LR, first cont.\\ corr.\\ (CC1)'), ('lr_cc2', 'LR, second cont.\\ corr.\\ (CC2)'),
         ('spmf', 'summed saddlepoint pmf'), ('chernoff', 'Chernoff bound'), ('hoeffding', 'Hoeffding bound')]
L = ['\\begin{tabular}{lrrrr}\\toprule method & median & min & max & within $\\pm10\\%$ \\\\ \\midrule']
for k, lab in names:
    e = pos[k] - pos.log10_exact
    L.append(f"{lab} & {e.median():+.4f} & {e.min():+.2f} & {e.max():+.2f} & {100*((10**e-1).abs()<=0.1).mean():.1f}\\% \\\\")
L.append('\\bottomrule\\end{tabular}')
open('manuscript/revised_tables/approx.tex', 'w').write('\n'.join(L) + '\n')
pk = json.load(open('phase13_17/per_key/per_key_exact.json'))
def sci(x):
    if x == 0: return '$0$'
    ex = math.floor(math.log10(x)); m = x / 10 ** ex
    return f"${m:.2f}\\times10^{{{ex}}}$"
L = ['\\begin{tabular}{lrr}\\toprule & $\\eta=1$ & $\\eta=2$ \\\\ \\midrule']
rows = [('mean $=\\mathrm{DFR}_{\\mathrm{avg}}$', 'mean'), ('median', 'median'), ('99\\% quantile', 'q99'), ('99.9\\% quantile', 'q999')]
for lab, k in rows:
    L.append(f"{lab} & {sci(pk['eta1_law'][k])} & {sci(pk['eta2_law'][k])} \\\\")
L.append(f"$\\log_{{10}}$(mean/median) & {pk['eta1_law']['log10_mean_over_median']:.2f} & {pk['eta2_law']['log10_mean_over_median']:.2f} \\\\")
L.append(f"$P(\\mathrm{{DFR}}(e)>\\text{{mean}})$ & {sci(pk['eta1_law']['P_dfr_gt_mean'])} & {sci(pk['eta2_law']['P_dfr_gt_mean'])} \\\\")
L.append(f"ratio mean / (mean of 1000 keys): observed & {pk['eta1_law']['observed_ratio_mean_over_samplemean']:.0f} & {pk['eta2_law']['observed_ratio_mean_over_samplemean']:.2f} \\\\")
L.append(f"\\quad exact sampling law: median [5\\%, 95\\%] & {pk['eta1_law']['ratio_median_over_resamples']:.0f} [{pk['eta1_law']['ratio_q05']:.0f}, {sci(pk['eta1_law']['ratio_q95'])}] & {pk['eta2_law']['ratio_median_over_resamples']:.2f} [{pk['eta2_law']['ratio_q05']:.2f}, {pk['eta2_law']['ratio_q95']:.1f}] \\\\")
L.append(f"KS distance, E5 sample vs exact law & {pk['eta1_law']['KS_sample_vs_exact']:.3f} & {pk['eta2_law']['KS_sample_vs_exact']:.3f} \\\\")
L.append('\\bottomrule\\end{tabular}')
open('manuscript/revised_tables/perkey_exact.tex', 'w').write('\n'.join(L) + '\n')
print(open('manuscript/revised_tables/approx.tex').read()); print(open('manuscript/revised_tables/perkey_exact.tex').read())
