# Agent notes: nwm_forecast_lead_white_river

Public GitHub. MITNC-1.0. Question: Does NWM short-range or medium-range forecast Q beat yesterday's USGS Q at Anderson, Nora, Indianapolis, and Centerton at a locked lead?

Locked product: `medium_range` mem1 `t12z` `f024` (+24 h). Short-range `f024` 404s. Do not score AnA tm00 here. Do not restamp `fa2e315` or `4fdedca`. Persistence is the bar. Do not put AnA or v2.1 RMSE in this table. Do not read `p_sfha` or HAND. Pages stay off. Calumet FIM stays closed.

## GraphForge

Pin is `fcstforge/`. Five laws: forecast product not analysis_assim; window pin; no AnA/v2.1 columns; persistence bar; caption says forecast + lead hours.

## Verify

`python3 ~/agent_laws_verify_before_done/vbd_gate.py check --app-root . --claim-done`

`vbd.runtime.json` runs `.venv/bin/python -m pytest`, `scripts/run_fixture.py`, and `fcstforge/scripts/sanity_fcstforge.py`.
