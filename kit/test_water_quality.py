"""Tests for water_quality.py. Run: python3 test_water_quality.py (or pytest)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import water_quality as wq  # noqa: E402


class WaterQualityTests(unittest.TestCase):
    def test_fao_salinity_classes(self):
        self.assertEqual(wq.salinity_class(500), wq.NONE)
        self.assertEqual(wq.salinity_class(700), wq.SLIGHT)
        self.assertEqual(wq.salinity_class(3000), wq.SLIGHT)
        self.assertEqual(wq.salinity_class(3001), wq.SEVERE)

    def test_tds_matches_fao_table_edges_and_stops_at_5_ds_m(self):
        self.assertAlmostEqual(wq.tds_estimate_mg_l(700), 448)
        self.assertAlmostEqual(wq.tds_estimate_mg_l(3000), 1920)
        self.assertIsNone(wq.tds_estimate_mg_l(6000))

    def test_salinity_ppt(self):
        self.assertAlmostEqual(wq.salinity_ppt(42914 * 1.2364), 35, delta=0.05)
        self.assertLess(wq.salinity_ppt(1413), 1)

    def test_sar_and_infiltration(self):
        self.assertAlmostEqual(wq.sar(6, 3, 2), 6 / (2.5 ** 0.5))
        # low-salt water with moderate SAR is a severe infiltration risk though its salinity is fine
        self.assertEqual(wq.infiltration_class(8, 400), wq.SEVERE)
        self.assertEqual(wq.infiltration_class(8, 2500), wq.NONE)
        self.assertEqual(wq.infiltration_class(2, 500), wq.SLIGHT)
        with self.assertRaises(ValueError):
            wq.sar(1, 0, 0)

    def test_ion_checks_and_report(self):
        lab = {"na_meq_l": 6.0, "ca_meq_l": 3.0, "mg_meq_l": 2.0, "chloride_meq_l": 5.0, "boron_mg_l": 0.5, "ph": 7.9}
        out = wq.ion_checks(lab, 1500)
        self.assertEqual(out["sodium_surface_irrigation"], wq.SLIGHT)
        self.assertEqual(out["chloride_surface_irrigation"], wq.SLIGHT)
        self.assertEqual(out["boron"], wq.NONE)
        self.assertTrue(out["ph"].startswith("normal"))
        text = "\n".join(wq.report(1500, 10, "irrigation_water"))
        self.assertIn("EC alone cannot show them", text)
        soil = "\n".join(wq.report(1500, 10, "soil_extract_1_5"))
        self.assertIn("do not apply", soil)
        self.assertNotIn("restriction", soil)

    def test_zero_reading_is_zero_salinity(self):
        # PSS-78's constant term would otherwise report 0.01 ppt for no conductivity at all
        self.assertEqual(wq.salinity_ppt(0), 0.0)

    def test_sar_beyond_the_table_is_said_out_loud(self):
        high = wq.ion_checks({"na_meq_l": 200.0, "ca_meq_l": 3.0, "mg_meq_l": 2.0}, 1500)
        self.assertIn("above 40", high["sar_note"])
        ordinary = wq.ion_checks({"na_meq_l": 6.0, "ca_meq_l": 3.0, "mg_meq_l": 2.0}, 1500)
        self.assertNotIn("sar_note", ordinary)

    def test_bad_values_are_refused(self):
        for bad in (-1, float("nan"), None):
            with self.assertRaises(ValueError):
                wq.salinity_class(bad)

    def test_reads_logger_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "x.csv")
            p.write_text("utc,source,sample,temperature_C,EC25_uS_cm\nt,device,s,25,1400\nt,device,s,25,1420\nt,device,s,25,1410\n")
            self.assertEqual(wq.read_ec(p), (1410, 3, None))
            lab = Path(wq.__file__).with_name("example-lab.json")
            self.assertEqual(wq.main(["--csv", str(p), "--lab", str(lab)]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
