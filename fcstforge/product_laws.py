# Copyright (c) 2026 Martial Systems LLC
"""Five refuse laws. Verify-before-done is the finish gate."""

from __future__ import annotations

from typing import Any


def laws() -> list[dict[str, Any]]:
    from fcstforge.graphs.caption import build_graph as caption
    from fcstforge.graphs.no_mix import build_graph as no_mix
    from fcstforge.graphs.persistence_bar import build_graph as persistence_bar
    from fcstforge.graphs.product import build_graph as product
    from fcstforge.graphs.window import build_graph as window

    return [
        {
            "id": "fcst.product",
            "build": product,
            "state": {"is_forecast_product": True, "is_analysis_assim": False},
            "allow_decisions": ["allow"],
        },
        {
            "id": "fcst.window",
            "build": window,
            "state": {"in_window": True, "outside_window": False},
            "allow_decisions": ["allow"],
        },
        {
            "id": "fcst.no_mix",
            "build": no_mix,
            "state": {"mixed_ana_column": False, "mixed_v21_table": False},
            "allow_decisions": ["allow"],
        },
        {
            "id": "fcst.persistence_bar",
            "build": persistence_bar,
            "state": {"persistence_is_bar": True},
            "allow_decisions": ["allow"],
        },
        {
            "id": "fcst.caption",
            "build": caption,
            "state": {"says_forecast_lead": True, "ana_captioned_as_forecast": False},
            "allow_decisions": ["allow"],
        },
    ]
