# SalinityEye

An offline irrigation-water conductivity and temperature instrument for Raspberry Pi 5. It uses an Arduino Uno, Atlas EZO-EC K 1.0 probe and DS18B20 thermometer.

[Build page on Oasis Agritech](https://oasisagritech.org/products/salinityeye/) · [Wiring, calibration and logger instructions](kit/README.md) · [Parts list in US dollars](kit/BOM.csv)

Run the synthetic bench example with Python 3:

    python kit/logger.py --demo --sample bench-demo --output demo.csv

The firmware and logger are prototypes. Physical probe accuracy, field conditions and host interoperability still require bench measurements.

## Paired plot trials

Record irrigation water, drainage water or a 1:5 soil extract with the optional trial context. Each trial row carries its plot, paired control, visit, preparation method and amendment lot. [Field protocol](kit/field_protocol.md) · [Example context](kit/example-context.json)

## Open and third-party parts

**Open, made in this project**

| Part | Files | Licence |
| --- | --- | --- |
| Wiring and build instructions, parts list | [kit/README.md](kit/README.md), [kit/BOM.csv](kit/BOM.csv) | CERN-OHL-P-2.0 |
| Enclosure and probe holder | [hardware/3d/](hardware/3d/) | CERN-OHL-P-2.0 |
| Arduino firmware and Raspberry Pi logger | [kit/firmware/](kit/firmware/), [kit/logger.py](kit/logger.py) | MIT |

**Bought parts**

| Part | Status |
| --- | --- |
| [Arduino Uno Rev3](https://docs.arduino.cc/hardware/uno-rev3/) | Open hardware, published by Arduino under its own licence |
| Atlas Scientific EC-KIT-1.0: EZO-EC circuit, isolated carrier and K 1.0 probe | Third-party, not open source as used here. [Public EZO-EC datasheet](https://files.atlas-scientific.com/EC_EZO_Datasheet.pdf) |
| Raspberry Pi 5 | Third-party, not open hardware |
| DS18B20 waterproof temperature sensor | Third-party chip and probe, not open source |
| Cables, breadboard, resistor, calibration standards | Generic supplies |
| Hanna HI98192 reference meter | Third-party, used only to check the readings |

This project's licences cover only its own files, not the bought parts.

## Licence

- Software: MIT, see [LICENSE](LICENSE).
- Hardware design (wiring and build instructions in [kit/README.md](kit/README.md), and [kit/BOM.csv](kit/BOM.csv)): CERN Open Hardware Licence Version 2, Permissive (CERN-OHL-P-2.0), see [LICENSE-HARDWARE](LICENSE-HARDWARE).
- Documentation (this README and the other written guides, protocols and data sheets): Creative Commons Attribution 4.0 (CC BY 4.0), see [LICENSE-DOCS.txt](LICENSE-DOCS.txt).

## 3D-printable parts

OpenSCAD source and STL files are in [`hardware/3d/`](hardware/3d/). [Turn them in 3D](https://oasisagritech.org/designs/salinityeye/). CAD only: not yet sliced, printed or fit-checked.
