"""Run the unchanged firmware against modelled parts and check what the logger records.

    python -m pytest sim -q

Needs a C++ compiler (see build_firmware.py). These tests check the firmware's logic and
messages, not measurement accuracy: the EZO-EC and DS18B20 here are models.
"""
import csv
import io
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "kit"))
import logger  # noqa: E402
from build_firmware import build  # noqa: E402


@pytest.fixture(scope="session")
def exe():
    return build()


def run(exe, *args):
    result = subprocess.run([str(exe), *map(str, args)], capture_output=True, text=True, check=True)
    virtual_ms = int(result.stderr.split("virtual time ")[1].split()[0])
    return result.stdout.splitlines(), virtual_ms


def logged(lines):
    out = io.StringIO()
    count = logger.record(lines, csv.writer(out), out, "device", "sim")
    return count, list(csv.reader(io.StringIO(out.getvalue())))


def test_normal_readings_reach_the_logger(exe):
    lines, ms = run(exe, "--ec", 1413, "--water-temp", 22, "--loops", 5)
    count, rows = logged(lines)
    assert count == 5
    assert all(r[3] == "22.0" and r[4] == "1413.0" for r in rows)
    assert 9000 <= ms <= 11000  # two EZO commands of 1 s each per reading


def test_default_ezo_outputs_are_reduced_to_ec(exe):
    # A new EZO reports EC,TDS,S,SG. The firmware must keep only the first field.
    lines, _ = run(exe, "--ec", 5000, "--loops", 1)
    assert lines == ["SE1,25.00,5000.00"]


@pytest.mark.parametrize("ec", [1413, 2760, 5000, 12880, 18000, 80000])
def test_every_planned_standard_is_logged(exe, ec):
    lines, _ = run(exe, "--ec", ec, "--water-temp", 25, "--loops", 1)
    count, rows = logged(lines)
    assert count == 1 and float(rows[0][4]) == pytest.approx(ec, rel=1e-3)


def test_setup_commands_are_acknowledged(exe):
    lines, _ = run(exe, "--send", "O,EC,1", "--send", "K,?", "--send", "Cal,dry",
                   "--send", "Cal,low,1413", "--send", "Cal,high,12880", "--send", "Cal,?", "--loops", 6)
    acks = [l for l in lines if l.startswith("# accepted")]
    assert acks[1].endswith("?K,1.0")
    assert acks[-1].endswith("?CAL,2")
    assert sum(l.startswith("SE1,") for l in lines) == 6


def test_brackish_calibration_pair_is_still_accepted(exe):
    lines, _ = run(exe, "--send", "Cal,low,12880", "--send", "Cal,high,80000", "--loops", 2)
    assert [l.split()[2] for l in lines if l.startswith("# accepted")] == ["Cal,low,12880", "Cal,high,80000"]


def test_unknown_command_gets_an_answer(exe):
    lines, _ = run(exe, "--send", "Cal,low,84", "--loops", 1)
    assert lines[0] == "# command not recognised: Cal,low,84"


@pytest.mark.parametrize("fault,message", [
    ("no-temp", "# temperature probe unavailable or outside bench range"),
    ("power-on-85", "# temperature probe unavailable or outside bench range"),
    ("no-ezo", "# EC temperature compensation failed"),
    ("syntax", "# EC temperature compensation failed"),
    ("busy", "# EC read failed"),
    ("garbage", "# invalid EC response"),
    ("negative", "# invalid EC response"),
])
def test_faults_log_nothing_and_say_why(exe, fault, message):
    lines, ms = run(exe, "--fault", fault, "--loops", 3)
    assert lines == [message] * 3
    count, _ = logged(lines)
    assert count == 0
    assert ms >= 3000, "each failed pass must wait, or a fault floods the USB link"


def test_sensor_dropout_skips_only_the_bad_passes(exe):
    lines, _ = run(exe, "--fault", "intermittent-temp", "--loops", 6)
    count, _ = logged(lines)
    assert count == 3


def test_temperature_error_shows_up_in_ec(exe):
    # With 2%/°C compensation, a probe 0.5 °C high reads about 1% low after compensation.
    lines, _ = run(exe, "--ec", 12880, "--water-temp", 35, "--probe-offset", 0.5, "--loops", 1)
    ec = float(lines[0].split(",")[2])
    assert ec / 12880 - 1 == pytest.approx(-0.0095, abs=0.002)


def test_mismatched_compensation_coefficient_is_visible(exe):
    # The sample changes 1.91%/°C but the device assumes 2.0%/°C: at 35 °C that is about -0.8%.
    lines, _ = run(exe, "--ec", 12880, "--water-temp", 35, "--device-alpha", 0.020, "--loops", 1)
    ec = float(lines[0].split(",")[2])
    assert ec / 12880 - 1 == pytest.approx(-0.0075, abs=0.002)
