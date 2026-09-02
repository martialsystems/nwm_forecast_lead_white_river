# Copyright (c) 2026 Martial Systems LLC
"""Refuse analysis_assim as the score file."""

from __future__ import annotations

from typing import Any

from fcstforge.graphs._common import binary_graph


def _evaluate(state: dict[str, Any]) -> dict[str, Any]:
    violations: list[str] = []
    if not bool(state.get("is_forecast_product")):
        violations.append("score_file_not_forecast")
    if bool(state.get("is_analysis_assim")):
        violations.append("ana_used_as_forecast")
    return {
        "violations": violations,
        "events": [
            {"node": "evaluate", "ok": len(violations) == 0, "violations": list(violations)}
        ],
    }


def build_graph():
    return binary_graph(
        name="fcst.product",
        evaluate=_evaluate,
        extra=[("is_forecast_product", False), ("is_analysis_assim", True)],
    )
