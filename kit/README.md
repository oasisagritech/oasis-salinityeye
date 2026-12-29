# SalinityEye • water bench kit

Measure irrigation-water electrical conductivity (EC) and sample temperature offline. Use one Arduino instrument with a Raspberry Pi 5. Physical validation is pending.

## Assemble

Use the Atlas EC-KIT-1.0, its isolated carrier, a three-wire waterproof DS18B20, Arduino Uno Rev3, USB A–B data cable, breadboard and jumpers. The Raspberry Pi 5 needs its 27 W power supply, a microSD card, a case and the RTC battery for its clock. Parts and US prices are in [BOM.csv](BOM.csv) (checked 2026-12-17; the distilled water and beaker prices are from the store listings). Keep electronics above the water. Connect the conductivity probe to the carrier's probe connector. In the [EZO-EC datasheet](https://files.atlas-scientific.com/EC_EZO_Datasheet.pdf), follow the switch-to-I2C procedure for your board revision before wiring the Uno. Check address 100 (0x64).

| Uno | Connection |
| --- | --- |
| 5V | Carrier VCC and DS18B20 VDD |
| GND | Carrier logic ground and temperature probe ground |
| A4 / SDA | Carrier SDA (TX in UART mode) |
| A5 / SCL | Carrier SCL (RX in UART mode) |
| D2 | DS18B20 DATA with 4.7 kΩ pull-up to 5V |

Confirm pin labels and probe wire colours against the supplied sheets. Install Arduino AVR Boards, OneWire and DallasTemperature via Arduino IDE. Select Arduino Uno and upload firmware/salinityeye/salinityeye.ino. Open Serial Monitor at 9600 baud with newline. Keep the temperature sensor connected throughout setup. Send `O,EC,1` to enable EC as the first output, then `K,?`. If needed set `K,1.0` before calibration. Expect an acknowledgement for each command.

## Calibrate and validate

1. For irrigation, drainage and soil-extract water, use standards of 1,413 µS/cm (low) and 12,880 µS/cm (high). The Atlas kit includes 12,880 µS/cm solution; buy the 1,413 µS/cm standard (BOM ref STD). Follow Atlas's dry, low, high procedure. With the EC probe clean and dry, issue `Cal,dry`. Rinse between solutions. Immerse both probes in each fresh portion, clear bubbles and wait for stable readings before issuing `Cal,low,1413` and then `Cal,high,12880`. Check acknowledgements and `Cal,?`. Record the standard lots, expiry, temperature, and date.
2. Independently calibrate the Hanna HI98192 per its manual. Select EC at 25 °C and match the instruments' compensation assumptions. Work near 25 °C first. Check with a 2,760 µS/cm standard (sold as 2,764; BOM ref CHK), which is not a calibration point, and keep it exclusively for verification. Never pour used solution back.
3. Run the check with **the test rule** used everywhere (written out and justified in [bench_protocol.md](bench_protocol.md), section "The test rule"): **three fresh portions, ten repeat readings in each** with both instruments. For each portion log ten SalinityEye readings, for example `python3 logger.py --port /dev/ttyACM0 --sample check-2760-p1 --count 10 --output check-2760-p1.csv`, and note the mean of ten reference-meter readings and the reference temperature. A portion passes when the mean of its ten SalinityEye readings is within 5% of the reference mean and the temperatures agree within 1 °C. The check passes when all three portions pass. Score it with `python3 kit_check.py check-2760-p1.csv check-2760-p2.csv check-2760-p3.csv --reference R1 R2 R3 --reference-temp T1 T2 T3`. The full bench study ([bench_protocol.md](bench_protocol.md), included in this kit) uses the same rule for every portion and also requires a mean absolute percentage error of ≤2.5% across all standards and temperatures. Record failures and repeat the full check after correcting the cause.
4. Compare both instruments on the same irrigation sample once a site is selected. Repeat at a second stabilized temperature and with an independent standard near the site's EC. Bench results apply only to tested conditions.

## Run on the Raspberry Pi

Start with Raspberry Pi OS 64-bit on the Pi. Connect the Uno to a USB host port. Use the commands below, from the extracted kit directory. For live logging install the distribution package once while online: `sudo apt install python3-serial`. Close the Arduino Serial Monitor before opening the logger. List ports with `ls -l /dev/serial/by-id/`. If access is denied, add your account to the device's serial access group (typically dialout) and sign in again.

    python3 logger.py --demo --sample bench-demo --output demo.csv
    python3 logger.py --port /dev/ttyACM0 --sample inlet-01 --output inlet-01.csv

Use the actual device path. Stop with Ctrl+C, or add `--count 10` to stop after ten readings. Each run requires a fresh output filename. CSV records include UTC, source, sample ID, measured temperature and EC compensated to 25 °C. USB disconnection ends the session; reconnect and start a new file (the service below does this by itself). Software replay uses synthetic values and works with Python alone.

## Clock

Every row is stamped with the Pi's clock, so the clock must stay right when the Pi is offline and after power cuts. The Raspberry Pi 5 has a real-time clock on the board; it keeps time while the power is off only with the RTC battery (BOM ref RTC) plugged into the BAT connector next to the USB-C power socket.

1. Plug in the battery. It is rechargeable, so let the Pi charge it: add `dtparam=rtc_bbat_vchg=3000000` to `/boot/firmware/config.txt` and reboot. Use this line only with a rechargeable cell.
2. Set the time once. Online, the Pi sets it itself. Offline, set UTC by hand: `sudo date -u -s "2026-12-17 09:15:00"`, then `sudo hwclock --systohc` to write it to the clock.
3. Check: `timedatectl` and `sudo hwclock --show`. Unplug the Pi for a few minutes, start it offline and check again.

The logger refuses to start live logging when the clock reads earlier than 2026 (a sign the battery is flat or missing) and says so.

## Run as a service (auto-start and restart)

To log from power-on without a keyboard, and to restart by itself after the Uno is unplugged or the logger stops with an error, install the systemd service from the kit folder:

    sudo sh service/install.sh
    sudo nano /etc/default/salinityeye        # port (from /dev/serial/by-id/), sample ID, data folder
    sudo systemctl restart salinityeye-logger
    systemctl status salinityeye-logger
    journalctl -u salinityeye-logger -f        # live messages

The service runs `logger.py --output-dir`, which starts a new file named `<sample>-<UTC start time>.csv` each time it starts, so a restart never overwrites data. It restarts 10 seconds after a failure (`Restart=on-failure`) and keeps trying while the Uno is unplugged or the clock is not set. Stop it with `sudo systemctl stop salinityeye-logger`; turn auto-start off with `sudo systemctl disable salinityeye-logger`. Stop the service before running checks by hand.

## Scope

The clock and service steps follow the Raspberry Pi documentation and have not yet been tried on a SalinityEye build. This instrument measures conductivity in water and prepared soil extracts. Soil interpretation and irrigation guidance require site measurements. Keep the Pi on bench power for the first test.

## Paired plot trials

Record irrigation water, drainage water or a 1:5 soil extract with the optional trial context. Each trial row carries its plot, paired control, visit, preparation method and amendment lot. [Field protocol](field_protocol.md) · [Example context](example-context.json)

## Irrigation class, salinity and lab results

`water_quality.py` reads a logger CSV and reports the FAO irrigation salinity class (FAO Irrigation and Drainage Paper 29: below 0.7 dS/m no restriction, 0.7-3.0 slight to moderate, above 3.0 severe), an approximate TDS and the practical salinity in ppt. Conductivity alone cannot see sodium or boron damage, so it also reads an optional lab file ([example-lab.json](example-lab.json)) and reports SAR, the infiltration class from SAR and EC together, and the chloride, boron and pH checks from the same FAO table. It only reads files: the logger, its CSV and the bench rule are unchanged.

    python3 kit/water_quality.py --csv P1-M02.csv --lab P1-M02-lab.json

For brackish pond water, calibrate the same probe instead with Atlas's pair of 12,880 and 80,000 µS/cm (`Cal,low,12880`, then `Cal,high,80000`). This conductivity channel is the one AmmoniaEye uses for salinity, and the one PumpLedger needs to turn pumped volume into salt delivered.
