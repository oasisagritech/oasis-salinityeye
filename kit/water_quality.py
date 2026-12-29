"""Turn SalinityEye conductivity readings, and optional lab results, into irrigation and pond terms.

    python3 kit/water_quality.py --csv P1-M02.csv
    python3 kit/water_quality.py --csv P1-M02.csv --lab lab-results.json

This tool only reads files; it does not change the logger or its CSV, so the bench test and its
rule are unaffected. It reports:

- the FAO salinity restriction class for irrigation water (Ayers and Westcot 1985, FAO Irrigation
  and Drainage Paper 29, Table 1): ECw below 0.7 dS/m none, 0.7-3.0 slight to moderate, above 3.0
  severe;
- an approximate TDS (FAO 29: TDS in mg/L is about 640 x ECw in dS/m, for ECw below 5 dS/m);
- practical salinity in ppt (PSS-78), the figure fish-pond calculations need (AmmoniaEye);
- with a lab file: SAR, the infiltration class from SAR and ECw together, and the sodium, chloride,
  boron and pH checks from the same FAO table. Conductivity alone cannot see sodium or boron.

The classes apply to irrigation water. A 1:5 soil extract is not irrigation water; the tool says
so and gives only the salinity figures for it.
"""
import argparse
import csv
import json
import math
import statistics
import sys
from pathlib import Path

NONE, SLIGHT, SEVERE = "none", "slight to moderate", "severe"

# FAO 29 Table 1, infiltration: (SAR upper bound, ECw above which none, ECw below which severe)
_INFILTRATION = ((3, 0.7, 0.2), (6, 1.2, 0.3), (12, 1.9, 0.5), (20, 2.9, 1.3), (40, 5.0, 2.9))

_A = (0.0080, -0.1692, 25.3851, 14.0941, -7.0261, 2.7081)
_B = (0.0005, -0.0056, -0.0066, -0.0375, 0.0636, -0.0144)


def _check(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be a number of 0 or more, got {value!r}")


def salinity_class(ec25_us_cm):
    """FAO 29 restriction class for irrigation water from EC at 25 C in uS/cm."""
    _check(ec25_us_cm, "EC")
    ds_m = ec25_us_cm / 1000.0
    return NONE if ds_m < 0.7 else SLIGHT if ds_m <= 3.0 else SEVERE


def tds_estimate_mg_l(ec25_us_cm):
    """Approximate TDS in mg/L (FAO 29: 640 x ECw in dS/m, only for ECw below 5 dS/m)."""
    _check(ec25_us_cm, "EC")
    if ec25_us_cm >= 5000:
        return None
    return 0.64 * ec25_us_cm


def salinity_ppt(ec25_us_cm):
    """Practical salinity (PSS-78) from EC already corrected to 25 C. Approximate below 2 ppt."""
    _check(ec25_us_cm, "EC")
    if ec25_us_cm == 0:
        return 0.0
    t = 25.0
    rt = 0.6766097 + 2.00564e-2 * t + 1.104259e-4 * t ** 2 - 6.9698e-7 * t ** 3 + 1.0031e-9 * t ** 4
    sr = math.sqrt(ec25_us_cm / (42914.0 * rt))
    dt = t - 15.0
    s = sum(a * sr ** i for i, a in enumerate(_A)) + dt / (1 + 0.0162 * dt) * sum(b * sr ** i for i, b in enumerate(_B))
    return max(s, 0.0)


def sar(na_meq_l, ca_meq_l, mg_meq_l):
    """Sodium adsorption ratio from lab sodium, calcium and magnesium in meq/L."""
    for v, n in ((na_meq_l, "sodium"), (ca_meq_l, "calcium"), (mg_meq_l, "magnesium")):
        _check(v, n)
    if ca_meq_l + mg_meq_l == 0:
        raise ValueError("calcium plus magnesium must be above zero")
    return na_meq_l / math.sqrt((ca_meq_l + mg_meq_l) / 2.0)


def infiltration_class(sar_value, ec25_us_cm):
    """FAO 29 infiltration class: low-salt water with high SAR seals the soil surface."""
    _check(sar_value, "SAR")
    _check(ec25_us_cm, "EC")
    if sar_value > 40:
        raise ValueError("SAR above 40 is outside the FAO table")
    ds_m = ec25_us_cm / 1000.0
    for top, ok_above, severe_below in _INFILTRATION:
        if sar_value <= top:
            return NONE if ds_m > ok_above else SEVERE if ds_m < severe_below else SLIGHT


def ion_checks(lab, ec25_us_cm):
    """Classes for each lab value present: sar_surface, infiltration, chloride_surface, boron, ph."""
    out = {}
    s = None
    if all(k in lab for k in ("na_meq_l", "ca_meq_l", "mg_meq_l")):
        s = sar(lab["na_meq_l"], lab["ca_meq_l"], lab["mg_meq_l"])
        out["sar"] = round(s, 2)
        out["sodium_surface_irrigation"] = NONE if s < 3 else SLIGHT if s <= 9 else SEVERE
        out["infiltration"] = infiltration_class(min(s, 40), ec25_us_cm)
        if s > 40:
            out["sar_note"] = "SAR is above 40, beyond the FAO 29 table: shown as the highest band; ask a soil specialist"
    if "chloride_meq_l" in lab:
        c = lab["chloride_meq_l"]
        _check(c, "chloride")
        out["chloride_surface_irrigation"] = NONE if c < 4 else SLIGHT if c <= 10 else SEVERE
    if "boron_mg_l" in lab:
        b = lab["boron_mg_l"]
        _check(b, "boron")
        out["boron"] = NONE if b < 0.7 else SLIGHT if b <= 3.0 else SEVERE
    if "ph" in lab:
        p = lab["ph"]
        _check(p, "pH")
        out["ph"] = "normal (6.5-8.4)" if 6.5 <= p <= 8.4 else "outside the normal range 6.5-8.4"
    return out


def read_ec(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("no readings in the CSV")
    ecs = [float(r["EC25_uS_cm"]) for r in rows]
    mode = rows[0].get("mode") or None
    return statistics.median(ecs), len(ecs), mode


def report(ec25, n=None, mode=None, lab=None):
    lines = [f"Median EC at 25 C: {ec25:.0f} uS/cm ({ec25 / 1000:.2f} dS/m)" + (f" from {n} readings" if n else ""),
             f"Practical salinity: {salinity_ppt(ec25):.2f} ppt"]
    tds = tds_estimate_mg_l(ec25)
    if tds is not None:
        lines.append(f"Approximate TDS: {tds:.0f} mg/L")
    if mode == "soil_extract_1_5":
        lines.append("This is a 1:5 soil extract, so the irrigation water classes do not apply.")
        return lines
    lines.append(f"FAO irrigation salinity restriction: {salinity_class(ec25)}")
    if lab:
        for k, v in ion_checks(lab, ec25).items():
            lines.append(f"{k.replace('_', ' ')}: {v}")
    else:
        lines.append("No lab file: sodium (SAR), chloride and boron are unknown. EC alone cannot show them.")
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--csv", type=Path, help="A SalinityEye logger CSV")
    src.add_argument("--ec", type=float, help="One EC value at 25 C in uS/cm")
    ap.add_argument("--lab", type=Path, help="Lab results JSON (see example-lab.json)")
    a = ap.parse_args(argv)
    lab = json.loads(a.lab.read_text(encoding="utf-8")) if a.lab else None
    if a.csv:
        ec, n, mode = read_ec(a.csv)
    else:
        ec, n, mode = a.ec, None, None
    for line in report(ec, n, mode, lab):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
