"""Embed real (processed) results into dashboard/index.html.  python3 dashboard/build_dashboard.py"""
import json, subprocess, datetime
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[1]
S = json.loads((R / "data/processed/analysis_summary.json").read_text())["hypotheses"]
short = lambda v: v.split(":")[0] if isinstance(v, str) else str(v)
hyp = [["H0", "supported (theorem)"], ["H1", short(S["H1"]["verdict"])], ["H2a", S["H2"]["verdict_a"]], ["H2b", short(S["H2"]["verdict_b"])],
       ["H3", short(S["H3"]["verdict"])], ["H4", short(S["H4"]["verdict"])], ["H5", short(S["H5"]["verdict"])], ["H6", S["H6"]["verdict"]]]
e1 = pd.read_csv(R / "data/raw/E1_noise_vs_dfr.csv")
e2 = pd.read_csv(R / "data/raw/E2_dimension_threshold.csv")
e3 = pd.read_csv(R / "data/raw/E3a_modulus_fixed_noise.csv")
isum = pd.read_csv(R / "data/processed/is_summary.csv")
e8 = pd.read_csv(R / "data/raw/E8_ntt_benchmark.csv")
data = {"meta": {"commit": subprocess.check_output(["git", "-C", str(R), "rev-parse", "HEAD"], text=True).strip(),
                 "generated": datetime.date.today().isoformat()},
        "hyp": hyp,
        "e1": [[r.label, r.var_e, r.dfr, int(r.mc_N), "" if pd.isna(r.mc_fail) else int(r.mc_fail)] for r in e1.itertuples()],
        "e2": [[int(r.m), "" if pd.isna(r.n) else int(r.n), "−∞ (DFR = 0)" if r.dfr == 0 else round(r.log10_dfr, 3)] for r in e2.itertuples()],
        "e3a": [[int(r.q), round(r.log10_dfr, 3)] for r in e3.itertuples()],
        "is": [[int(r.eta), int(r.m), int(r.q), r.exact, r.coverage, r.variance_reduction] for r in isum.itertuples()],
        "e8": [[int(r.n), r.method, r.median_s] for r in e8.itertuples()]}
html = (R / "dashboard/template.html").read_text().replace("/*__DATA__*/null", json.dumps(data))
(R / "dashboard/index.html").write_text(html)
print("dashboard/index.html", len(html))

# Artifact variant (Phase 16): same page, but no print button and export by copy instead of download,
# because downloads and window.print are not available inside the artifact viewer.
art = html.replace("MATHCRYPT PQC Research Laboratory</title>", "MATHCRYPT PQC Laboratory</title>")
art = art.replace('<button class="btn" onclick="window.print()" data-i="pdf">PDF-звіт</button>', "")
old_dl = 'function dl(name,text,type){const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([text],{type}));a.download=name;a.click()}'
new_dl = ('function dl(name,text,type){let box=document.getElementById("exp-box");if(!box){box=document.createElement("textarea");'
          'box.id="exp-box";box.style.cssText="width:100%;height:180px;margin-top:10px;font:12px monospace";'
          'document.getElementById("hist-t").before(box)}box.value=text;try{navigator.clipboard.writeText(text).then(()=>'
          '{box.placeholder="copied"}).catch(()=>{})}catch(e){}}')
assert old_dl in art and "window.print()\" data-i=\"pdf\"" not in art
art = art.replace(old_dl, new_dl)
(R / "dashboard/artifact.html").write_text(art)
print("dashboard/artifact.html", len(art))
