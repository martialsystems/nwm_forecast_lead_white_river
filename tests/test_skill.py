# Copyright (c) 2026 Martial Systems LLC

from nwmlead.config import LOCKED_ANA, LOCKED_V21, NORA_ID
from nwmlead.fixture import build_fixture
from nwmlead.skill import score_pack


def test_forecast_skill_has_no_ana_column() -> None:
    fit = score_pack(build_fixture())
    assert fit["v21_citation"] == LOCKED_V21
    assert fit["ana_citation"] == LOCKED_ANA
    assert fit["mixed_ana_column"] is False
    nora = next(g for g in fit["gages"] if g["id"] == NORA_ID)
    assert "forecast" in nora["skill"]
    assert "persistence" in nora["skill"]
    assert "ana" not in nora["skill"]
    assert "v21" not in nora["skill"]
