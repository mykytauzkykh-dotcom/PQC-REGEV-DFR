"""Compare reproduced raw CSVs with the originals (ignoring wall-clock timing columns).
Usage: python3 tools/compare_reproduction.py <reproduced_data_dir>"""
import sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
rep = Path(sys.argv[1]) / "raw"
TIMING = {"seconds", "median_s", "peak_bytes"}
ok = True
for f in sorted(rep.glob("*.csv")):
    a = pd.read_csv(ROOT / "data/raw" / f.name); b = pd.read_csv(f)
    cols = [c for c in a.columns if c not in TIMING]
    same = a[cols].equals(b[cols])
    ok &= same
    print(("IDENTICAL " if same else "DIFFERENT ") + f.name)
sys.exit(0 if ok else 1)
