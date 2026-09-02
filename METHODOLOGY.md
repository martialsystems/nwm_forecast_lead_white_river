# Methodology: NWM medium-range +24 h versus USGS Q

Question: Does NWM short-range or medium-range forecast Q beat yesterday's USGS Q at Anderson, Nora, Indianapolis, and Centerton at a locked lead?

This is the forecast bar. AnA tm00 already beat yesterday (`4fdedca`); that does not count here. Frozen v2.1 science stays `fa2e315`.

## Stage 0 pin

Short-range `t12z` `f024` 404s on AWS `noaa-nwm-pds` (short-range ends at `f018`). Allowed alternate: medium-range member 1.

| Field | Pin |
|-------|-----|
| Product | `medium_range` mem1 |
| Cycle | `t12z` |
| Lead | 24 h (`f024`) |
| S3 key | `nwm.{issue}/medium_range_mem1/nwm.t12z.medium_range.channel_rt_1.f024.conus.nc` |
| Valid time | issue date + 1 calendar day, 12 UTC |

COMIDs cited from `fa2e315` / `4fdedca`: 18474953, 18476353, 18476879, 18477453.

## Window

Valid dates 2025-01-01 to 2026-08-31. Issue date is valid minus one day. 2024-12-31 issue 404s, so 2025-01-01 is a hole, not a fill. 2021-2024 stays out. Per-day 404 is a hole. Empty window stops. Do not fall back to AnA.

## Skill

Universe: days with USGS daily 00060 and a forecast at the locked lead. Persistence is lag-1 00060. RMSE, MAE, bias (forecast minus USGS). No residual Ridge. No feet.

## Figures

1. Nora hydrograph: USGS, yesterday, forecast. Caption: NWM medium_range +24 h, not AnA.
2. Four-gage RMSE bars: yesterday vs forecast. Caption: forecast lead.

## Claims

Allowed: NWM medium-range +24 h vs yesterday; not analysis_assim tm00; does not reverse fa2e315.

Banned: NWM now wins; AnA-as-forecast; mixing 1,316 into this table; flood warning; HAND/P; climate.
