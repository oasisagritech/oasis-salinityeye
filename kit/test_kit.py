"""Tests for the logger options and the check rule. Run: python3 test_kit.py"""
import csv
import io
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kit_check  # noqa: E402
import logger  # noqa: E402


def portion_csv(folder, name, ecs, temp=25.0, source="device"):
    path = Path(folder, name)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["utc", "source", "sample", "temperature_C", "EC25_uS_cm"])
        for ec in ecs:
            w.writerow(["2026-12-17T10:00:00+00:00", source, "check-1413", temp, ec])
    return str(path)


class LoggerTest(unittest.TestCase):
    def test_count_stops_after_that_many_readings(self):
        lines = ["SE1,25.0,1400\n", "# comment\n", "bad\n"] + ["SE1,25.0,1410\n"] * 20
        out = io.StringIO()
        n = logger.record(iter(lines), csv.writer(out), out, "device", "s", limit=10)
        self.assertEqual(n, 10)
        self.assertEqual(len(out.getvalue().splitlines()), 10)

    def test_clock_before_release_year_is_refused(self):
        self.assertFalse(logger.clock_ok(datetime(1970, 1, 1, tzinfo=timezone.utc)))
        self.assertTrue(logger.clock_ok(datetime(2026, 12, 17, tzinfo=timezone.utc)))

    def test_output_dir_names_a_new_file_per_start(self):
        with tempfile.TemporaryDirectory() as d:
            now = datetime(2026, 12, 17, 9, 15, 2, tzinfo=timezone.utc)
            path = logger.output_path(None, Path(d, "data"), "inlet 01/a", now)
            self.assertEqual(path.name, "inlet_01_a-20261217T091502Z.csv")
            self.assertTrue(path.parent.is_dir())

    def test_demo_still_writes_three_rows(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d, "demo.csv")
            self.assertEqual(logger.main(["--demo", "--sample", "bench-demo", "--output", str(out)]), 0)
            self.assertEqual(len(out.read_text(encoding="utf-8").splitlines()), 4)


class CheckRuleTest(unittest.TestCase):
    def test_rule_numbers(self):
        self.assertEqual((kit_check.PORTIONS, kit_check.REPEATS, kit_check.PORTION_LIMIT, kit_check.TEMP_LIMIT), (3, 10, 5.0, 1.0))

    def test_same_limit_as_the_bench_analysis(self):
        analysis = HERE.parent / "paper" / "analysis.py"
        if not analysis.exists():
            self.skipTest("paper/ is only in the repository, not in the kit download")
        text = analysis.read_text(encoding="utf-8")
        self.assertIn(f"PORTION_LIMIT = {kit_check.PORTION_LIMIT}", text)

    def test_three_good_portions_pass(self):
        with tempfile.TemporaryDirectory() as d:
            files = [portion_csv(d, f"p{i}.csv", [1400 + i] * 10) for i in range(3)]
            code = kit_check.main([*files, "--reference", "1410", "1410", "1410", "--reference-temp", "25", "25.5", "24.2"])
            self.assertEqual(code, 0)

    def test_one_portion_off_by_six_percent_fails(self):
        with tempfile.TemporaryDirectory() as d:
            files = [portion_csv(d, "p1.csv", [1410] * 10), portion_csv(d, "p2.csv", [1410] * 10),
                     portion_csv(d, "p3.csv", [1495] * 10)]
            code = kit_check.main([*files, "--reference", "1410", "1410", "1410", "--reference-temp", "25", "25", "25"])
            self.assertEqual(code, 1)

    def test_temperature_gap_over_one_degree_fails(self):
        lines, passed = kit_check.score([(1410, 25.0)] * 3, [1410] * 3, [25.0, 25.0, 26.5])
        self.assertFalse(passed)
        self.assertIn("FAIL", lines[2])

    def test_nine_readings_are_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                kit_check.load(portion_csv(d, "p.csv", [1410] * 9))

    def test_demo_rows_are_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                kit_check.load(portion_csv(d, "p.csv", [1410] * 10, source="synthetic"))


if __name__ == "__main__":
    unittest.main()
