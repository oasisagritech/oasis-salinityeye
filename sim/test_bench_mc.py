"""Checks that the bench Monte Carlo scores runs the way paper/analysis.py would."""
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "paper"))
import analysis  # noqa: E402
import bench_mc  # noqa: E402


def run(err, runs=200, seed=1):
    return bench_mc.simulate(err, runs, np.random.default_rng(seed))


def test_uses_the_criteria_fixed_before_any_data():
    assert (bench_mc.MAPE_LIMIT, bench_mc.PORTION_LIMIT) == (analysis.MAPE_LIMIT, analysis.PORTION_LIMIT) == (2.5, 5.0)


def test_perfect_parts_always_pass():
    r = run(bench_mc.Errors())
    assert r["p_pass_one_assembly"] == 1.0 and r["mape_median"] == 0.0


def test_half_degree_probe_offset_is_about_one_percent():
    r = run(bench_mc.Errors(ds18b20_u=0.5))  # uniform ±0.5 °C: mean |offset| 0.25 °C
    assert r["mape_median"] == pytest.approx(0.019 * 0.25 * 100, rel=0.25)


def test_fixed_three_percent_gain_fails_mape():
    r = run(bench_mc.Errors(fixed_gain=0.03))
    assert r["p_mape_ok"] == 0.0 and r["p_portions_ok"] == 1.0


def test_calibration_points_have_no_linearity_error():
    # The kit is calibrated at 1.413 and 12.88 mS/cm, so the linearity term must vanish there.
    distance = np.min(np.abs(np.log10(bench_mc.STANDARDS[:, None] / bench_mc.CAL_POINTS[None, :])), axis=1)
    for point in (1.413, 12.88):
        assert distance[list(bench_mc.STANDARDS).index(point)] == 0.0


def test_seeded_runs_repeat():
    err = bench_mc.SCENARIOS["datasheet worst case"]
    assert run(err, seed=7) == run(err, seed=7)


def test_report_is_kept_out_of_paper_results(tmp_path):
    out = tmp_path / "mc.json"
    report = bench_mc.main(["--runs", "100", "--output", str(out)])
    assert out.exists() and "Not measured data" in report["note"]
    assert "paper" not in str(bench_mc.HERE / "results")
