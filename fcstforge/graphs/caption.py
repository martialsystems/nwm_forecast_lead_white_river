# Copyright (c) 2026 Martial Systems LLC
"""Refuse missing forecast+lead caption; AnA-as-forecast stays banned."""

from __future__ import annotations

from typing import Any

from fcstforge.graphs._common import binary_graph


def _evaluate(state: dict[str, Any]) -> dict[str, Any]:
    violations: list[str] = []
    if not bool(state.get("says_forecast_lead")):
        violations.append("caption_missing_forecast_lead")
    if bool(state.get("ana_captioned_as_forecast")):
        violations.append("ana_captioned_as_forecast")
    return {
        "violations": violations,
        "events": [
            {"node": "evaluate", "ok": len(violations) == 0, "violations": list(violations)}
        ],
    }


def build_graph():
    return binary_graph(
        name="fcst.caption",
        evaluate=_evaluate,
        extra=[("says_forecast_lead", False), ("ana_captioned_as_forecast", True)],
    )
