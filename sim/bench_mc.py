"""Monte Carlo of paper/bench_protocol.md: could a SalinityEye assembly that meets its parts'
datasheets pass the acceptance criteria fixed on 2026-12-04?

    python sim/bench_mc.py                 # all scenarios, 4000 simulated bench runs each
    python sim/bench_mc.py --runs 20000

The simulated matrix is the protocol's: 5 KCl standards x 5 bath temperatures x 3 fresh
portions x 10 repeats per assembly, scored with the same limits as paper/analysis.py
(MAPE <= 2.5% across the matrix AND every portion within 5% of the reference meter).

Results are predictions from assumed error sizes, not measurements. They go to
sim/results/, never to paper/results/, and must not be reported as bench data.
"""
import argparse
import json
import sys
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "paper"))
from analysis import MAPE_LIMIT, PORTION_LIMIT  # noqa: E402  same criteria as the real analysis

STANDARDS = np.array([1.413, 2.76, 5.0, 12.88, 18.0])  # mS/cm at 25 °C
TEMPS = np.array([15.0, 20.0, 25.0, 30.0, 35.0])        # bath set points, °C
FILLS, REPEATS = 3, 10
CAL_POINTS = np.array([12.88, 80.0])                    # kit two-point calibration, mS/cm
ALPHA = 0.019                                           # ~1.9 %/°C, KCl near 25 °C


@dataclass(frozen=True)
class Errors:
    """Error sizes. 'u' = uniform half-width (a datasheet bound), 's' = normal standard deviation."""
    gain_u: float = 0.0           # EZO calibration gain error per assembly (fraction)
    gain_s: float = 0.0
    fixed_gain: float = 0.0       # a known gain error added to every assembly (for the sweep)
    nonlin_u: float = 0.0         # EZO error per standard, grows with distance from a calibration point
    ds18b20_u: float = 0.0        # DS18B20 offset per assembly (°C)
    ds18b20_s: float = 0.0
    ref_u: float = 0.0            # reference meter error per standard (fraction)
    ref_temp_u: float = 0.0       # reference meter temperature error (°C)
    alpha_mismatch: float = 0.0   # device minus meter compensation coefficient (per °C)
    fill_s: float = 0.0           # device-only per-portion effect: bubbles, probe seating (fraction)
    repeat_s: float = 0.0         # reading-to-reading noise (fraction)


SCENARIOS = {
    "typical parts": Errors(gain_s=0.005, nonlin_u=0.005, ds18b20_s=0.15, ref_u=0.005,
                            ref_temp_u=0.2, fill_s=0.003, repeat_s=0.002),
    "datasheet worst case": Errors(gain_u=0.01, nonlin_u=0.01, ds18b20_u=0.5, ref_u=0.01,
                                   ref_temp_u=0.4, fill_s=0.003, repeat_s=0.002),
    "EZO's whole 2% spec as calibration gain": Errors(gain_u=0.02, ds18b20_u=0.5, ref_u=0.01,
                                                  ref_temp_u=0.4, fill_s=0.003, repeat_s=0.002),
    "worst case, compensation not matched": Errors(gain_u=0.01, nonlin_u=0.01, ds18b20_u=0.5, ref_u=0.01,
                                                   ref_temp_u=0.4, alpha_mismatch=0.001,
                                                   fill_s=0.003, repeat_s=0.002),
}


def simulate(err: Errors, runs: int, rng: np.random.Generator) -> dict:
    """Simulate `runs` independent assemblies through the full matrix; return pass rates and spreads."""
    shape = (runs, len(STANDARDS), len(TEMPS), FILLS, REPEATS)
    n, s, t = runs, len(STANDARDS), len(TEMPS)
    u = lambda half, size: rng.uniform(-half, half, size) if half else np.zeros(size)
    g = lambda sd, size: rng.normal(0, sd, size) if sd else np.zeros(size)

    gain = (err.fixed_gain + u(err.gain_u, n) + g(err.gain_s, n))[:, None, None, None, None]
    distance = np.min(np.abs(np.log10(STANDARDS[:, None] / CAL_POINTS[None, :])), axis=1)
    nonlin = (u(err.nonlin_u, (n, s)) * np.minimum(1.0, distance))[:, :, None, None, None]
    ds = (u(err.ds18b20_u, n) + g(err.ds18b20_s, n))[:, None, None, None, None]
    temp_off = (TEMPS - 25.0)[None, None, :, None, None]
    device = (1 + gain) * (1 + nonlin) * (1 - ALPHA * ds - err.alpha_mismatch * temp_off) \
        * (1 + g(err.fill_s, (n, s, t, FILLS))[..., None]) * (1 + g(err.repeat_s, shape))
    ref_temp = u(err.ref_temp_u, n)[:, None, None, None, None]
    reference = (1 + u(err.ref_u, (n, s))[:, :, None, None, None]) * (1 - ALPHA * ref_temp) \
        * (1 + g(err.repeat_s / 2, shape))

    true = STANDARDS[None, :, None, None, None]
    dev, ref = true * device, true * reference
    mape = np.mean(np.abs(dev - ref) / ref, axis=(1, 2, 3, 4)) * 100
    portion = np.abs(dev.mean(axis=4) - ref.mean(axis=4)) / ref.mean(axis=4) * 100
    worst_portion = portion.max(axis=(1, 2, 3))
    passes = (mape <= MAPE_LIMIT) & (worst_portion <= PORTION_LIMIT)
    p = float(passes.mean())
    return {
        "p_pass_one_assembly": p,
        "p_pass_all_three": p ** 3,
        "p_mape_ok": float((mape <= MAPE_LIMIT).mean()),
        "p_portions_ok": float((worst_portion <= PORTION_LIMIT).mean()),
        "mape_median": float(np.median(mape)),
        "mape_p95": float(np.percentile(mape, 95)),
        "worst_portion_median": float(np.median(worst_portion)),
        "worst_portion_p95": float(np.percentile(worst_portion, 95)),
    }


def contributions(err: Errors, runs: int, seed: int) -> dict:
    """Median MAPE with only one error source switched on, to show which source matters."""
    out = {}
    groups = {
        "EZO-EC gain and linearity": ("gain_u", "gain_s", "nonlin_u"),
        "DS18B20 temperature offset": ("ds18b20_u", "ds18b20_s"),
        "reference meter": ("ref_u", "ref_temp_u"),
        "compensation coefficient mismatch": ("alpha_mismatch",),
        "portion and repeat noise": ("fill_s", "repeat_s"),
    }
    for label, fields in groups.items():
        only = replace(Errors(), **{f: getattr(err, f) for f in fields})
        if any(getattr(only, f) for f in fields):
            out[label] = simulate(only, runs, np.random.default_rng(seed))["mape_median"]
    return out


def gain_sweep(runs: int, seed: int) -> dict:
    """Pass rate when an assembly's EZO gain is off by exactly x%, every other source at worst case."""
    base = replace(SCENARIOS["datasheet worst case"], gain_u=0.0)
    return {f"{pct:.1f}": simulate(replace(base, fixed_gain=pct / 100), runs,
                                   np.random.default_rng(seed))["p_pass_one_assembly"]
            for pct in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0)}


def main(argv=None) -> dict:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--runs", type=int, default=4000)
    parser.add_argument("--seed", type=int, default=20261208)
    parser.add_argument("--output", type=Path, default=HERE / "results" / "bench_mc.json")
    args = parser.parse_args(argv)

    report = {"note": "Predicted from assumed error sizes. Not measured data; do not report as bench results.",
              "criteria": {"mape_limit_pct": MAPE_LIMIT, "portion_limit_pct": PORTION_LIMIT},
              "runs": args.runs, "seed": args.seed, "scenarios": {}}
    for name, err in SCENARIOS.items():
        result = simulate(err, args.runs, np.random.default_rng(args.seed))
        result["median_mape_by_source"] = contributions(err, min(args.runs, 2000), args.seed)
        result["assumptions"] = asdict(err)
        report["scenarios"][name] = result
        print(f"\n{name}")
        print(f"  P(one assembly passes)  {result['p_pass_one_assembly']:6.1%}"
              f"   P(all three pass) {result['p_pass_all_three']:6.1%}")
        print(f"  MAPE median {result['mape_median']:.2f}%  95th pct {result['mape_p95']:.2f}%"
              f"   (limit {MAPE_LIMIT}%)")
        print(f"  worst portion median {result['worst_portion_median']:.2f}%"
              f"  95th pct {result['worst_portion_p95']:.2f}%   (limit {PORTION_LIMIT}%)")
        for label, value in result["median_mape_by_source"].items():
            print(f"    alone: {label:36s} median MAPE {value:.2f}%")
    report["gain_sweep_p_pass"] = gain_sweep(min(args.runs, 2000), args.seed)
    print("\nEZO gain error (all else worst case) -> P(one assembly passes)")
    for pct, p in report["gain_sweep_p_pass"].items():
        print(f"  {pct}%  {p:6.1%}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nwrote {args.output}")
    return report


if __name__ == "__main__":
    main()
