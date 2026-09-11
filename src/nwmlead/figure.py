# Copyright (c) 2026 Martial Systems LLC
"""Two figures: Nora hydrograph, then yesterday vs forecast RMSE bars."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from nwmlead.claims import require_clean
from nwmlead.config import GAGES, LEAD_HOURS, MAX_FIGURES, NORA_ID, PRODUCT
from nwmlead.errors import FigureCapError


def _cap(n: int) -> None:
    if n > MAX_FIGURES:
        raise FigureCapError(f"this tree stops at {MAX_FIGURES} figures")


def _fmt_cfs(v: float) -> str:
    return f"{int(round(float(v))):,}"


def write_hydrograph(dest: Path, *, fit: dict[str, Any], title: str, subtitle: str) -> Path:
    require_clean(title, source="fig1_title")
    require_clean(subtitle, source="fig1_sub")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt

    ho = fit["holdout"]
    dates = [datetime.strptime(str(x)[:10], "%Y-%m-%d") for x in ho["dates"]]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.plot(dates, ho["usgs_cfs"], color="#222222", lw=1.4, label="USGS Q")
    ax.plot(dates, ho["persistence_cfs"], color="#7a7a7a", lw=1.0, ls="--", label="yesterday")
    ax.plot(dates, ho["fcst_cfs"], color="#1b6ca8", lw=1.2, label=f"{PRODUCT} +{LEAD_HOURS} h")
    ax.set_ylabel("discharge (cfs)")
    ax.set_title(title, fontsize=10)
    ax.legend(loc="upper left", fontsize=7, frameon=False, ncol=3)
    ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    fig.text(0.5, 0.02, subtitle, ha="center", fontsize=8)
    fig.subplots_adjust(bottom=0.16, top=0.88, left=0.12, right=0.98)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest, dpi=130)
    plt.close(fig)
    return dest


def write_rmse_bars(dest: Path, *, fit: dict[str, Any], title: str, subtitle: str) -> Path:
    require_clean(title, source="fig2_title")
    require_clean(subtitle, source="fig2_sub")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = [str(g["name"]) for g in GAGES]
    pers = [float(row["skill"]["persistence"]["rmse_cfs"]) for row in fit["gages"]]
    fcst = [float(row["skill"]["forecast"]["rmse_cfs"]) for row in fit["gages"]]
    x = np.arange(len(names))
    w = 0.38
    fig, ax = plt.subplots(figsize=(6.8, 4.0))
    c0 = ax.bar(x - w / 2, pers, w, color="#7a7a7a", label="yesterday")
    c1 = ax.bar(x + w / 2, fcst, w, color="#1b6ca8", label=f"{PRODUCT} +{LEAD_HOURS} h")
    ax.bar_label(c0, labels=[_fmt_cfs(v) for v in pers], fontsize=7, padding=2)
    ax.bar_label(c1, labels=[_fmt_cfs(v) for v in fcst], fontsize=7, padding=2)
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=9)
    ax.set_ylabel("RMSE (cfs)")
    hi = max(max(pers), max(fcst)) if names else 1.0
    ax.set_ylim(0, hi * 1.20)
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=7, frameon=False)
    fig.text(0.5, 0.03, subtitle, ha="center", fontsize=8)
    fig.subplots_adjust(bottom=0.16, top=0.88, left=0.16, right=0.98)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(dest, dpi=130)
    plt.close(fig)
    return dest


def write_two(log_dir: Path, *, fit: dict[str, Any]) -> list[Path]:
    log_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    if fit.get("holdout"):
        paths.append(
            write_hydrograph(
                log_dir / "hydrograph.png",
                fit=fit,
                title=f"{NORA_ID} Nora: USGS, yesterday, NWM {PRODUCT} +{LEAD_HOURS} h",
                subtitle=f"NWM {PRODUCT} +{LEAD_HOURS} h, not AnA. Persistence is yesterday 00060. cfs, not feet.",
            )
        )
    paths.append(
        write_rmse_bars(
            log_dir / "rmse_bars.png",
            fit=fit,
            title=f"Yesterday vs NWM {PRODUCT} +{LEAD_HOURS} h RMSE",
            subtitle=f"Forecast lead +{LEAD_HOURS} h. Not analysis_assim tm00.",
        )
    )
    _cap(len(paths))
    return paths
