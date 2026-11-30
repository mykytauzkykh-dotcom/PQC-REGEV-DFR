"""Shared experiment utilities: seeds, metadata, write-once raw data.

Research PRNG: numpy PCG64 seeded via SeedSequence(ROOT_SEED).  NOT cryptographically secure.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

import os
ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("MCPQC_DATA_DIR", ROOT / "data"))   # override to reproduce into a fresh directory
RAW = DATA / "raw"
PROC = DATA / "processed"
META = DATA / "metadata"
ROOT_SEED = 20261130
EXPERIMENT_IDS = {f"E{i}": i for i in range(1, 11)}


def rng_for(exp: str, *keys: int) -> np.random.Generator:
    """Independent stream per (experiment, configuration...) via SeedSequence spawn keys."""
    ss = np.random.SeedSequence(ROOT_SEED, spawn_key=(EXPERIMENT_IDS[exp],) + tuple(int(k) for k in keys))
    return np.random.default_rng(ss)


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def env_info() -> dict:
    import scipy, matplotlib
    return {"python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__,
            "matplotlib": matplotlib.__version__, "platform": platform.platform(), "machine": platform.processor()}


def write_raw(name: str, rows: list, meta: dict, force: bool = False) -> Path:
    """Write-once CSV in data/raw plus JSON metadata in data/metadata."""
    RAW.mkdir(parents=True, exist_ok=True); META.mkdir(parents=True, exist_ok=True)
    path = RAW / f"{name}.csv"
    if path.exists() and not force:
        raise FileExistsError(f"{path} exists: raw data is write-once (use --force only to regenerate deliberately)")
    keys = list(rows[0].keys())
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader(); w.writerows(rows)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    meta = dict(meta)
    meta.update({"file": f"data/raw/{name}.csv", "sha256": sha, "rows": len(rows), "root_seed": ROOT_SEED,
                 "git_commit": git_commit(), "env": env_info(),
                 "written_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    (META / f"{name}.json").write_text(json.dumps(meta, indent=2))
    return path


class Timer:
    def __enter__(self):
        self.t = time.perf_counter(); return self

    def __exit__(self, *a):
        self.dt = time.perf_counter() - self.t
