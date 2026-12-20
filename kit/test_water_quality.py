"""Tests for water_quality.py. Run: python3 -m pytest kit -q"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import water_quality as wq  # noqa: E402


def test_fao_salinity_classes():
    assert wq.salinity_class(500) == wq.NONE
    assert wq.salinity_class(700) == wq.SLIGHT
    assert wq.salinity_class(3000) == wq.SLIGHT
    assert wq.salinity_class(3001) == wq.SEVERE


def test_tds_matches_fao_table_edges_and_stops_at_5_ds_m():
    assert wq.tds_estimate_mg_l(700) == pytest.approx(448)
    assert wq.tds_estimate_mg_l(3000) == pytest.approx(1920)
    assert wq.tds_estimate_mg_l(6000) is None


def test_salinity_ppt():
    assert wq.salinity_ppt(42914 * 1.2364) == pytest.approx(35, abs=0.05)
    assert wq.salinity_ppt(1413) < 1


def test_sar_and_infiltration():
    assert wq.sar(6, 3, 2) == pytest.approx(6 / (2.5 ** 0.5))
    # low-salt water with moderate SAR is a severe infiltration risk though its salinity is fine
    assert wq.infiltration_class(8, 400) == wq.SEVERE
    assert wq.infiltration_class(8, 2500) == wq.NONE
    assert wq.infiltration_class(2, 500) == wq.SLIGHT
    with pytest.raises(ValueError):
        wq.sar(1, 0, 0)


def test_ion_checks_and_report():
    lab = {"na_meq_l": 6.0, "ca_meq_l": 3.0, "mg_meq_l": 2.0, "chloride_meq_l": 5.0, "boron_mg_l": 0.5, "ph": 7.9}
    out = wq.ion_checks(lab, 1500)
    assert out["sodium_surface_irrigation"] == wq.SLIGHT
    assert out["chloride_surface_irrigation"] == wq.SLIGHT
    assert out["boron"] == wq.NONE
    assert out["ph"].startswith("normal")
    text = "\n".join(wq.report(1500, 10, "irrigation_water"))
    assert "EC alone cannot show them" in text
    soil = "\n".join(wq.report(1500, 10, "soil_extract_1_5"))
    assert "do not apply" in soil and "restriction" not in soil


def test_bad_values_are_refused():
    for bad in (-1, float("nan"), None):
        with pytest.raises(ValueError):
            wq.salinity_class(bad)


def test_reads_logger_csv(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("utc,source,sample,temperature_C,EC25_uS_cm\nt,device,s,25,1400\nt,device,s,25,1420\nt,device,s,25,1410\n")
    assert wq.read_ec(p) == (1410, 3, None)
    assert wq.main(["--csv", str(p), "--lab", str(Path(wq.__file__).with_name("example-lab.json"))]) == 0
