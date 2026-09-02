# Copyright (c) 2026 Martial Systems LLC
"""Forecast versus lag-1 00060. Persistence is the bar. No AnA column."""

from __future__ import annotations

from typing import Any

import numpy as np

from nwmlead.config import GAGE_IDS, LEAD_HOURS, LOCKED_ANA, LOCKED_V21, NORA_ID, PRODUCT
from nwmlead.pack import GagePack


def rmse(y: np.ndarray, yhat: np.ndarray) -> float:
    err = np.asarray(y, dtype=float) - np.asarray(yhat, dtype=float)
    ok = np.isfinite(err)
    if not ok.any():
        return float("nan")
    e = err[ok]
    return float(np.sqrt(np.mean(e * e)))


def mae(y: np.ndarray, yhat: np.ndarray) -> float:
    err = np.abs(np.asarray(y, dtype=float) - np.asarray(yhat, dtype=float))
    ok = np.isfinite(err)
    if not ok.any():
        return float("nan")
    return float(np.mean(err[ok]))


def _skill(y: np.ndarray, yhat: np.ndarray) -> dict[str, float]:
    return {"rmse_cfs": rmse(y, yhat), "mae_cfs": mae(y, yhat)}


def _lag1(arr: np.ndarray) -> np.ndarray:
    out = np.full(arr.shape, np.nan, dtype=float)
    out[1:] = np.asarray(arr, dtype=float)[:-1]
    return out


def score_pack(pack: GagePack) -> dict[str, Any]:
    usgs = np.asarray(pack.usgs_cfs, dtype=float)
    fcst = np.asarray(pack.fcst_cfs, dtype=float)
    pers = _lag1(usgs)
    ok = np.isfinite(usgs) & np.isfinite(fcst) & np.isfinite(pers)
    per_gage: list[dict[str, Any]] = []
    mean_bias = np.full(pack.n_gages, np.nan)
    for g, gid in enumerate(GAGE_IDS):
        ho = ok[:, g]
        if int(ho.sum()) < 2:
            raise ValueError(f"no comparable forecast/USGS rows for {gid}")
        y_ho, f_ho, p_ho = usgs[ho, g], fcst[ho, g], pers[ho, g]
        pers_s = _skill(y_ho, p_ho)
        fcst_s = _skill(y_ho, f_ho)
        per_gage.append(
            {
                "id": gid,
                "n_days": int(ho.sum()),
                "skill": {"persistence": pers_s, "forecast": fcst_s},
                "bias_cfs": float(np.nanmean(f_ho - y_ho)),
                "forecast_beats_persistence": bool(fcst_s["rmse_cfs"] < pers_s["rmse_cfs"]),
            }
        )
        mean_bias[g] = per_gage[-1]["bias_cfs"]
        if "ana" in per_gage[-1]["skill"] or "v21" in per_gage[-1]["skill"]:
            raise ValueError("AnA/v2.1 leaked into forecast skill")
    nora = GAGE_IDS.index(NORA_ID)
    ho = ok[:, nora]
    return {
        "gages": per_gage,
        "mean_bias_cfs": mean_bias,
        "source": pack.source,
        "product": PRODUCT,
        "lead_hours": LEAD_HOURS,
        "v21_citation": LOCKED_V21,
        "ana_citation": LOCKED_ANA,
        "mixed_ana_column": False,
        "mixed_v21_table": False,
        "holdout": {
            "dates": pack.dates[ho],
            "usgs_cfs": usgs[ho, nora],
            "fcst_cfs": fcst[ho, nora],
            "persistence_cfs": pers[ho, nora],
        },
    }
