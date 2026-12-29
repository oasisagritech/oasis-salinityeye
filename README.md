# SalinityEye

**Prototype (TRL 2)** · bench validation pending. This is the stage shown on [oasisagritech.org](https://oasisagritech.org/products/salinityeye/).

An offline irrigation-water conductivity and temperature instrument for Raspberry Pi 5. It uses an Arduino Uno, Atlas EZO-EC K 1.0 probe and DS18B20 thermometer.

[Build page on Oasis Agritech](https://oasisagritech.org/products/salinityeye/) · [Wiring, calibration and logger instructions](kit/README.md) · [Bench test protocol and test rule](kit/bench_protocol.md) · [Parts list in US dollars](kit/BOM.csv)

Run the synthetic bench example with Python 3:

    python kit/logger.py --demo --sample bench-demo --output demo.csv

Every check uses one test rule: three fresh portions of a standard, ten repeat readings in each, and each portion's mean within 5% of the reference meter. The rule and the reasons for it are in [kit/bench_protocol.md](kit/bench_protocol.md); `kit/kit_check.py` scores a check. The Pi keeps time offline with its RTC battery, and `kit/service/` installs the logger as a service that starts at boot and restarts after a failure.

The firmware and logger are prototypes. Physical probe accuracy, field conditions and host interoperability still require bench measurements.

## Irrigation class and lab results

`kit/water_quality.py` turns a logger CSV into the FAO irrigation salinity class, approximate TDS and salinity in ppt, and, with a lab file, SAR, infiltration, chloride, boron and pH checks. It reads files only, so the bench test is unchanged. [Details](kit/README.md#irrigation-class-salinity-and-lab-results)

## Paired plot trials

Record irrigation water, drainage water or a 1:5 soil extract with the optional trial context. Each trial row carries its plot, paired control, visit, preparation method and amendment lot. [Field protocol](kit/field_protocol.md) · [Example context](kit/example-context.json)

## Open and third-party parts

**Open, made in this project**

| Part | Files | Licence |
| --- | --- | --- |
| Wiring and build instructions, parts list | [kit/README.md](kit/README.md), [kit/BOM.csv](kit/BOM.csv) | CERN-OHL-P-2.0 |
| Enclosure and probe holder | [hardware/3d/](hardware/3d/) | CERN-OHL-P-2.0 |
| Arduino firmware, Raspberry Pi logger, check script and service | [kit/firmware/](kit/firmware/), [kit/logger.py](kit/logger.py), [kit/kit_check.py](kit/kit_check.py), [kit/service/](kit/service/) | MIT |
| Bench test protocol | [kit/bench_protocol.md](kit/bench_protocol.md) | CC BY 4.0 |

**Bought parts**

| Part | Status |
| --- | --- |
| [Arduino Uno Rev3](https://docs.arduino.cc/hardware/uno-rev3/) | Open hardware, published by Arduino under its own licence |
| Atlas Scientific EC-KIT-1.0: EZO-EC circuit, isolated carrier and K 1.0 probe | Third-party, not open source as used here. [Public EZO-EC datasheet](https://files.atlas-scientific.com/EC_EZO_Datasheet.pdf) |
| Raspberry Pi 5, its power supply, case and RTC battery | Third-party, not open hardware |
| DS18B20 waterproof temperature sensor | Third-party chip and probe, not open source |
| Cables, breadboard, resistor, calibration standards | Generic supplies |
| Hanna HI98192 reference meter | Third-party, used only to check the readings |

This project's licences cover only its own files, not the bought parts.

## Cite

Haddad H. (2026). SalinityEye v0.3.1 [Software]. Oasis Agritech. https://doi.org/10.5281/zenodo.24847210

This DOI always resolves to the latest archived version.

## Use of AI

Much of this repository (code, designs and documentation) was produced with generative AI tools, including Anthropic's Claude, OpenAI Codex and Google Gemini, under the direction of the author. Check anything here before you rely on it. See [AI-USE.md](.github/AI-USE.md) and [how generative AI was used](https://oasisagritech.org/pricing/#ai).

[`okh.toml`](okh.toml) lists where the parts list, build instructions and design files are, in the machine-readable Open Know-How format, so that open hardware search engines and reviewers (for example under DIN SPEC 3105) can find them.

## Licence

- Software: MIT, see [LICENSE](LICENSE).
- Hardware design (wiring and build instructions in [kit/README.md](kit/README.md), and [kit/BOM.csv](kit/BOM.csv)): CERN Open Hardware Licence Version 2, Permissive (CERN-OHL-P-2.0), see [LICENSE-HARDWARE.txt](LICENSE-HARDWARE.txt).
- Documentation (this README and the other written guides, protocols and data sheets): Creative Commons Attribution 4.0 (CC BY 4.0), see [LICENSE-DOCS.txt](LICENSE-DOCS.txt).

The [`LICENSES/`](LICENSES/) folder and [`REUSE.toml`](REUSE.toml) record which licence covers each file, in the machine-readable [REUSE](https://reuse.software/) format. Security problems: see [SECURITY.md](.github/SECURITY.md). Contributions: see [CONTRIBUTING.md](.github/CONTRIBUTING.md).

## 3D-printable parts

OpenSCAD source and STL files are in [`hardware/3d/`](hardware/3d/). [Turn them in 3D](https://oasisagritech.org/designs/salinityeye/). CAD only: not yet sliced, printed or fit-checked.
