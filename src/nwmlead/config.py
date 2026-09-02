# Copyright (c) 2026 Martial Systems LLC
"""Locked medium-range +24 h. Short-range f024 404s. Do not restamp AnA or v2.1."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

QUESTION = (
    "Does NWM short-range or medium-range forecast Q beat yesterday's USGS Q "
    "at Anderson, Nora, Indianapolis, and Centerton at a locked lead?"
)
# Cited from white_river_nwm_error fa2e315 and nwm_ana_2025_26 4fdedca. Do not invent.
GAGES: tuple[dict[str, str | int], ...] = (
    {
        "id": "03348000",
        "name": "Anderson",
        "official": "White River at Anderson, IN",
        "comid": 18474953,
    },
    {
        "id": "03351000",
        "name": "Nora",
        "official": "White River near Nora, IN",
        "comid": 18476353,
    },
    {
        "id": "03353000",
        "name": "Indianapolis",
        "official": "White River at Indianapolis, IN",
        "comid": 18476879,
    },
    {
        "id": "03354000",
        "name": "Centerton",
        "official": "White River near Centerton, IN",
        "comid": 18477453,
    },
)
NORA_ID = "03351000"
GAGE_IDS = tuple(str(g["id"]) for g in GAGES)
COMIDS = tuple(int(g["comid"]) for g in GAGES)
COMID_SOURCE = ("fa2e315", "4fdedca")
LOCKED_V21 = "fa2e315"
LOCKED_ANA = "4fdedca"
WINDOW_START = date(2025, 1, 1)
WINDOW_END = date(2026, 8, 31)
# Stage 0 pin: short_range f024 404s on this archive. Allowed alternate.
PRODUCT = "medium_range"
MEMBER = "mem1"
CYCLE = "t12z"
LEAD_HOURS = 24
FXX = "f024"
# Issue t12z + 24 h = next calendar day 12 UTC (same clock as AnA tm00).
VALID_LAG_DAYS = 1
FCST_KEY = (
    "nwm.{issue}/medium_range_mem1/nwm.t12z.medium_range.channel_rt_1.f024.conus.nc"
)
FCST_HTTP = "https://noaa-nwm-pds.s3.amazonaws.com/" + FCST_KEY
FCST_S3 = "s3://noaa-nwm-pds/" + FCST_KEY
SHORT_RANGE_F024_KEY = (
    "nwm.{issue}/short_range/nwm.t12z.short_range.channel_rt.f024.conus.nc"
)
ANA_KEY = "nwm.{day}/analysis_assim/nwm.t12z.analysis_assim.channel_rt.tm00.conus.nc"
FCST_MIN_BYTES = 1_000_000
MAX_FIGURES = 2
CMS_TO_CFS = 35.314666212661
USER_AGENT = "MartialSystemsResearch/nwm_forecast_lead_white_river"
NWIS_DV_URL = (
    "https://waterservices.usgs.gov/nwis/dv/?format=json&sites={site}"
    "&startDT={start}&endDT={end}&parameterCd={code}&siteStatus=all"
)
V21_RMSE_TOKENS = (
    "1,243",
    "1,316",
    "1,450",
    "1,994",
    "1,795",
    "2,414",
    "676",
    "488",
)
ANA_RMSE_TOKENS = ("252", "301", "559", "622")
INDEX_GIST = "https://gist.github.com/martialsystems/66b896b0a4a0b8cba2b478aef64312f3"
HYDRO_GIST = "https://gist.github.com/martialsystems/1104e5e47b8a04006ec694d289d43639"
V21_REPO = "https://github.com/martialsystems/white_river_nwm_error"
ANA_REPO = "https://github.com/martialsystems/nwm_ana_2025_26"
REPO_ROOT = Path(__file__).resolve().parents[2]


def issue_date_for_valid(valid: date) -> date:
    return valid - timedelta(days=VALID_LAG_DAYS)
