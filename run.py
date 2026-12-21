#!/usr/bin/env python3
"""Reproduce maturity-level-5 results and figures for the QGrid-Part benchmark."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from qgridpart import classical, experiment, grid, problem


def exhaustive_maxcut_ratio(n: int, edges, kind: str = "maxcut") -> float:
    f = problem.objective(n, edges, kind)
    opt = float(f.max())
    lo = float(f.min())
    return opt, lo


def build_results(restarts: int = 10, seed: int = 0) -> dict:
    df = experiment.run(max_nodes=14, restarts=restarts, seed=seed)
    n, edges, p = grid.ieee14()
    opt, lo = exhaustive_maxcut_ratio(n, edges, "maxcut")
    ieee = df[(df["case"] == "IEEE-14") & (df["kind"] == "maxcut")].copy()
    rows = ieee.to_dict(orient="records")
    greedy = next(r for r in rows if r["method"] == "greedy")
    assert abs(greedy["ratio"] - 1.0) < 1e-6, "greedy must match exhaustive optimum on IEEE-14 MaxCut"
    q = {r["method"]: r for r in rows if r["method"].startswith("qaoa_p") and "+repair" not in r["method"]}
    out = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "seed": seed,
        "restarts": restarts,
        "public_case": {
            "name": "IEEE 14-bus test case",
            "n_buses": 14,
            "n_lines": len(edges),
            "source": "https://labs.ece.uw.edu/pstca/pdfs/IEEE14bus.pdf",
        },
        "ieee14_maxcut": {
            "objective_optimum": opt,
            "objective_min": lo,
            "greedy_partition_ratio": greedy["ratio"],
            "greedy_imbalance_mw": greedy["imbalance_mw"],
            "spectral_partition_ratio": next(r["ratio"] for r in rows if r["method"] == "spectral"),
            "qaoa_expectation_ratio_by_depth": {int(q[f"qaoa_p{p}"]["p"]): q[f"qaoa_p{p}"]["ratio"] for p in (1, 2, 3)},
            "qaoa_prob_optimum_by_depth": {int(q[f"qaoa_p{p}"]["p"]): q[f"qaoa_p{p}"]["p_optimum"] for p in (1, 2, 3)},
            "qaoa_repair_partition_ratio": {
                int(r["p"]): r["ratio"] for r in rows if r["method"].endswith("+repair")
            },
            "resource_qubits": 14,
            "circuit_depth_upper_bound_p3": int(q["qaoa_p3"]["depth"]),
        },
        "ieee14_mincut_balanced": {
            r["method"]: {"ratio": r["ratio"], "ratio_kind": r["ratio_kind"], "imbalance_mw": r["imbalance_mw"]}
            for r in df[(df["case"] == "IEEE-14") & (df["kind"] == "mincut_balanced")].to_dict(orient="records")
        },
        "synthetic8_maxcut_greedy_ratio": float(
            df[(df["case"] == "synthetic-8") & (df["method"] == "greedy") & (df["kind"] == "maxcut")]["ratio"].iloc[0]
        ),
        "full_table": df.round(6).to_dict(orient="records"),
    }
    return out


def write_figures(results: dict, fig_dir: Path) -> None:
    fig_dir.mkdir(parents=True, exist_ok=True)
    m = results["ieee14_maxcut"]
    methods = ["spectral", "qaoa p=1", "qaoa p=2", "qaoa p=3", "greedy"]
    vals = [
        m["spectral_partition_ratio"],
        m["qaoa_expectation_ratio_by_depth"][1],
        m["qaoa_expectation_ratio_by_depth"][2],
        m["qaoa_expectation_ratio_by_depth"][3],
        m["greedy_partition_ratio"],
    ]
    fig, ax = plt.subplots(figsize=(6, 3.5))
    bars = ax.bar(methods, vals, color=["#4c72b0", "#55a868", "#55a868", "#55a868", "#c44e52"])
    ax.set_ylabel("Normalised MaxCut ratio (IEEE 14-bus)")
    ax.set_ylim(0, 1.05)
    ax.axhline(1.0, color="gray", linestyle="--", linewidth=0.8, label="exhaustive optimum (greedy)")
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.3f}", ha="center", va="bottom", fontsize=8)
    ax.set_title("QAOA expectation vs classical partitions (exact simulation)")
    fig.tight_layout()
    fig.savefig(fig_dir / "fig1_ieee14_maxcut_ratios.png", dpi=150)
    plt.close(fig)


def main() -> None:
    root = Path(__file__).resolve().parent
    out_json = root / "results.json"
    fig_dir = root / "figures"
    results = build_results()
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    write_figures(results, fig_dir)
    print(f"Wrote {out_json} ({out_json.stat().st_size} bytes)")
    print(f"Figures in {fig_dir}")


if __name__ == "__main__":
    main()