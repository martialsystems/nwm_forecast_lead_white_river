# Copyright (c) 2026 Martial Systems LLC

from datetime import date

import pytest

from nwmlead.config import WINDOW_START
from nwmlead.errors import FetchError
from nwmlead.forecast import ana_url_for_valid, fcst_http, require_forecast_key, short_range_f024_url


def test_ana_path_refused() -> None:
    with pytest.raises(FetchError, match="AnA"):
        require_forecast_key(ana_url_for_valid(WINDOW_START))
    with pytest.raises(FetchError, match="AnA"):
        require_forecast_key(
            "s3://noaa-nwm-pds/nwm.20250101/analysis_assim/nwm.t12z.analysis_assim.channel_rt.tm00.conus.nc"
        )


def test_short_range_f024_refused() -> None:
    with pytest.raises(FetchError, match="short_range"):
        require_forecast_key(short_range_f024_url(date(2025, 1, 1)))


def test_locked_medium_range_key() -> None:
    url = fcst_http(date(2025, 1, 2))
    assert "medium_range_mem1" in url
    assert "f024" in url
    assert "t12z" in url
    assert "20250101" in url
    require_forecast_key(url)
