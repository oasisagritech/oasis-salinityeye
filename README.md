# SalinityEye

An offline irrigation-water conductivity and temperature instrument for Raspberry Pi 5 or NVIDIA Jetson Orin Nano Super. Both builds use the same Arduino Uno, Atlas EZO-EC K 1.0 probe and DS18B20 thermometer.

[Choose a build on Oasis Agritech](https://oasisagritech.org/products/salinityeye/) · [Wiring, calibration and logger instructions](kit/README.md) · [Canadian parts list](kit/BOM.csv)

Run the synthetic bench example with Python 3:

    python kit/logger.py --demo --sample bench-demo --output demo.csv

The firmware and logger are prototypes. Physical probe accuracy, field conditions and host interoperability still require bench measurements.
