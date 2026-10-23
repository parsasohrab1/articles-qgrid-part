import numpy as np
import pytest

from qgrid import compare, expectation, load_edge_list, load_matpower_case, normalised_quality, objective_vector, resources, run_qaoa_full

RING = (5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)], np.ones(5))


def test_matpower_case14_has_loads_and_generation():
    c = load_matpower_case("data/case14.m")
    assert c["n"] == 14 and len(c["edges"]) == 20 and abs(c["load_mw"].sum() - 259.0) < 1e-6 and c["gen_mw"].sum() > 200


def test_edge_list_loader_and_validation(tmp_path):
    p = tmp_path / "e.csv"
    p.write_text("source,target,weight\nA,B,2\nB,C,4\nC,A,1\n")
    n, e, w = load_edge_list(p)
    assert n == 3 and len(e) == 3 and w.max() == 1.0
    bad = tmp_path / "b.csv"
    bad.write_text("source,target,weight\nA,B,-1\n")
    with pytest.raises(ValueError):
        load_edge_list(bad)


def test_objectives_and_quality_normalisation():
    n, e, w = RING
    mc = objective_vector("maxcut", n, e, w)
    assert mc.max() == 4.0 and normalised_quality(4.0, mc) == 1.0 and normalised_quality(float(mc.min()), mc) == 0.0
    inj = np.array([1.0, -1.0, 1.0, -1.0, 0.0])
    mb = objective_vector("mincut_bal", n, e, w, inj)
    assert mb.max() <= 0.0 and mb.shape == mc.shape


def test_qaoa_p0_equals_mean_and_resources():
    n, e, w = RING
    obj = objective_vector("maxcut", n, e, w)
    assert abs(expectation(np.array([0.0, 0.0]), n, obj, 1) - obj.mean()) < 1e-9
    r = resources(14, 20, 3)
    assert r["two_qubit_gates_cnot"] == 120 and r["qubits"] == 14


def test_compare_table_on_ring_and_perf():
    n, e, w = RING
    rows = compare(n, e, w, "maxcut", depths=(1, 2), restarts=2)
    q = {r["method"]: r["quality"] for r in rows}
    assert q["optimum_bruteforce"] == 1.0 and 0.0 <= q["qaoa_p1_expectation"] <= 1.0 and q["qaoa_p2_expectation"] >= q["qaoa_p1_expectation"] - 0.05
    assert q["qaoa_p1_most_probable+repair"] >= q["qaoa_p1_most_probable"] - 1e-9
