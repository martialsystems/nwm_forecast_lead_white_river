# White River NWM forecast lead

Does NWM short-range or medium-range forecast Q beat yesterday's USGS Q at Anderson, Nora, Indianapolis, and Centerton at a locked lead?

NWM medium-range mem1 +24 h (`t12z` `f024`, valid noon next day) beats yesterday at Nora, Indianapolis, and Centerton, and loses at Anderson. Science `e64b20b`. Short-range `f024` 404s on this archive. This is a forecast issued before the valid time, not `analysis_assim` tm00.

| Gage | Yesterday RMSE | Forecast RMSE | Bias (fcst − USGS) | n |
|------|---------------:|--------------:|-------------------:|--:|
| Anderson 03348000 | 813 | 962 | +11 | 604 |
| Nora 03351000 | 1,179 | 833 | +151 | 603 |
| Indianapolis 03353000 | 1,472 | 1,200 | +127 | 604 |
| Centerton 03354000 | 1,770 | 1,448 | -28 | 607 |

Fetched 607 / attempted 608. One hole: valid 2025-01-01 (issue 2024-12-31 404). Do not impute. Persistence is the bar.

Official names: White River at Anderson, IN; White River near Nora, IN; White River at Indianapolis, IN; White River near Centerton, IN. COMIDs 18474953, 18476353, 18476879, 18477453 cited from `fa2e315` and `4fdedca`.

Footnotes, not columns: v2.1 retro beat yesterday only at Anderson (`fa2e315`). AnA tm00 beat yesterday at all four on this window (`4fdedca`). That does not reverse `fa2e315` and does not count as this lead.

Parent v2.1: [![white_river_nwm_error](https://img.shields.io/badge/white__river__nwm__error-2e7d32?style=for-the-badge)](https://github.com/martialsystems/white_river_nwm_error)
Parent AnA: [![nwm_ana_2025_26](https://img.shields.io/badge/nwm__ana__2025__26-2e7d32?style=for-the-badge)](https://github.com/martialsystems/nwm_ana_2025_26)

![Figure 1. Nora forecast hydrograph](logs/live/hydrograph.png)

Figure 1. Nora: USGS Q, yesterday, NWM medium_range +24 h. Not AnA.

![Figure 2. RMSE bars](logs/live/rmse_bars.png)

Figure 2. Yesterday vs NWM medium_range +24 h RMSE. Forecast lead, not analysis.

Noon UTC `f024` versus daily mean 00060. 2021-2024 stays out.

## Stage 0 pin

| Field | Value |
|-------|-------|
| Product | `medium_range` mem1 |
| Cycle | `t12z` |
| Lead | 24 h (`f024`) |
| S3 | `nwm.{issue}/medium_range_mem1/nwm.t12z.medium_range.channel_rt_1.f024.conus.nc` |

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src:. python3 scripts/run_fixture.py logs/stage0_fixture
.venv/bin/python -m pytest tests -q
PYTHONPATH=src:. python3 scripts/run_live.py logs/live
```

Do not use stock `/usr/bin/python3 -m pytest`. Live exits 2 if the window is empty. Two figures max.

| File | Role |
|------|------|
| [METHODOLOGY.md](METHODOLOGY.md) | Locked contract |
| [AGENTS.md](AGENTS.md) | Agent rules |
| [CHECKLIST.md](CHECKLIST.md) | Operator list |
| `src/nwmlead/` | Forecast fetch, skill, figures |
| `fcstforge/` | GraphForge pin |

[![Open the research console](https://img.shields.io/badge/Open_the_research_console-2e7d32?style=for-the-badge)](https://martialsystems.github.io/indiana_wx_pages/)

Write-up: [![White River Q](https://img.shields.io/badge/White_River_Q-2e7d32?style=for-the-badge)](https://gist.github.com/martialsystems/1104e5e47b8a04006ec694d289d43639)
