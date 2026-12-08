# SalinityEye: an offline, open-source logger for irrigation-water electrical conductivity

**Hicham Haddad**, Oasis Agritech (info@oasisagritech.org)

*Draft for HardwareX. The results placeholder and the DOI placeholders are filled only from measured bench data
and the minted Zenodo release. No accuracy figure may be added by hand.*

## Abstract

Irrigation-water salinity limits crop yield once it passes a crop-specific threshold [1], and in the
Nile Delta drainage water with a long salinity record is reused for irrigation [2]. SalinityEye is an
offline instrument that logs electrical conductivity (EC) compensated to 25 °C, together with sample
temperature, from an Atlas Scientific EZO-EC circuit with a K 1.0 probe and a DS18B20 thermometer,
read by an Arduino Uno and recorded by a Raspberry Pi 5 or NVIDIA Jetson Orin Nano Super. All
firmware, logging software, wiring and calibration procedures are open. This paper describes the
hardware and reports a bench characterisation against an independent reference meter across five
conductivity standards and five temperatures, plus a 7-day drift check.

## Specifications table

| | |
| --- | --- |
| Hardware name | SalinityEye |
| Subject area | Agricultural engineering; environmental monitoring |
| Hardware type | Measuring physical properties and in-lab sensors; field measurements and sensors |
| Closest commercial analog | Handheld EC meters such as the Hanna HI98192 (used here as the reference) |
| Open source license | Hardware design (wiring, build instructions, bill of materials): CERN-OHL-P-2.0. Firmware and software: MIT. Documentation: CC BY 4.0 |
| Cost of hardware | about USD 434 (Raspberry Pi 5 build) or USD 917 (Jetson build), excluding the reference meter, standards and consumables |
| Source file repository | https://github.com/oasisagritech/oasis-salinityeye · Zenodo: https://doi.org/10.5281/zenodo.24847210 |

## 1. Hardware in context

Electrical conductivity is the standard field measure of the salt load of irrigation water. Crops
tolerate salinity up to a threshold, above which yield falls roughly linearly [1], so growers who reuse
drainage water, as in the Nile Delta [2], need to know when their inlet crosses that threshold.
Conductivity rises with temperature, so a reading must be compensated to 25 °C before it can be
compared with a threshold [3]. Open-source EC sensors checked against calibration standards have
matched commercial sensors in the laboratory [4], but low-cost probes left in water drift and foul and
need regular cleaning and recalibration [5]. SalinityEye is designed to make that maintenance visible:
it logs every reading with its temperature and sample identity offline, and its calibration and
verification steps are part of the documented procedure rather than an afterthought.

## 2. Hardware description

- **Sensing.** Atlas Scientific EZO-EC circuit (I²C address 100) on an isolated carrier, with a K 1.0
  conductivity probe; waterproof DS18B20 on the same sample, with a 4.7 kΩ pull-up.
- **Control.** Arduino Uno Rev3. Each cycle the firmware reads the DS18B20, sends the temperature to
  the EZO-EC (`T,<temp>`) so the circuit compensates EC to 25 °C, requests a reading (`R`) and prints
  `SE1,<temperature °C>,<EC µS/cm>` over USB serial at 9600 baud. Each command is followed by a 1 s
  wait, so a cycle takes roughly 2–3 s. Readings outside 0–60 °C or that fail to parse are reported as
  comment lines and not logged.
- **Logging.** A Python logger on a Raspberry Pi 5 or Jetson Orin Nano Super validates each line and
  appends UTC time, source, sample ID, temperature and EC to a CSV, optionally with a trial context
  (plot, paired control, visit, preparation method and amendment lot) for paired plot trials.
- **Offline by design.** No network connection is needed to calibrate, measure or log.

## 3. Design files summary

| File | Type | License | Location |
| --- | --- | --- | --- |
| kit/firmware/salinityeye/salinityeye.ino | Arduino firmware | MIT | Repository and Zenodo 10.5281/zenodo.24847210 |
| kit/logger.py | Python logger | MIT | Repository and Zenodo 10.5281/zenodo.24847210 |
| kit/trial_context.py, kit/trial-context.schema.json | Trial context helper and schema | MIT | Repository and Zenodo 10.5281/zenodo.24847210 |
| kit/README.md | Wiring, calibration and operation (hardware design) | CERN-OHL-P-2.0 | Repository and Zenodo 10.5281/zenodo.24847210 |
| kit/field_protocol.md | Soil-extract and drainage sampling protocol | MIT | Repository and Zenodo 10.5281/zenodo.24847210 |
| kit/BOM.csv | Bill of materials (hardware design) | CERN-OHL-P-2.0 | Repository and Zenodo 10.5281/zenodo.24847210 |
| paper/bench_protocol.md, paper/analysis.py | Validation protocol and analysis | MIT | Repository and Zenodo 10.5281/zenodo.24847210 |

## 4. Bill of materials

Generated from kit/BOM.csv on 2026-12-04. Prices are approximate, in US dollars, at the listed sources.
"Shared" parts are needed by both builds; choose one host (pi or jetson). The reference meter is needed
only for calibration checks and validation.

| Designator | Component | Build | Qty | Unit cost (USD) | Source of materials |
| --- | --- | --- | --- | --- | --- |
| EC | Atlas Scientific EC-KIT-1.0 | shared | 1 | 236.56 | https://ca.robotshop.com/products/atlas-scientific-conductivity-sensor-k-10-kit |
| TEMP | Waterproof DS18B20 with 4.7 kΩ resistor | shared | 1 | 7.16 | https://www.pishop.ca/product/waterproof-ds18b20-digital-temperature-sensor-extras/ |
| MCU | Arduino Uno Rev3 | shared | 1 | 25.19 | https://x2robotics.ca/arduino/arduino-boards |
| HOST | Raspberry Pi 5 4 GB Essentials kit | pi | 1 | 165.56 | https://www.canakit.com/raspberry-pi-5-4gb.html |
| HOST | Jetson Orin Nano Super Developer Kit | jetson | 1 | 647.99 | https://www.canadacomputers.com/en/barebones-mini-pcs/267615/nvidia-jetson-orin-nano-super-developer-kit-945-13766-0000-000.html |
| REF | Hanna HI98192 handheld reference meter | reference | 1 | 794.16 | https://hannacan.com/product/waterproof-portable-ec-tds-resistivity-salinity-meter-hi98192/ |
| STD | Certified 1413 µS/cm check standard | shared | 1 | not priced | https://plantproducts.com/ca-en/category/outdoor-fruits-and-vegetables-equipment-testing-equipment-hanna-instruments |
| SUP | USB A–B data cable / breadboard / jumpers / distilled water / sample cups | shared | 1 | not priced | Local electronics and laboratory suppliers |
| BOOT | Jetson-compatible microSD card 64 GB or larger | jetson | 1 | not priced | Local electronics supplier |

## 5. Build instructions

1. Switch the EZO-EC circuit to I²C mode following the procedure in the Atlas EZO-EC datasheet for your
   board revision, and confirm address 100 (0x64).
2. Wire the Uno: 5V to carrier VCC and DS18B20 VDD; GND to carrier logic ground and DS18B20 ground;
   A4/SDA to carrier SDA; A5/SCL to carrier SCL; D2 to DS18B20 DATA with a 4.7 kΩ pull-up to 5V.
   Confirm pin labels and probe wire colours against the supplied sheets.
3. Keep all electronics above the water line; only the two probes are immersed.
4. In the Arduino IDE install Arduino AVR Boards, OneWire and DallasTemperature, select Arduino Uno and
   upload kit/firmware/salinityeye/salinityeye.ino.
5. With the Serial Monitor at 9600 baud, send `O,EC,1` and `K,?`; set `K,1.0` if needed.
6. Calibrate: with the probe clean and dry send `Cal,dry`; then, with both probes in fresh portions
   and bubbles cleared, `Cal,low,12880` and `Cal,high,80000`. Check `Cal,?` and record standard lots.

## 6. Operation instructions

1. Install the serial package on the host (`sudo apt install python3-serial`), close the Serial
   Monitor, and find the port under /dev/serial/by-id/.
2. Run `python3 kit/logger.py --port /dev/ttyACM0 --sample inlet-01 --output inlet-01.csv`, using a
   fresh output file per session. Stop with Ctrl+C.
3. Before each session, verify with a fresh portion of a certified 1,413 µS/cm standard reserved for
   verification, measured beside the reference meter.
4. Rinse the vessel with sample water, immerse both probes, remove bubbles and log stable readings.
   For soil, prepare a 1:5 extract as in kit/field_protocol.md and label the result EC1:5.
5. Clean and re-verify the probe on a schedule set from the drift results below. EC alone cannot
   identify which salts are present.

**Safety.** The instrument runs from USB power. Keep the host and Arduino away from water, and handle
calibration standards according to their safety data sheets.

## 7. Validation and characterization

The protocol is in paper/bench_protocol.md: three assemblies, KCl standards of 1.413, 2.76, 5.0, 12.88
and 18.0 mS/cm, each read at 15, 20, 25, 30 and 35 °C with three fresh portions and 10 repeats, beside a
calibrated Hanna HI98192; then 7 daily readings of the 1.413 and 12.88 mS/cm standards with an
unrecalibrated probe. Error is SalinityEye against the reference meter for the same portion. The
acceptance criteria, fixed before data collection, are a bench mean absolute percentage error of 2.5%
or less and no single portion more than 5% from the reference. The
12.88 mS/cm standard is also the low calibration point, so its error reflects the calibration fit.

{{RESULTS}}

**Limitations.** These results apply only to KCl standards at the tested temperatures. Field water,
fouling over weeks and other salt compositions are outside this bench test and are the subject of a
planned 30-day inlet study.

## Ethics statements

This work involved no human participants or animals.

## CRediT author statement

**Hicham Haddad:** Conceptualization, Methodology, Software, Investigation, Writing – original draft,
Writing – review & editing.

## Declaration of competing interest

The author develops and distributes SalinityEye kits through Oasis Agritech. *(Confirm wording before
submission.)*

## References

[1] Maas EV, Hoffman GJ (1977). Crop Salt Tolerance—Current Assessment. *Journal of the Irrigation and
Drainage Division*. https://doi.org/10.1061/JRCEA4.0001137

[2] Shaban M (2020). Drainage water reuse in the Nile Delta of Egypt: Fitting density functions and
assessing temporal trends. *Irrigation and Drainage*. https://doi.org/10.1002/ird.2456

[3] Hayashi M (2004). Temperature-Electrical Conductivity Relation of Water for Environmental
Monitoring and Geophysical Data Inversion. *Environmental Monitoring and Assessment*.
https://doi.org/10.1023/B:EMAS.0000031719.83065.68

[4] Fulton SG, Stegen JC, Kaufman MH, Dowd J, Thompson A (2023). Laboratory evaluation of open source
and commercial electrical conductivity sensor precision and accuracy: How do they compare? *PLOS ONE*.
https://doi.org/10.1371/journal.pone.0285092

[5] Naloufi M, Abreu T, Souihi S, Therial C, Rodrigues NAdP, Le Goff AG (2024). Long-Term Stability of
Low-Cost IoT System for Monitoring Water Quality in Urban Rivers. *Water*.
https://doi.org/10.3390/w16121708
