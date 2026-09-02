# Copyright (c) 2026 Martial Systems LLC
"""Stages 0-C. AnA is refused as the score file. Two figures max."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from nwmlead.calendar import valid_days
from nwmlead.claims import require_clean, require_paths_clean
from nwmlead.config import (
    CYCLE,
    FXX,
    GAGE_IDS,
    LEAD_HOURS,
    LOCKED_ANA,
    LOCKED_V21,
    NORA_ID,
    PRODUCT,
    QUESTION,
    WINDOW_END,
    WINDOW_START,
)
from nwmlead.errors import FetchError
from nwmlead.figure import write_two
from nwmlead.fixture import build_fixture
from nwmlead.forecast import (
    ana_url_for_valid,
    fetch_forecast_daily,
    require_forecast_key,
    align_pack,
)
from nwmlead.nwis import fetch_usgs_q
from nwmlead.skill import score_pack

from fcstforge.gate import require_bar, require_caption, require_mix, require_product, require_window


def _jsonable(report: dict[str, Any]) -> dict[str, Any]:
    skip = {"holdout", "mean_bias_cfs"}
    return {k: v for k, v in report.items() if k not in skip}


def _run(log_dir: Path, *, pack, fixture: bool, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    require_clean(QUESTION, source="question")
    require_product(is_forecast_product=True, is_analysis_assim=False, thread_id="run.product")
    require_window(in_window=True, outside_window=False, thread_id="run.window")
    require_mix(mixed_ana_column=False, mixed_v21_table=False, thread_id="run.mix")
    require_bar(persistence_is_bar=True, thread_id="run.bar")
    require_caption(
        says_forecast_lead=True,
        ana_captioned_as_forecast=False,
        thread_id="run.caption",
    )
    fit = score_pack(pack)
    paths = write_two(log_dir, fit=fit)
    log_dir.mkdir(parents=True, exist_ok=True)
    report: dict[str, Any] = {
        "stage": "0" if fixture else "C",
        "fixture": fixture,
        "question": QUESTION,
        "gage_ids": list(GAGE_IDS),
        "nora_id": NORA_ID,
        "n_days": pack.n_days,
        "source": pack.source,
        "product": PRODUCT,
        "cycle": CYCLE,
        "lead_hours": LEAD_HOURS,
        "fxx": FXX,
        "window_start": WINDOW_START.isoformat(),
        "window_end": WINDOW_END.isoformat(),
        "v21_citation": LOCKED_V21,
        "ana_citation": LOCKED_ANA,
        "mixed_ana_column": False,
        "mixed_v21_table": False,
        "gages": fit["gages"],
        "figures": [p.name for p in paths],
        "holdout": fit["holdout"],
    }
    if extra:
        report.update({k: v for k, v in extra.items() if k != "holdout"})
    name = "stage0_report.json" if fixture else "stage_c_report.json"
    payload = _jsonable(report)
    text = json.dumps(payload, indent=2, default=str) + "\n"
    (log_dir / name).write_text(text)
    require_paths_clean([log_dir / name])
    return report


def stage0_fixture(log_dir: Path) -> dict[str, Any]:
    try:
        require_forecast_key(ana_url_for_valid(WINDOW_START))
        raise FetchError("AnA path was accepted as the score file")
    except FetchError as exc:
        if "AnA" not in str(exc) and "refused" not in str(exc):
            raise
    return _run(log_dir, pack=build_fixture(), fixture=True)


def run_live(log_dir: Path, *, cache_dir: Path | None = None) -> dict[str, Any]:
    days = valid_days()
    usgs = fetch_usgs_q(start=WINDOW_START, end=WINDOW_END)
    fcst, counts = fetch_forecast_daily(
        start=WINDOW_START, end=WINDOW_END, cache_dir=cache_dir
    )
    pack = align_pack(dates=days, usgs=usgs, fcst=fcst)
    return _run(
        log_dir,
        pack=pack,
        fixture=False,
        extra={"n_attempted": counts["attempted"], "n_fetched": counts["fetched"], "n_holes": counts["holes"]},
    )
