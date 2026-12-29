"""Score a SalinityEye check against the one test rule (bench_protocol.md, "The test rule").

Three fresh portions of a standard. In each portion, ten SalinityEye readings (logger --count 10)
and ten reference-meter readings. A portion passes when the mean of its ten SalinityEye readings
is within 5% of the mean of the reference meter's ten readings, and the two temperatures agree
within 1 °C. The check passes when all three portions pass.

    python3 kit_check.py p1.csv p2.csv p3.csv --reference 1405 1411 1409 --reference-temp 24.9 25.0 25.1

--reference takes, per portion and in file order, the mean of the reference meter's ten readings
in µS/cm at 25 °C. Without a reference meter use --standard 2764 (the bottle's value): the result is printed but is a
standard-only check and does not count as a pass under the rule.
"""
import argparse
import csv
import sys
from pathlib import Path

PORTIONS = 3
REPEATS = 10
PORTION_LIMIT = 5.0  # % of the reference, the same figure as paper/analysis.py
TEMP_LIMIT = 1.0  # °C between SalinityEye's DS18B20 and the reference meter


def load(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if any(r["source"] != "device" for r in rows):
        raise ValueError(f"{path}: has rows that are not from the device (demo or synthetic data cannot pass a check)")
    if len(rows) != REPEATS:
        raise ValueError(f"{path}: has {len(rows)} readings; the rule needs exactly {REPEATS} (logger --count {REPEATS})")
    ec = sum(float(r["EC25_uS_cm"]) for r in rows) / REPEATS
    temp = sum(float(r["temperature_C"]) for r in rows) / REPEATS
    return ec, temp


def score(portions, reference, reference_temp=None):
    """portions: [(mean EC, mean temp)]; reference: [mean EC] per portion. Returns (lines, passed)."""
    lines, passed = [], True
    for i, ((ec, temp), ref) in enumerate(zip(portions, reference), 1):
        err = 100 * abs(ec - ref) / ref
        ok = err <= PORTION_LIMIT
        text = f"portion {i}: SalinityEye {ec:.0f} µS/cm, reference {ref:.0f} µS/cm, {err:.1f}% (limit {PORTION_LIMIT}%)"
        if reference_temp is not None:
            dt = abs(temp - reference_temp[i - 1])
            ok = ok and dt <= TEMP_LIMIT
            text += f", temperature difference {dt:.1f} °C (limit {TEMP_LIMIT} °C)"
        lines.append(text + (" - pass" if ok else " - FAIL"))
        passed = passed and ok
    return lines, passed


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv", nargs=PORTIONS, help="one logger CSV per fresh portion")
    ref = p.add_mutually_exclusive_group(required=True)
    ref.add_argument("--reference", nargs=PORTIONS, type=float, metavar="uS_CM", help="reference meter mean per portion")
    ref.add_argument("--standard", type=float, metavar="uS_CM", help="certified value, when no reference meter is available")
    p.add_argument("--reference-temp", nargs=PORTIONS, type=float, metavar="C", help="reference meter temperature per portion")
    args = p.parse_args(argv)
    try:
        portions = [load(c) for c in args.csv]
    except (ValueError, KeyError, OSError) as exc:
        p.error(str(exc))
    reference = args.reference or [args.standard] * PORTIONS
    lines, passed = score(portions, reference, args.reference_temp if args.reference else None)
    print("\n".join(lines))
    if args.standard is not None:
        print("Standard-only check: compared with the certified value, not a reference meter. "
              "It does not count as a pass under the test rule.")
        return 0 if passed else 1
    if args.reference_temp is None:
        print("No --reference-temp given: the temperature part of the rule was not checked, so this is not a full pass.")
        return 0 if passed else 1
    print("PASS: all three portions within the rule." if passed else "FAIL: record the failure, correct the cause and repeat the whole check.")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
