# SalinityEye: 3D-printable parts

Arduino Uno and EZO-EC box with probe holder. Keep the box away from splashes. The holder keeps the K 1.0 probe at a fixed depth in the sample cup.

**Status:** CAD available: drafted in OpenSCAD and rendered to STL. Not sliced, printed or fit-checked.

Source: `salinityeye.scad` (OpenSCAD 2021.01 or later). Board and sensor sizes are nominal: measure yours and edit the source before printing.

| File | Size X × Y × Z (mm) | Solid volume, before (cm³) | Revision 3 (cm³) | Saved |
|---|---|---|---|---|
| `stl/box-base.stl` | 121.8 × 86.8 × 32.4 | 50.9 | 48.3 | 5% |
| `stl/box-lid.stl` | 121.8 × 86.8 × 5.35 | 22.0 | 21.8 | 1% |
| `stl/probe-holder.stl` | 96 × 30 × 22 | 20.5 | 16.2 | 21% |
| **All** | | 93.3 | 86.3 | 7% |

**Revision 3 (2026-12-18):** uses the shared library revision 3 (`oasis_lib.scad`: soft box edges, a 0.6 mm bed chamfer, lid posts blended into the wall). Under each lid post the base is cut back at 45° so the post is carried on a sloped web instead of running to the bed. The probe holder has a rounded plate with two 3 mm-deep pockets in its top, a ring round the DS18B20 hole, full thickness over both rim notches, and a tapered probe boss with gussets. The box and lid are 2.4 mm thin-walled, so they save little. Every screw hole and depth, gland hole, board post, rail, the locating lip, the 16.4 mm probe bore, its 22 mm height and the rim notches are unchanged (checked by `parts_check.json` with `tools/parts_check/parts_check.py` from the website repo). Volumes are solid volumes; actual filament depends on infill.

## Printing

- Stage 1, bench and demo: PLA+, indoors only. It softens at about 55–60 °C: never outdoors or in a barn, and never left in a parked vehicle or closed trunk in a warm climate.
- Stage 2, field trial, once the geometry is settled: ASA for sun and barns, or PETG for shade. Set `material_profile` to `ASA_FIELD` or `PETG_FIELD` and export again; the STL files are `PLA_BENCH`.
- Guide: https://oasisagritech.org/designs/print-guide/

3D view: https://oasisagritech.org/designs/salinityeye/

Licence: CERN-OHL-P-2.0 (hardware).
