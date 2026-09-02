# Copyright (c) 2026 Martial Systems LLC

from datetime import date

import pytest

from nwmlead.calendar import issue_for, valid_days
from nwmlead.errors import FetchError


def test_window_and_issue_lag() -> None:
    days = valid_days()
    assert days[0] == date(2025, 1, 1)
    assert days[-1] == date(2026, 8, 31)
    assert issue_for(date(2025, 1, 2)) == date(2025, 1, 1)
    with pytest.raises(FetchError):
        issue_for(date(2024, 12, 31))
    with pytest.raises(FetchError):
        valid_days(end=date(2026, 9, 1))
