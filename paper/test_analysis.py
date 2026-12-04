"""Tests for paper/analysis.py. Synthetic rows are generated here only, never written to paper/results."""
import csv
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

import analysis  # noqa: E402

COLS = ["timestamp", "sample", "standard_ms_cm", "reference_ms_cm", "device_ms_cm", "temp_c", "fill", "repeat"]
STANDARDS = [1.413, 2.76, 5.0, 12.88, 18.0]


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        w.writerows(rows)
    return path


def matrix(offset=0.0):
    rows = []
    for s in STANDARDS:
        for t in (15, 20, 25, 30, 35):
            for fill in (1, 2, 3):
                for rep in range(1, 4):
                    rows.append(["2026-12-05T10:00:00Z", f"std-{s}", s, s, s + offset, t, fill, rep])
    return rows


def test_perfect_line(tmp_path):
    r = analysis.analyze(write(tmp_path / "a.csv", matrix()))
    assert r["n"] == 225 and r["r2"] == pytest.approx(1.0) and r["rmse"] == pytest.approx(0.0, abs=1e-12)
    assert r["slope"] == pytest.approx(1.0) and r["intercept"] == pytest.approx(0.0, abs=1e-9)
    assert r["mape"] == pytest.approx(0.0, abs=1e-12) and r["bad_rows"] == []


def test_known_offset(tmp_path):
    r = analysis.analyze(write(tmp_path / "a.csv", matrix(offset=0.1)))
    assert r["rmse"] == pytest.approx(0.1) and r["intercept"] == pytest.approx(0.1)
    expected = 100 * sum(0.1 / s for s in STANDARDS) / len(STANDARDS)
    assert r["mape"] == pytest.approx(expected)
    assert set(r["temp_comp_error_by_temp"]) == {"15", "20", "25", "30", "35"}
    assert r["cv_by_standard"]["1.413"] == pytest.approx(0.0, abs=1e-12)


def test_drift_per_day(tmp_path):
    rows = matrix() + [[f"2026-12-0{d + 1}T08:00:00Z", "drift-1.413", 1.413, 1.413, 1.413 * (1 + 0.01 * d), 25, 1, 1]
                       for d in range(7)]
    r = analysis.analyze(write(tmp_path / "a.csv", rows))
    assert r["drift_per_day"]["1.413"] == pytest.approx(1.0)  # percent per day
    assert r["n"] == 225  # drift rows are not part of the accuracy matrix


def test_bad_rows_reported(tmp_path):
    rows = matrix() + [["2026-12-05T10:00:00Z", "std-5.0", 5.0, "", 5.0, 25, 1, 9],
                       ["2026-12-05T10:00:00Z", "std-5.0", 5.0, 5.0, "nan", 25, 1, 9],
                       ["2026-12-05T10:00:00Z", "std-5.0", 5.0, 5.0, -1, 25, 1, 9]]
    r = analysis.analyze(write(tmp_path / "a.csv", rows))
    assert r["n"] == 225 and [b["line"] for b in r["bad_rows"]] == [227, 228, 229]
    assert all(b["reason"] for b in r["bad_rows"])


def test_refuses_synthetic(tmp_path):
    for sample in ("bench-demo", "synthetic-1"):
        rows = matrix() + [["2026-12-05T10:00:00Z", sample, 1.413, 1.413, 1.413, 25, 1, 1]]
        with pytest.raises(ValueError, match="synthetic"):
            analysis.analyze(write(tmp_path / "a.csv", rows))


def test_missing_column_fails(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text("timestamp,sample\n2026-12-05T10:00:00Z,std-1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="column"):
        analysis.analyze(path)


def test_fill_replaces_placeholder_once(tmp_path):
    ms = tmp_path / "manuscript.md"
    ms.write_text("# Paper\n\n## Validation\n\n{{RESULTS}}\n\nEnd {{DOI}}\n", encoding="utf-8")
    r = analysis.analyze(write(tmp_path / "a.csv", matrix(offset=0.1)))
    analysis.fill_manuscript(r, ms)
    text = ms.read_text(encoding="utf-8")
    assert "{{RESULTS}}" not in text and text.count("Mean absolute percentage error") == 1
    assert "{{DOI}}" in text
    with pytest.raises(ValueError):
        analysis.fill_manuscript(r, ms)
    assert not any(math.isnan(v) for v in (r["r2"], r["rmse"]))


def test_real_manuscript_has_one_results_placeholder():
    text = (Path(__file__).parent / "manuscript.md").read_text(encoding="utf-8")
    assert text.count(analysis.PLACEHOLDER) == 1


def test_worst_portion_and_pass_criteria(tmp_path):
    good = analysis.analyze(write(tmp_path / "g.csv", matrix()))
    assert good["max_portion_error"] == pytest.approx(0.0, abs=1e-12)
    assert good["passes"] == {"mape_le_2_5": True, "every_portion_le_5": True}
    rows = matrix()
    for row in rows:  # one portion (1.413 mS/cm, 25 °C, fill 2) reads 6% high
        if row[2] == 1.413 and row[5] == 25 and row[6] == 2:
            row[4] = 1.413 * 1.06
    bad = analysis.analyze(write(tmp_path / "b.csv", rows))
    assert bad["max_portion_error"] == pytest.approx(6.0)
    assert bad["passes"] == {"mape_le_2_5": True, "every_portion_le_5": False}
