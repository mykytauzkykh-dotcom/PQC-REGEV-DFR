"""Column-level comparison of a reproduction with the original raw data (Phase 15)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
rep = Path(sys.argv[1]) / "raw"
TIMING = {"seconds", "median_s", "peak_bytes"}
out = {}
for f in sorted(rep.glob("*.csv")):
    a = pd.read_csv(ROOT / "data/raw" / f.name); b = pd.read_csv(f)
    diffs = {}
    for c in a.columns:
        if c in TIMING: continue
        x, y = a[c], b[c]
        if x.equals(y): continue
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            xv, yv = x.to_numpy(float), y.to_numpy(float)
            both = np.isfinite(xv) & np.isfinite(yv)
            rel = np.abs(xv[both] - yv[both]) / np.maximum(np.abs(xv[both]), 1e-300)
            diffs[c] = {"rows_differing": int((~np.isclose(xv, yv, rtol=0, atol=0, equal_nan=True)).sum()),
                        "max_rel_diff": float(rel.max()) if rel.size else None,
                        "nan_pattern_equal": bool((np.isnan(xv) == np.isnan(yv)).all())}
        else:
            diffs[c] = {"rows_differing": int((x.astype(str) != y.astype(str)).sum())}
    out[f.name] = diffs or "IDENTICAL"
print(json.dumps(out, indent=1))
