# SalinityEye bench protocol (for the HardwareX validation section)

This protocol produces the only data the manuscript may report. It ships inside the kit download
and in the repository. It extends the kit check in [README.md](README.md) to the calibration matrix proposed on the Oasis Agritech
validation page: three assemblies, five conductivity standards, an independent reference meter.
Nothing in `paper/results/` may come from the logger's `--demo` mode or any generated data;
`analysis.py` refuses samples named `bench-demo…` or `synthetic…`.

## The test rule (one rule for every check)

The kit check, the bench study and the pilots all use this rule. It was fixed on 2026-12-04, before
any data, and written out in one place on 2026-12-17.

- **Three fresh portions** of each standard, each poured into a clean cup and never returned to the bottle.
- **Ten repeat readings** per portion with SalinityEye (`logger.py --count 10`) and ten with the reference meter.
- A portion **passes** when the mean of its ten SalinityEye readings is within **5%** of the mean of the
  reference meter's ten readings.
- The kit check (2,760 µS/cm near 25 °C) passes when all three portions pass and, in each portion, the
  SalinityEye and reference temperatures agree within **1 °C** (this checks the DS18B20; in the bench
  study the water bath holds the temperature). `kit_check.py` scores it.
- The bench study applies the same rule to every portion of the matrix below and also requires a mean
  absolute percentage error of **2.5% or less** across the whole matrix (see Acceptance criteria).

Earlier pages described this rule in halves: the kit guide counted the three portions and the pilot page
counted the ten repeats. Both counts always applied together.

Why these numbers:

1. **Three portions.** A single pour can be spoiled by rinse water left in the cup, carry-over from the
   previous standard or a trapped bubble. With three independent pours, one bad portion shows up against
   two that agree, so a fault in the handling can be told apart from a fault in the instrument. Three is
   the smallest number that allows this, and it keeps the use of certified standard low (about 300 mL
   per check from a 500 mL bottle).
2. **Ten repeats.** One EZO-EC reading carries random noise. The mean of ten has about a third of the
   single-reading noise (1/√10 ≈ 0.32), so the 5% limit judges accuracy, not one noisy reading. The ten
   readings also give the spread (repeatability) reported in the paper. At 2–3 s per reading they take
   under a minute, short enough that the portion's temperature stays steady.
3. **Same counts everywhere.** A kit check is then one cell of the bench matrix, and its result can be
   compared directly with the bench study and with pilot checks.
4. **Without a reference meter** a check against the certified value alone (`kit_check.py --standard`)
   is useful for finding faults, but it does not count as a pass.

## Equipment

- Three SalinityEye assemblies (Atlas EZO-EC with K 1.0 probe, DS18B20, Arduino Uno), each built from
  [BOM.csv](BOM.csv) and calibrated as in the kit README for irrigation water (dry, 1,413 and 12,880 µS/cm).
- Hanna HI98192 reference meter, calibrated per its manual and set to report EC at 25 °C.
- Certified KCl conductivity standards at 1.413, 2.76, 5.0, 12.88 and 18.0 mS/cm (at 25 °C).
  Record lot number and expiry of each bottle.
- Temperature-controlled water bath able to hold 15, 20, 25, 30 and 35 °C (±0.5 °C), sample cups,
  deionised water for rinsing, lint-free tissue.

## Before the run

1. Record for each assembly: probe serial, carrier and firmware version, calibration date and
   standard lots, and the `Cal,?` reply.
2. Let the standards, cups and probes equilibrate in the bath at each set point for at least 15 minutes.
3. Note that 1.413 and 12.88 mS/cm are also the kit's two calibration points. Their errors show the
   calibration fit, not independent accuracy; the manuscript reports them but does not count them as
   independent checks.

## Accuracy and temperature matrix

For every assembly, standard and temperature:

1. Pour a fresh portion of the standard into a clean cup rinsed twice with that standard.
   Never return used solution to the bottle.
2. Immerse the SalinityEye EC probe, its DS18B20 and the reference probe together. Tap away bubbles.
3. Wait for both instruments to be stable (three consecutive SalinityEye readings within 0.5% of each other).
4. Take 10 repeat readings from each instrument, recording them side by side.
5. Discard the portion. Repeat steps 1–4 with two more fresh portions (fills 1, 2 and 3).

That is 5 standards × 5 temperatures × 3 fills × 10 repeats = 750 rows per assembly.

## Low-range check

The 1.413 mS/cm calibration point leaves cleaner water below the calibrated span. For every assembly,
at 25 °C, also read three fresh portions of a certified 84 µS/cm standard (10 repeats each) with
SalinityEye and the reference meter. Save these rows as `low-0.084` in a separate CSV file. Report them
beside the matrix; they are not part of the acceptance criteria.

## Drift check

Leave one assembly's probe installed as it would be at an inlet, rinsed but not recalibrated.
Once a day for 7 days, at 25 °C, read fresh portions of the 1.413 and 12.88 mS/cm standards
(10 repeats each) with SalinityEye and the reference meter. Name these samples `drift-1.413` and
`drift-12.88`.

## Recording

One CSV per assembly, UTF-8, with exactly these columns:

| Column | Meaning |
| --- | --- |
| `timestamp` | UTC time of the reading, ISO 8601 (for example `2026-12-10T09:15:02Z`) |
| `sample` | `std-<standard>` for the matrix (for example `std-2.76`), `drift-<standard>` for the drift check |
| `standard_ms_cm` | Certified value of the standard at 25 °C, mS/cm |
| `reference_ms_cm` | Reference meter reading of the same portion, mS/cm at 25 °C |
| `device_ms_cm` | SalinityEye reading (logger µS/cm ÷ 1000), mS/cm at 25 °C |
| `temp_c` | SalinityEye DS18B20 sample temperature, °C |
| `fill` | 1, 2 or 3: which fresh portion |
| `repeat` | 1–10 |

Keep the original logger CSVs and the reference meter's own log beside the merged file.
Record failed readings as they happened, with a note; do not delete rows.

## Analysis

`analysis.py` is in the repository (https://github.com/oasisagritech/oasis-salinityeye, folder `paper/`),
not in the kit download.

    paper/.venv/Scripts/python paper/analysis.py assembly-A.csv

This writes `paper/results/summary.json` and the three figures. Error is always SalinityEye against
the reference meter for the same portion. Run each assembly separately and report all three.
Only when the results have been reviewed, run with `--fill` to write them into the manuscript.

## Changes to this protocol

- 2026-12-29, before any data: calibration points changed from 12,880 and 80,000 µS/cm to 1,413 and 12,880 µS/cm,
  because irrigation water is mostly below 3,000 µS/cm. The kit check moved from 1,413 to 2,760 µS/cm,
  which is not a calibration point, and the 84 µS/cm low-range check was added. The test rule, the matrix
  and the acceptance criteria are unchanged.

## Acceptance criteria (fixed 2026-12-04, before any data)

The bench passes only if both hold, for each assembly:

1. Mean absolute percentage error across the whole matrix is 2.5% or less (the validation page figure).
2. Every portion, meaning the mean of its 10 repeats, is within 5% of the reference meter's mean for that
   portion (the kit README figure).

`analysis.py` reports both, as `passes` in summary.json and as met / not met in the manuscript text.
The manuscript reports the measured values whether or not they pass.
