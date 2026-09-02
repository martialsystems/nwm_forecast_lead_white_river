# Copyright (c) 2026 Martial Systems LLC

import pytest

from nwmlead.claims import require_clean, require_forecast_table, scan_text
from nwmlead.errors import ClaimBanError, MixColumnError


def test_allowed_and_banned() -> None:
    assert scan_text("NWM medium-range +24 h vs yesterday") == []
    assert "nwm_now_wins" in scan_text("NWM now wins on the White River")
    assert "ana_as_forecast" in scan_text("AnA is a forecast")
    with pytest.raises(ClaimBanError):
        require_clean("flood warning", source="t")


def test_forecast_table_rejects_ana_and_v21_cells() -> None:
    good = "| Gage | Yesterday RMSE | Forecast RMSE |\n| Nora | 900 | 1100 |\n"
    require_forecast_table(good, source="t")
    with pytest.raises(MixColumnError):
        require_forecast_table(
            "| Gage | Yesterday RMSE | AnA RMSE |\n| Nora | 900 | 301 |\n", source="t"
        )
    with pytest.raises(MixColumnError):
        require_forecast_table(
            "| Gage | Yesterday RMSE | Forecast RMSE |\n| Nora | 1,243 | 1,316 |\n",
            source="t",
        )
