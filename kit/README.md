# SalinityEye • water bench kit

Measure irrigation-water electrical conductivity (EC) and sample temperature offline. Use one Arduino instrument with a Raspberry Pi 5 or NVIDIA Jetson Orin Nano Super. Physical validation is pending.

## Assemble

Use the Atlas EC-KIT-1.0, its isolated carrier, a three-wire waterproof DS18B20, Arduino Uno Rev3, USB A–B data cable, breadboard and jumpers. Keep electronics above the water. Connect the conductivity probe to the carrier's probe connector. In the [EZO-EC datasheet](https://files.atlas-scientific.com/EC_EZO_Datasheet.pdf), follow the switch-to-I2C procedure for your board revision before wiring the Uno. Check address 100 (0x64).

| Uno | Connection |
| --- | --- |
| 5V | Carrier VCC and DS18B20 VDD |
| GND | Carrier logic ground and temperature probe ground |
| A4 / SDA | Carrier SDA (TX in UART mode) |
| A5 / SCL | Carrier SCL (RX in UART mode) |
| D2 | DS18B20 DATA with 4.7 kΩ pull-up to 5V |

Confirm pin labels and probe wire colours against the supplied sheets. Install Arduino AVR Boards, OneWire and DallasTemperature via Arduino IDE. Select Arduino Uno and upload firmware/salinityeye/salinityeye.ino. Open Serial Monitor at 9600 baud with newline. Keep the temperature sensor connected throughout setup. Send `O,EC,1` to enable EC as the first output, then `K,?`. If needed set `K,1.0` before calibration. Expect an acknowledgement for each command.

## Calibrate and validate

1. Use the K 1.0 standards labelled 12,880 and 80,000 µS/cm. Follow Atlas's dry, low, high procedure. With the EC probe clean and dry, issue `Cal,dry`. Rinse between solutions. Immerse both probes in each fresh portion, clear bubbles and wait for stable readings before issuing `Cal,low,12880` and then `Cal,high,80000`. Check acknowledgements and `Cal,?`. Record the standard lots, expiry, temperature, and date.
2. Independently calibrate the Hanna HI98192 per its manual. Select EC at 25 °C and match the instruments' compensation assumptions. Work near 25 °C first. Reserve a fresh certified 1,413 µS/cm standard exclusively for verification. Measure three fresh portions with each instrument. Log the sample ID, reference EC and temperature beside each SalinityEye result. Never pour used solution back.
3. For each portion compute 100 × abs(node EC − standard EC) / standard EC. Bench acceptance is ≤5% on every portion and ≤1 °C between temperature readings. The full bench study (paper/bench_protocol.md) also requires a mean absolute percentage error of ≤2.5% across all standards and temperatures. Record failures and repeat the full check after correcting the cause.
4. Compare both instruments on the same irrigation sample once a site is selected. Repeat at a second stabilized temperature and with an independent standard near the site's EC. Bench results apply only to tested conditions.

## Run on Raspberry Pi or Jetson

Start with Raspberry Pi OS 64-bit on the Pi or the NVIDIA JetPack system image for your Jetson kit. Connect the Uno to a USB host port. Both use the same commands below, from the extracted kit directory. For live logging install the distribution package once while online: `sudo apt install python3-serial`. Close the Arduino Serial Monitor before opening the logger. List ports with `ls -l /dev/serial/by-id/`. If access is denied, add your account to the device's serial access group (typically dialout) and sign in again.

    python3 logger.py --demo --sample bench-demo --output demo.csv
    python3 logger.py --port /dev/ttyACM0 --sample inlet-01 --output inlet-01.csv

Use the actual device path. Stop with Ctrl+C. Each run requires a fresh output filename. CSV records include UTC, source, sample ID, measured temperature and EC compensated to 25 °C. Check the host clock offline. USB disconnection ends the session; reconnect and start a new file. Software replay uses synthetic values and works with Python alone.

## Scope

This instrument measures conductivity in water and prepared soil extracts. Soil interpretation and irrigation guidance require site measurements. Keep the Pi or Jetson on bench power for the first test.

## Paired plot trials

Record irrigation water, drainage water or a 1:5 soil extract with the optional trial context. Each trial row carries its plot, paired control, visit, preparation method and amendment lot. [Field protocol](field_protocol.md) · [Example context](example-context.json)
