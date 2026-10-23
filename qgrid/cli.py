"""python -m qgrid compare --edges edges.csv [--objective maxcut] --out results/x.csv   |   python -m qgrid compare --matpower data/case14.m --objective mincut_bal"""

import argparse

from .compare import compare, write_csv
from .graph import load_edge_list, load_matpower_case


def main(argv=None):
    ap = argparse.ArgumentParser(prog="qgrid")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("compare")
    g = c.add_mutually_exclusive_group(required=True)
    g.add_argument("--edges")
    g.add_argument("--matpower")
    c.add_argument("--objective", default="maxcut", choices=["maxcut", "mincut_bal"])
    c.add_argument("--lam", type=float, default=1.0)
    c.add_argument("--out", default="results/compare.csv")
    a = ap.parse_args(argv)
    injection = None
    if a.edges:
        n, edges, w = load_edge_list(a.edges)
    else:
        case = load_matpower_case(a.matpower)
        n, edges, w, injection = case["n"], case["edges"], case["weights"], case["injection_mw"]
    rows = compare(n, edges, w, a.objective, injection, a.lam)
    write_csv(rows, a.out)
    for r in rows:
        print(f"{r['method']:34s} quality={r['quality']:.3f}")


if __name__ == "__main__":
    main()
