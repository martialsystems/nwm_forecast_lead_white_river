# Copyright (c) 2026 Martial Systems LLC

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from fcstforge._bootstrap import ensure_paths

ensure_paths()

from graphforge.product_law import LawBlockedError

from fcstforge.gate import require_bar, require_caption, require_mix, require_product, require_window
from fcstforge.product_laws import laws


def test_product_refuses_ana() -> None:
    require_product(is_forecast_product=True, is_analysis_assim=False, thread_id="t.p.ok")
    with pytest.raises(LawBlockedError):
        require_product(thread_id="t.p.default")
    with pytest.raises(LawBlockedError):
        require_product(is_forecast_product=True, is_analysis_assim=True, thread_id="t.p.ana")


def test_mix_caption_bar_window() -> None:
    require_mix(mixed_ana_column=False, mixed_v21_table=False, thread_id="t.m.ok")
    with pytest.raises(LawBlockedError):
        require_mix(thread_id="t.m.default")
    require_bar(persistence_is_bar=True, thread_id="t.b.ok")
    require_caption(says_forecast_lead=True, ana_captioned_as_forecast=False, thread_id="t.c.ok")
    with pytest.raises(LawBlockedError):
        require_caption(thread_id="t.c.default")
    require_window(in_window=True, outside_window=False, thread_id="t.w.ok")


def test_five_laws() -> None:
    ids = {row["id"] for row in laws()}
    assert ids == {
        "fcst.product",
        "fcst.window",
        "fcst.no_mix",
        "fcst.persistence_bar",
        "fcst.caption",
    }
