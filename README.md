# SalinityEye

An offline irrigation-water conductivity and temperature instrument for Raspberry Pi 5 or NVIDIA Jetson Orin Nano Super. Both builds use the same Arduino Uno, Atlas EZO-EC K 1.0 probe and DS18B20 thermometer.

[Choose a build on Oasis Agritech](https://oasisagritech.org/products/salinityeye/) · [Wiring, calibration and logger instructions](kit/README.md) · [Parts list in US dollars](kit/BOM.csv)

Run the synthetic bench example with Python 3:

    python kit/logger.py --demo --sample bench-demo --output demo.csv

The firmware and logger are prototypes. Physical probe accuracy, field conditions and host interoperability still require bench measurements.

## Paired plot trials

Record irrigation water, drainage water or a 1:5 soil extract with the optional trial context. Each trial row carries its plot, paired control, visit, preparation method and amendment lot. [Field protocol](kit/field_protocol.md) · [Example context](kit/example-context.json)

## Licence

- Software: MIT, see [LICENSE](LICENSE).
- Hardware design (wiring and build instructions in [kit/README.md](kit/README.md), and [kit/BOM.csv](kit/BOM.csv)): CERN Open Hardware Licence Version 2, Permissive (CERN-OHL-P-2.0), see [LICENSE-HARDWARE](LICENSE-HARDWARE).
- Documentation (this README and the other written guides, protocols and data sheets): Creative Commons Attribution 4.0 (CC BY 4.0), see [LICENSE-DOCS.txt](LICENSE-DOCS.txt).

## 3D-printable parts

OpenSCAD source and STL files are in [`hardware/3d/`](hardware/3d/). [Turn them in 3D](https://oasisagritech.org/designs/salinityeye/). CAD only: not yet sliced, printed or fit-checked.
