# SalinityEye

An offline irrigation-water conductivity and temperature instrument for Raspberry Pi 5 or NVIDIA Jetson Orin Nano Super. Both builds use the same Arduino Uno, Atlas EZO-EC K 1.0 probe and DS18B20 thermometer.

[Choose a build on Oasis Agritech](https://oasisagritech.org/products/salinityeye/) · [Wiring, calibration and logger instructions](kit/README.md) · [Parts list in US dollars](kit/BOM.csv)

Run the synthetic bench example with Python 3:

    python kit/logger.py --demo --sample bench-demo --output demo.csv

The firmware and logger are prototypes. Physical probe accuracy, field conditions and host interoperability still require bench measurements.

## Paired plot trials

Record irrigation water, drainage water or a 1:5 soil extract with the optional trial context. Each trial row carries its plot, paired control, visit, preparation method and amendment lot. [Field protocol](kit/field_protocol.md) · [Example context](kit/example-context.json)

## Licence

The hardware design (wiring and build instructions in [kit/README.md](kit/README.md), and [kit/BOM.csv](kit/BOM.csv)) is licensed under the [CERN Open Hardware Licence Version 2 – Permissive](LICENSE-HARDWARE) (CERN-OHL-P-2.0). Firmware, software and other documentation are licensed under the [MIT License](LICENSE).
