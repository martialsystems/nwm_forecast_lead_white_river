# Copyright (c) 2026 Martial Systems LLC
"""Call sites for the five refuse laws."""

from __future__ import annotations

from typing import Any

from fcstforge._bootstrap import ensure_paths

ensure_paths()

from graphforge.product_law import require_law

from fcstforge.graphs.caption import build_graph as build_caption
from fcstforge.graphs.no_mix import build_graph as build_mix
from fcstforge.graphs.persistence_bar import build_graph as build_bar
from fcstforge.graphs.product import build_graph as build_product
from fcstforge.graphs.window import build_graph as build_window


def _run(build, law_id: str, state: dict[str, Any], thread_id: str) -> None:
    require_law(
        build(),
        state,
        allow_decisions=["allow"],
        law_id=law_id,
        thread_id=thread_id,
        raise_error=True,
    )


def require_product(**flags: Any) -> None:
    thread_id = str(flags.pop("thread_id", "fcst_product"))
    state = {"is_forecast_product": False, "is_analysis_assim": True}
    state.update(flags)
    _run(build_product, "fcst.product", state, thread_id)


def require_window(**flags: Any) -> None:
    thread_id = str(flags.pop("thread_id", "fcst_window"))
    state = {"in_window": False, "outside_window": True}
    state.update(flags)
    _run(build_window, "fcst.window", state, thread_id)


def require_mix(**flags: Any) -> None:
    thread_id = str(flags.pop("thread_id", "fcst_mix"))
    state = {"mixed_ana_column": True, "mixed_v21_table": True}
    state.update(flags)
    _run(build_mix, "fcst.no_mix", state, thread_id)


def require_bar(**flags: Any) -> None:
    thread_id = str(flags.pop("thread_id", "fcst_bar"))
    state = {"persistence_is_bar": False}
    state.update(flags)
    _run(build_bar, "fcst.persistence_bar", state, thread_id)


def require_caption(**flags: Any) -> None:
    thread_id = str(flags.pop("thread_id", "fcst_caption"))
    state = {"says_forecast_lead": False, "ana_captioned_as_forecast": True}
    state.update(flags)
    _run(build_caption, "fcst.caption", state, thread_id)
