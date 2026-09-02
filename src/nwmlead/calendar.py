# Copyright (c) 2026 Martial Systems LLC
"""Valid-time window. 2021-2024 stays out. 2026-09-01 stays out."""

from __future__ import annotations

from datetime import date, timedelta

from nwmlead.config import WINDOW_END, WINDOW_START, issue_date_for_valid
from nwmlead.errors import FetchError


def valid_days(
    *,
    start: date = WINDOW_START,
    end: date = WINDOW_END,
) -> list[date]:
    if start < WINDOW_START:
        raise FetchError(f"{start.isoformat()} is before 2025-01-01")
    if end > WINDOW_END:
        raise FetchError(f"{end.isoformat()} is after 2026-08-31")
    if end < start:
        raise FetchError("empty forecast window")
    out: list[date] = []
    d = start
    while d <= end:
        out.append(d)
        d += timedelta(days=1)
    return out


def require_valid_in_window(valid: date) -> date:
    if valid < WINDOW_START or valid > WINDOW_END:
        raise FetchError(
            f"valid {valid.isoformat()} is outside 2025-01-01 to 2026-08-31"
        )
    return valid


def issue_for(valid: date) -> date:
    require_valid_in_window(valid)
    return issue_date_for_valid(valid)
