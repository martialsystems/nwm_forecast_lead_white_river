# Copyright (c) 2026 Martial Systems LLC
"""Refuse AnA or v2.1 columns in the forecast table."""

from __future__ import annotations

from typing import Any

from fcstforge.graphs._common import binary_graph


def _evaluate(state: dict[str, Any]) -> dict[str, Any]:
    violations: list[str] = []
    if bool(state.get("mixed_ana_column")):
        violations.append("ana_column_in_forecast_table")
    if bool(state.get("mixed_v21_table")):
        violations.append("v21_column_in_forecast_table")
    return {
        "violations": violations,
        "events": [
            {"node": "evaluate", "ok": len(violations) == 0, "violations": list(violations)}
        ],
    }


def build_graph():
    return binary_graph(
        name="fcst.no_mix",
        evaluate=_evaluate,
        extra=[("mixed_ana_column", True), ("mixed_v21_table", True)],
    )
