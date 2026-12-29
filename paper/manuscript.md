# SalinityEye: an offline, open-source logger for irrigation-water electrical conductivity

**Hicham Haddad**, Oasis Agritech (info@oasisagritech.org)

*Draft for HardwareX. The results placeholder and the DOI placeholders are filled only from measured bench data
and the minted Zenodo release. No accuracy figure may be added by hand.*

## Abstract

Irrigation-water salinity limits crop yield once it passes a crop-specific threshold [1], and in the
Nile Delta drainage water with a long salinity record is reused for irrigation [2]. SalinityEye is an
offline instrument that logs electrical conductivity (EC) compensated to 25 °C, together with sample
temperature, from an Atlas Scientific EZO-EC circuit with a K 1.0 probe and a DS18B20 thermometer,
read by an Arduino Uno and recorded by a Raspberry Pi 5. All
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
| Cost of hardware | about USD 519 (Raspberry Pi 5 build, including the check standard and consumables), excluding the reference meter |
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
- **Logging.** A Python logger on a Raspberry Pi 5 validates each line and
  appends UTC time, source, sample ID, temperature and EC to a CSV, optionally with a trial context
  (plot, paired control, visit, preparation method and amendment lot) for paired plot trials.
- **Offline by design.** No network connection is needed to calibrate, measure or log. The Pi 5's
  on-board real-time clock, backed by a rechargeable coin cell, keeps the timestamps right offline and
  across power cuts; the logger refuses to log when the clock reads earlier than 2026. A systemd
  service starts the logger at boot and restarts it after a failure, with a new file each start.

## 3. Design files summary

| File | Type | License | Location |
| --- | --- | --- | --- |
| kit/firmware/salinityeye/salinityeye.ino | Arduino firmware | MIT | Repository and Zenodo 10.5281/zenodo.24847210 |
| kit/logger.py | Python logger | MIT | Repository and Zenodo 10.5281/zenodo.24847210 |
| kit/kit_check.py | Scores a check against the test rule | MIT | Repository |
| kit/service/ | systemd service and installer (start at boot, restart on failure) | MIT | Repository |
| kit/trial_context.py, kit/trial-context.schema.json | Trial context helper and schema | MIT | Repository and Zenodo 10.5281/zenodo.24847210 |
| kit/README.md | Wiring, calibration and operation (hardware design) | CERN-OHL-P-2.0 | Repository and Zenodo 10.5281/zenodo.24847210 |
| kit/field_protocol.md | Soil-extract and drainage sampling protocol | MIT | Repository and Zenodo 10.5281/zenodo.24847210 |
| kit/BOM.csv | Bill of materials (hardware design) | CERN-OHL-P-2.0 | Repository and Zenodo 10.5281/zenodo.24847210 |
| kit/bench_protocol.md, paper/analysis.py | Validation protocol and analysis | MIT | Repository and Zenodo 10.5281/zenodo.24847210 |

## 4. Bill of materials

Generated from kit/BOM.csv on 2026-12-17. Prices are approximate, in US dollars, from US suppliers.
"Shared" and "pi" parts make one instrument. The reference meter is needed only for calibration checks
and validation, and can be borrowed.

| Designator | Component | Build | Qty | Unit cost (USD) | Source of materials |
| --- | --- | --- | --- | --- | --- |
| EC | Atlas Scientific EC-KIT-1.0 | shared | 1 | 259.99 | https://atlas-scientific.com/kits/conductivity-k-1-0-kit/ |
| TEMP | Waterproof DS18B20 with 4.7 kΩ resistor (Adafruit 381) | shared | 1 | 9.95 | https://www.adafruit.com/product/381 |
| MCU | Arduino Uno Rev3 | shared | 1 | 27.60 | https://www.sparkfun.com/arduino-uno-r3.html |
| HOST | Raspberry Pi 5 4 GB | pi | 1 | 110.00 | https://www.pishop.us/product/raspberry-pi-5-4gb/ |
| PSU | Official Raspberry Pi 27 W USB-C power supply (US plug) | pi | 1 | 12.95 | https://www.pishop.us/product/raspberry-pi-27w-usb-c-power-supply-white-us/ |
| SD | Official Raspberry Pi 32 GB microSD card | pi | 1 | 19.95 | https://www.pishop.us/product/raspberry-pi-sd-card-32gb/ |
| CASE | Official Raspberry Pi 5 case with fan | pi | 1 | 12.00 | https://www.adafruit.com/product/5816 |
| RTC | Raspberry Pi 5 RTC battery (rechargeable ML-2020 coin cell with plug) for the clock | pi | 1 | 5.00 | https://www.adafruit.com/product/5817 |
| REF | Hanna HI98192 handheld reference meter | reference | 1 | 949.99 | https://hannainst.com/hi98192-waterproof-portable-ec-tds-resistivity-salinity-meter.html |
| STD | Hanna HI7031L 1413 µS/cm conductivity standard 500 mL | shared | 1 | 21.99 | https://hannainst.com/hi7031l.html |
| CHK | Oakton 2764 µS/cm conductivity standard 500 mL for the kit check | shared | 1 |  | https://www.fishersci.com/shop/products/conductivity-tds-soln-2764us/13300113 |
| USB | USB A–B data cable 1 m | shared | 1 | 3.95 | https://www.adafruit.com/product/62 |
| BRD | Full-size breadboard 830 points | shared | 1 | 5.95 | https://www.adafruit.com/product/239 |
| JMP | Male–male jumper wires (pack of 40) | shared | 1 | 3.95 | https://www.adafruit.com/product/758 |
| WATER | Distilled water 1 US gallon (for rinsing) | shared | 1 | 1.37 | https://www.walmart.com/ip/10315382 |
| CUP | 100 mL polypropylene beakers (pack of 100) for fresh portions | shared | 1 | 24.69 | https://www.zoro.com/zoro-select-tri-pour-beaker-polypropylene-low-form-100-ml-35-fl-oz-capacity-not-rated-100-pk-btc0100/i/G5743491/ |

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
   and bubbles cleared, `Cal,low,1413` and `Cal,high,12880`. Check `Cal,?` and record standard lots.

## 6. Operation instructions

1. Install the serial package on the host (`sudo apt install python3-serial`), close the Serial
   Monitor, and find the port under /dev/serial/by-id/.
2. Run `python3 kit/logger.py --port /dev/ttyACM0 --sample inlet-01 --output inlet-01.csv`, using a
   fresh output file per session. Stop with Ctrl+C.
3. Before each session, run the check with the test rule (kit/bench_protocol.md): three fresh portions
   of a 2,760 µS/cm standard reserved for verification, ten repeat readings in each beside the
   reference meter, each portion's mean within 5% of the reference mean; score it with kit/kit_check.py.
4. Rinse the vessel with sample water, immerse both probes, remove bubbles and log stable readings.
   For soil, prepare a 1:5 extract as in kit/field_protocol.md and label the result EC1:5.
5. Clean and re-verify the probe on a schedule set from the drift results below. EC alone cannot
   identify which salts are present.

**Safety.** The instrument runs from USB power. Keep the host and Arduino away from water, and handle
calibration standards according to their safety data sheets.

## 7. Validation and characterization

The protocol is in kit/bench_protocol.md: three assemblies, KCl standards of 1.413, 2.76, 5.0, 12.88
and 18.0 mS/cm, each read at 15, 20, 25, 30 and 35 °C with three fresh portions and 10 repeats, beside a
calibrated Hanna HI98192; then 7 daily readings of the 1.413 and 12.88 mS/cm standards with an
unrecalibrated probe. Error is SalinityEye against the reference meter for the same portion. The
acceptance criteria, fixed before data collection, are a bench mean absolute percentage error of 2.5%
or less and no single portion more than 5% from the reference. The
1.413 and 12.88 mS/cm standards are also the calibration points, so their errors reflect the calibration fit.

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
