import argparse
import pathlib

from . import experiment


def main(argv=None):
    ap = argparse.ArgumentParser(prog="qgridpart")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="compare QAOA (p = 1..3) with greedy and spectral partitioning")
    r.add_argument("--max-nodes", type=int, default=14, help="14 includes the IEEE 14-bus case (14 qubits)")
    r.add_argument("--restarts", type=int, default=4)
    r.add_argument("--depths", type=int, nargs="+", default=[1, 2, 3])
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--out", default="results")
    a = ap.parse_args(argv)
    d = experiment.run(a.max_nodes, a.restarts, a.seed, tuple(a.depths))
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    d.to_csv(out / "summary.csv", index=False)
    print(d[["case", "kind", "method", "ratio", "ratio_kind", "imbalance_mw", "qubits", "depth", "evals"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
