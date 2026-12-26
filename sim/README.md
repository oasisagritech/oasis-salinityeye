# SalinityEye virtual build

Tests the kit before any part is bought. Three parts:

1. **Firmware emulation**: `kit/firmware/salinityeye/salinityeye.ino` compiled unchanged for a PC, with
   software models of the Atlas EZO-EC carrier (I²C address 100) and the DS18B20. Its serial output goes
   through the real `kit/logger.py`.
2. **Bench Monte Carlo**: the full matrix in [kit/bench_protocol.md](../kit/bench_protocol.md)
   (5 standards × 5 temperatures × 3 portions × 10 repeats), scored with the same limits as
   `paper/analysis.py`, using error sizes taken from the parts' datasheets.

3. **Virtual Uno**: [board/](board) runs the compiled program, with the real Arduino, OneWire and
   DallasTemperature code, on a model of the Uno. The EC board answers on the I²C wires and the DS18B20
   answers bit by bit on pin 2. Build with `arduino-cli compile --fqbn arduino:avr:uno --output-dir
   sim/board/build kit/firmware/salinityeye`, then run `npm ci && npm test` in `sim/board`.

None of these is a measurement. Their results predict where trouble is likely; only the bench can say
whether SalinityEye is accurate. Nothing here writes to `paper/results/`.

## Run

    python -m pytest sim -q          # builds the firmware emulator, runs 27 checks
    python sim/bench_mc.py           # prints pass rates, writes sim/results/bench_mc.json

The firmware build uses g++ or clang++ if present, otherwise Visual Studio's C++ compiler (Windows).
Python needs numpy and pytest.

Run one scenario by hand:

    sim/build/salinityeye_host --ec 12880 --water-temp 35 --probe-offset 0.5 --loops 3
    sim/build/salinityeye_host --fault no-ezo --loops 3
    sim/build/salinityeye_host --send O,EC,1 --send Cal,? --loops 3

Faults: `no-temp`, `power-on-85`, `intermittent-temp`, `no-ezo`, `syntax`, `busy`, `garbage`, `negative`.

## What it found (2026-12-08)

**Firmware.** Two changes were made to `salinityeye.ino` after the emulator exposed them:

- With the EC carrier missing or miswired, the firmware retried with no pause and flooded the USB
  link with error lines. It now waits one second after a failed command.
- A mistyped setup command (for example `Cal,low,1413`) was silently ignored. It now replies
  `# command not recognised: …`.

Everything else behaved as intended: the EZO's default `EC,TDS,S,SG` output is cut to EC, the
DS18B20 power-on value of 85 °C is rejected, invalid or negative replies are never logged, and every
planned standard from 1.413 to 80 mS/cm reaches the logger.

**Bench.** With 4,000 simulated assemblies per scenario:

| Scenario | One assembly passes | All three pass | Median MAPE |
| --- | --- | --- | --- |
| Typical parts | 100% | 99.9% | 0.5% |
| Datasheet worst case (EZO ±2% split between gain and linearity) | 99.6% | 98.7% | 0.8% |
| EZO's whole 2% spec as calibration gain | 94.6% | 84.7% | 1.1% |
| Worst case with compensation coefficients not matched | 99.5% | 98.6% | 1.0% |

- The **MAPE ≤ 2.5%** rule is the one that fails first; the 5% per-portion rule has margin.
- **Calibration gain decides the outcome.** An assembly whose calibration is 1% off passes 98% of the
  time; 2% off, 73%; 3% off, 28%. Check every assembly on the 1.413 mS/cm verification standard before
  the full matrix, and recalibrate any that read more than 1% off. That saves a day of bath work.
- The **DS18B20** matters: a 0.5 °C offset alone is about 1% of EC after compensation. Put it in the
  cup beside the EC probe, as the protocol says, and check it against the reference meter's thermometer.
- The **reference meter** uses up a quarter of the error budget. Set both instruments to the same
  temperature-compensation coefficient (README step 2); a 0.1 %/°C difference adds up to 1% at 15 and 35 °C.

## Assumptions to check against the paper copies of the datasheets

| Source | Value used | Where it comes from |
| --- | --- | --- |
| EZO-EC accuracy | ±2% of reading | Atlas Scientific EZO-EC datasheet |
| DS18B20 accuracy | ±0.5 °C (−10 to 85 °C), 1/16 °C steps | Maxim/Analog Devices DS18B20 datasheet |
| Reference meter EC | ±1% of reading | Hanna HI98192 specification |
| Reference meter temperature | ±0.4 °C | assumed; confirm in the HI98192 manual |
| KCl temperature coefficient | 1.9 %/°C | typical for KCl near 25 °C |
| EZO compensation formula | linear, coefficient settable in the model | assumed; Atlas does not state it on the kit page |
| EZO reply format | fewer decimals as EC grows | assumed; the firmware parses any number |
| Portion and repeat noise | 0.3% and 0.2% | assumed from the protocol's 0.5% stability rule |

Change any of them in `SCENARIOS` in `bench_mc.py` and rerun.

## Not covered

Probe fouling, cable noise from pumps, electrode polarisation in very salty water, and real-world
handling (bubbles, carry-over between cups) beyond the noise terms above. The bench run covers these.
