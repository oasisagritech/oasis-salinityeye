"""Record a SalinityEye USB stream or replay the labelled bench fixture."""
import argparse
import csv
import math
import sys
from datetime import datetime, timezone
from pathlib import Path


def reading(line):
    fields = line.strip().split(",")
    if len(fields) != 3 or fields[0] != "SE1":
        raise ValueError("expected SE1,temperature_C,EC_uS_cm")
    temp, ec = map(float, fields[1:])
    if not (0 <= temp <= 60 and math.isfinite(ec) and 0 <= ec <= 200000):
        raise ValueError("outside instrument range")
    return temp, ec


def record(lines, writer, stream, source, sample, context=None):
    count = 0
    for line in lines:
        if line.startswith("#"):
            print(line.strip(), file=sys.stderr)
            continue
        try:
            temp, ec = reading(line)
        except ValueError as exc:
            print(f"Skipped reading: {exc}", file=sys.stderr)
            continue
        writer.writerow([datetime.now(timezone.utc).isoformat(), source, sample, temp, ec, *(context or {}).values()])
        stream.flush()
        count += 1
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--port", help="USB serial device, preferably /dev/serial/by-id/...")
    parser.add_argument("--output", required=True, type=Path, help="New CSV file")
    parser.add_argument("--sample", required=True, help="Sample or standard identifier")
    parser.add_argument("--trial-context", type=Path, help="Optional plot and method JSON")
    args = parser.parse_args()
    context = {}
    if args.trial_context:
        from trial_context import load_context
        try:
            context = load_context(args.trial_context)
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
    if args.demo:
        source = Path(__file__).with_name("demo.txt").open()
        lines = source
    else:
        import serial
        source = serial.Serial(args.port, 9600, timeout=5)
        def usb_lines():
            while True:
                line = source.readline()
                if line:
                    yield line.decode("ascii", "replace")
        lines = usb_lines()
    with source, args.output.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["utc", "source", "sample", "temperature_C", "EC25_uS_cm", *context])
        record(lines, writer, stream, "synthetic" if args.demo else "device", args.sample, context)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
