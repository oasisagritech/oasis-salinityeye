"""Record a SalinityEye USB stream or replay the labelled bench fixture."""
import argparse
import csv
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

# A Raspberry Pi whose clock battery is flat or missing can start with its clock in the past.
# Rows stamped with that time would be wrong, so live logging refuses to start until the clock
# reads later than this date (the release year of this logger).
EARLIEST_CLOCK = datetime(2026, 1, 1, tzinfo=timezone.utc)
CLOCK_NOT_SET = 3  # exit status; the systemd service retries until the clock is set


def reading(line):
    fields = line.strip().split(",")
    if len(fields) != 3 or fields[0] != "SE1":
        raise ValueError("expected SE1,temperature_C,EC_uS_cm")
    temp, ec = map(float, fields[1:])
    if not (0 <= temp <= 60 and math.isfinite(ec) and 0 <= ec <= 200000):
        raise ValueError("outside instrument range")
    return temp, ec


def clock_ok(now=None):
    return (now or datetime.now(timezone.utc)) >= EARLIEST_CLOCK


def output_path(output, output_dir, sample, now=None):
    """The --output file, or a new file named <sample>-<UTC start>.csv in --output-dir."""
    if output:
        return output
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%SZ")
    safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in sample)
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / f"{safe}-{stamp}.csv"


def record(lines, writer, stream, source, sample, context=None, limit=None):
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
        if limit is not None and count >= limit:
            break
    return count


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--port", help="USB serial device, preferably /dev/serial/by-id/...")
    out = parser.add_mutually_exclusive_group(required=True)
    out.add_argument("--output", type=Path, help="New CSV file")
    out.add_argument("--output-dir", type=Path, help="Folder for a new file named <sample>-<UTC start>.csv (used by the service)")
    parser.add_argument("--sample", required=True, help="Sample or standard identifier")
    parser.add_argument("--count", type=int, help="Stop after this many readings (10 per portion in a check)")
    parser.add_argument("--trial-context", type=Path, help="Optional plot and method JSON")
    args = parser.parse_args(argv)
    if args.count is not None and args.count < 1:
        parser.error("--count must be 1 or more")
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
        if not clock_ok():
            print(f"Clock reads {datetime.now(timezone.utc).isoformat()}, before {EARLIEST_CLOCK.date()}. "
                  "Set the time (README, section Clock) before logging.", file=sys.stderr)
            return CLOCK_NOT_SET
        import serial
        source = serial.Serial(args.port, 9600, timeout=5)
        def usb_lines():
            while True:
                line = source.readline()
                if line:
                    yield line.decode("ascii", "replace")
        lines = usb_lines()
    path = output_path(args.output, args.output_dir, args.sample)
    with source, path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["utc", "source", "sample", "temperature_C", "EC25_uS_cm", *context])
        record(lines, writer, stream, "synthetic" if args.demo else "device", args.sample, context, args.count)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        pass
