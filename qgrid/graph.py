"""Graph input (SRS FR-01): edge-list CSV (source,target,weight) and MATPOWER case files with bus load / generation data."""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np


def load_edge_list(path) -> Tuple[int, List[Tuple[int, int]], np.ndarray]:
    """CSV with header source,target,weight. Node labels may be arbitrary strings; they are compressed to 0..n-1 (sorted order)."""
    rows = []
    with open(path, newline="", encoding="utf8") as f:
        for r in csv.DictReader(f):
            for c in ("source", "target", "weight"):
                if c not in r:
                    raise ValueError(f"missing column: {c}")
            w = float(r["weight"])
            if w <= 0:
                raise ValueError("weights must be positive")
            rows.append((r["source"], r["target"], w))
    labels = sorted({x for a, b, _ in rows for x in (a, b)}, key=lambda s: (len(s), s))
    idx = {l: i for i, l in enumerate(labels)}
    edges = [(idx[a], idx[b]) for a, b, _ in rows]
    w = np.array([x[2] for x in rows], dtype=float)
    return len(labels), edges, w / w.max()


def _block(txt: str, name: str) -> List[List[float]]:
    blk = re.search(r"mpc\.%s\s*=\s*\[(.*?)\];" % name, txt, re.S).group(1)
    return [[float(v) for v in re.split(r"[\s;]+", l.strip()) if v] for l in blk.splitlines() if l.strip() and not l.strip().startswith("%")]


def load_matpower_case(path) -> Dict:
    """Edges (weight = normalised 1/|x|), and net injection per bus in MW (generation - load), bus ids compressed to 0..n-1."""
    txt = Path(path).read_text()
    bus, gen, br = _block(txt, "bus"), _block(txt, "gen"), _block(txt, "branch")
    ids = sorted(int(b[0]) for b in bus)
    idx = {b: i for i, b in enumerate(ids)}
    load = np.zeros(len(ids))
    pg = np.zeros(len(ids))
    for b in bus:
        load[idx[int(b[0])]] = b[2]
    for g in gen:
        pg[idx[int(g[0])]] += g[1]
    edges = [(idx[int(r[0])], idx[int(r[1])]) for r in br]
    w = np.array([1.0 / abs(r[3]) if r[3] else 1.0 for r in br])
    return {"n": len(ids), "edges": edges, "weights": w / w.max(), "load_mw": load, "gen_mw": pg, "injection_mw": pg - load}
