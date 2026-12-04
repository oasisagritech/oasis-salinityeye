"""Analyse a SalinityEye bench CSV and, with --fill, write the results into paper/manuscript.md.

    python paper/analysis.py bench.csv          # writes paper/results/summary.json and figures
    python paper/analysis.py bench.csv --fill   # also replaces {{RESULTS}} in the manuscript

The CSV must come from the bench protocol (paper/bench_protocol.md). All conductivities are in mS/cm,
compensated to 25 °C. Rows whose sample starts with "drift-" are the 7-day drift check; every other row
is part of the accuracy matrix. Error is always the device reading against the reference meter reading
of the same portion. Synthetic or demo rows are refused: this script only reports measured data.
"""
import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
COLUMNS = ("timestamp", "sample", "standard_ms_cm", "reference_ms_cm", "device_ms_cm", "temp_c", "fill", "repeat")
NUMERIC = ("standard_ms_cm", "reference_ms_cm", "device_ms_cm", "temp_c")
SYNTHETIC_PREFIXES = ("bench-demo", "synthetic")
PLACEHOLDER = "{{RESULTS}}"
# Acceptance (decided 2026-12-04): bench MAPE <= 2.5% AND every portion within 5% of the reference.
MAPE_LIMIT = 2.5
PORTION_LIMIT = 5.0


def _key(value: float) -> str:
    return f"{value:g}"


def _parse(row: dict) -> dict:
    out = dict(row)
    for col in NUMERIC:
        text = (row.get(col) or "").strip()
        if not text:
            raise ValueError(f"{col} is empty")
        value = float(text)
        if not math.isfinite(value):
            raise ValueError(f"{col} is not a finite number")
        if col != "temp_c" and value <= 0:
            raise ValueError(f"{col} must be positive")
        out[col] = value
    out["timestamp"] = datetime.fromisoformat(row["timestamp"].strip().replace("Z", "+00:00"))
    return out


def _mape(device, reference) -> float:
    return float(np.mean(np.abs(device - reference) / reference) * 100)


def analyze(csv_path) -> dict:
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"missing column(s): {', '.join(missing)}")
        raw = list(reader)

    for row in raw:
        if (row.get("sample") or "").strip().lower().startswith(SYNTHETIC_PREFIXES):
            raise ValueError(f"refusing synthetic or demo sample {row['sample']!r}: report measured data only")

    rows, bad_rows = [], []
    for line, row in enumerate(raw, start=2):  # line 1 is the header
        try:
            rows.append(_parse(row))
        except (ValueError, TypeError) as exc:
            bad_rows.append({"line": line, "reason": str(exc)})

    bench = [r for r in rows if not r["sample"].startswith("drift-")]
    drift = [r for r in rows if r["sample"].startswith("drift-")]
    if len(bench) < 2:
        raise ValueError("need at least two valid accuracy rows")

    ref = np.array([r["reference_ms_cm"] for r in bench])
    dev = np.array([r["device_ms_cm"] for r in bench])
    slope, intercept = np.polyfit(ref, dev, 1)
    fitted = slope * ref + intercept
    ss_tot = float(np.sum((dev - dev.mean()) ** 2))
    r2 = 1.0 - float(np.sum((dev - fitted) ** 2)) / ss_tot if ss_tot > 0 else 1.0

    by_temp = defaultdict(list)
    for r in bench:
        by_temp[_key(round(r["temp_c"]))].append(r)
    temp_err = {t: _mape(np.array([r["device_ms_cm"] for r in rs]), np.array([r["reference_ms_cm"] for r in rs]))
                for t, rs in sorted(by_temp.items(), key=lambda kv: float(kv[0]))}

    groups = defaultdict(list)  # repeat readings of one fill at one temperature
    for r in bench:
        groups[(r["standard_ms_cm"], round(r["temp_c"]), r["fill"])].append(r["device_ms_cm"])
    cv_parts = defaultdict(list)
    for (std, _, _), values in groups.items():
        if len(values) > 1:
            v = np.array(values)
            cv_parts[_key(std)].append(float(np.std(v, ddof=1) / np.mean(v) * 100))
    portions = defaultdict(lambda: ([], []))  # one fresh fill at one temperature
    for r in bench:
        dev_list, ref_list = portions[(r["standard_ms_cm"], round(r["temp_c"]), r["fill"])]
        dev_list.append(r["device_ms_cm"])
        ref_list.append(r["reference_ms_cm"])
    max_portion = max(abs(np.mean(d) - np.mean(f)) / np.mean(f) * 100 for d, f in portions.values())
    cv = {s: float(np.mean(parts)) for s, parts in sorted(cv_parts.items(), key=lambda kv: float(kv[0]))}

    drift_by_std = defaultdict(list)
    for r in drift:
        drift_by_std[r["standard_ms_cm"]].append(r)
    drift_per_day = {}
    for std, rs in sorted(drift_by_std.items()):
        t0 = min(r["timestamp"] for r in rs)
        days = np.array([(r["timestamp"] - t0).total_seconds() / 86400 for r in rs])
        pct = np.array([(r["device_ms_cm"] - r["reference_ms_cm"]) / r["reference_ms_cm"] * 100 for r in rs])
        if len(set(days)) > 1:
            drift_per_day[_key(std)] = float(np.polyfit(days, pct, 1)[0])

    return {
        "n": len(bench),
        "r2": r2,
        "slope": float(slope),
        "intercept": float(intercept),
        "rmse": float(np.sqrt(np.mean((dev - ref) ** 2))),
        "mape": _mape(dev, ref),
        "max_portion_error": float(max_portion),
        "passes": {"mape_le_2_5": bool(_mape(dev, ref) <= MAPE_LIMIT),
                   "every_portion_le_5": bool(max_portion <= PORTION_LIMIT)},
        "temp_comp_error_by_temp": temp_err,
        "cv_by_standard": cv,
        "drift_per_day": drift_per_day,
        "bad_rows": bad_rows,
    }


def results_markdown(results: dict) -> str:
    lines = [
        f"Across {results['n']} bench readings, device conductivity against the reference meter gave "
        f"slope {results['slope']:.4f}, intercept {results['intercept']:.4f} mS/cm and R² {results['r2']:.4f}. "
        f"Root mean square error was {results['rmse']:.4f} mS/cm.",
        "",
        f"Mean absolute percentage error (MAPE) was {results['mape']:.2f}% "
        f"(criterion ≤{MAPE_LIMIT}%: {'met' if results['passes']['mape_le_2_5'] else 'not met'}). "
        f"The worst single portion differed from the reference by {results['max_portion_error']:.2f}% "
        f"(criterion ≤{PORTION_LIMIT}% for every portion: "
        f"{'met' if results['passes']['every_portion_le_5'] else 'not met'}).",
        "",
        "| Sample temperature (°C) | MAPE after compensation to 25 °C (%) |",
        "| --- | --- |",
        *[f"| {t} | {e:.2f} |" for t, e in results["temp_comp_error_by_temp"].items()],
        "",
        "| Standard (mS/cm) | Mean repeatability CV (%) |",
        "| --- | --- |",
        *[f"| {s} | {c:.2f} |" for s, c in results["cv_by_standard"].items()],
    ]
    if results["drift_per_day"]:
        lines += ["", "| Drift standard (mS/cm) | Drift (% of reading per day) |", "| --- | --- |",
                  *[f"| {s} | {d:+.3f} |" for s, d in results["drift_per_day"].items()]]
    if results["bad_rows"]:
        lines += ["", f"{len(results['bad_rows'])} rows were excluded as invalid; see results/summary.json."]
    lines += ["", "Figures 2–4 show device against reference, error against temperature, and drift."]
    return "\n".join(lines)


def fill_manuscript(results: dict, manuscript_path) -> None:
    path = Path(manuscript_path)
    text = path.read_text(encoding="utf-8")
    if text.count(PLACEHOLDER) != 1:
        raise ValueError(f"expected exactly one {PLACEHOLDER} in {path}; it may already be filled")
    path.write_text(text.replace(PLACEHOLDER, results_markdown(results)), encoding="utf-8")


def write_figures(csv_path, results: dict, out_dir: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        rows = []
        for row in csv.DictReader(f):
            try:
                rows.append(_parse(row))
            except (ValueError, TypeError):
                pass
    bench = [r for r in rows if not r["sample"].startswith("drift-")]
    out_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(5, 5))
    ref = [r["reference_ms_cm"] for r in bench]
    ax.scatter(ref, [r["device_ms_cm"] for r in bench], s=10)
    lim = [0, max(ref + [r["device_ms_cm"] for r in bench]) * 1.05]
    ax.plot(lim, lim, "k--", lw=1, label="1:1")
    ax.set(xlabel="Reference meter (mS/cm, 25 °C)", ylabel="SalinityEye (mS/cm, 25 °C)", xlim=lim, ylim=lim)
    ax.legend()
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(out_dir / f"device_vs_reference.{ext}", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5, 3.5))
    temps = list(results["temp_comp_error_by_temp"])
    ax.plot([float(t) for t in temps], list(results["temp_comp_error_by_temp"].values()), "o-")
    ax.set(xlabel="Sample temperature (°C)", ylabel="MAPE (%)")
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(out_dir / f"error_vs_temperature.{ext}", dpi=200)
    plt.close(fig)

    drift = [r for r in rows if r["sample"].startswith("drift-")]
    if drift:
        fig, ax = plt.subplots(figsize=(5, 3.5))
        for std in sorted({r["standard_ms_cm"] for r in drift}):
            rs = sorted((r for r in drift if r["standard_ms_cm"] == std), key=lambda r: r["timestamp"])
            t0 = rs[0]["timestamp"]
            ax.plot([(r["timestamp"] - t0).total_seconds() / 86400 for r in rs],
                    [(r["device_ms_cm"] - r["reference_ms_cm"]) / r["reference_ms_cm"] * 100 for r in rs],
                    "o-", label=f"{std:g} mS/cm")
        ax.set(xlabel="Days", ylabel="Error against reference (%)")
        ax.legend()
        fig.tight_layout()
        for ext in ("png", "svg"):
            fig.savefig(out_dir / f"drift.{ext}", dpi=200)
        plt.close(fig)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv")
    parser.add_argument("--fill", action="store_true", help="write the results into paper/manuscript.md")
    args = parser.parse_args(argv)
    results = analyze(args.csv)
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    write_figures(args.csv, results, out / "figures")
    print(results_markdown(results))
    if args.fill:
        fill_manuscript(results, HERE / "manuscript.md")
        print(f"\nFilled {HERE / 'manuscript.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
