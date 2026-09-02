# Copyright (c) 2026 Martial Systems LLC

from pathlib import Path

from nwmlead.config import LEAD_HOURS, PRODUCT, QUESTION
from nwmlead.pipeline import stage0_fixture


def test_fixture_stage0_refuses_ana(tmp_path: Path) -> None:
    report = stage0_fixture(tmp_path)
    assert report["question"] == QUESTION
    assert report["product"] == PRODUCT
    assert report["lead_hours"] == LEAD_HOURS
    assert report["mixed_ana_column"] is False
    assert report["source"] == "fixture"
    assert (tmp_path / "hydrograph.png").is_file()
    assert (tmp_path / "rmse_bars.png").is_file()
    assert all("ana" not in g["skill"] for g in report["gages"])
