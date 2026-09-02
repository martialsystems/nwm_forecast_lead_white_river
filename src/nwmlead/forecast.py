# Copyright (c) 2026 Martial Systems LLC
"""medium_range mem1 t12z f024. AnA and short_range f024 are refused as the score file."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np

from nwmlead.calendar import issue_for, valid_days
from nwmlead.config import (
    ANA_KEY,
    CMS_TO_CFS,
    COMIDS,
    FCST_HTTP,
    FCST_MIN_BYTES,
    FCST_S3,
    GAGES,
    PRODUCT,
    REPO_ROOT,
    SHORT_RANGE_F024_KEY,
)
from nwmlead.errors import FetchError
from nwmlead.http import head_bytes

NWM_MISSING = -999900
NWM_SCALE = 0.009999999776482582


def require_forecast_key(key: str) -> str:
    blob = key.lower()
    if "analysis_assim" in blob or "tm00" in blob:
        raise FetchError("AnA analysis_assim tm00 is refused as the forecast score file")
    if "short_range" in blob and "f024" in blob:
        raise FetchError("short_range f024 404s on this archive; not the locked product")
    if PRODUCT not in blob or "f024" not in blob:
        raise FetchError(f"score file is not {PRODUCT} f024: {key}")
    return key


def fcst_http(valid: date) -> str:
    issue = issue_for(valid)
    url = FCST_HTTP.format(issue=f"{issue:%Y%m%d}")
    require_forecast_key(url)
    return url


def fcst_s3(valid: date) -> str:
    issue = issue_for(valid)
    url = FCST_S3.format(issue=f"{issue:%Y%m%d}")
    require_forecast_key(url)
    return url


def ana_url_for_valid(valid: date) -> str:
    return "https://noaa-nwm-pds.s3.amazonaws.com/" + ANA_KEY.format(day=f"{valid:%Y%m%d}")


def short_range_f024_url(issue: date) -> str:
    return "https://noaa-nwm-pds.s3.amazonaws.com/" + SHORT_RANGE_F024_KEY.format(
        issue=f"{issue:%Y%m%d}"
    )


def _extract_raw(valid: date) -> dict[int, float]:
    import fsspec
    import h5netcdf

    url = fcst_s3(valid)
    require_forecast_key(url)
    fs = fsspec.filesystem("s3", anon=True)
    try:
        with fs.open(url, "rb") as fh:
            with h5netcdf.File(fh, "r") as ds:
                if "streamflow" not in ds.variables or "feature_id" not in ds.variables:
                    raise FetchError(f"forecast file missing streamflow/feature_id: {url}")
                feat = np.asarray(ds["feature_id"][:], dtype=np.int64)
                sf = ds["streamflow"]
                scale = float(sf.attrs.get("scale_factor", NWM_SCALE))
                out: dict[int, float] = {}
                for c in COMIDS:
                    hits = np.where(feat == int(c))[0]
                    if hits.size == 0:
                        raise FetchError(f"forecast has no feature_id {c} on {valid.isoformat()}")
                    raw = int(np.asarray(sf[int(hits[0])]))
                    if raw == NWM_MISSING:
                        raise FetchError(
                            f"forecast streamflow missing for {c} on {valid.isoformat()}"
                        )
                    out[int(c)] = float(raw) * scale * CMS_TO_CFS
                return out
    except FetchError:
        raise
    except Exception as exc:  # noqa: BLE001
        raise FetchError(f"forecast extract failed {valid.isoformat()}: {exc}") from exc


def extract_valid(
    valid: date,
    *,
    cache_dir: Path | None = None,
    head_fn=None,
    skip_head: bool = False,
) -> dict[int, float] | None:
    """Return COMID cfs, or None on 404 (a hole, not an AnA fill)."""
    dest_dir = cache_dir if cache_dir is not None else REPO_ROOT / "data" / "interim" / "fcst"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{valid:%Y%m%d}.json"
    if dest.is_file():
        blob = json.loads(dest.read_text(encoding="utf-8"))
        return {int(k): float(v) for k, v in blob.items()}
    url = fcst_http(valid)
    if not skip_head:
        fn = head_fn or head_bytes
        try:
            n = int(fn(url))
        except FetchError as exc:
            if "404" in str(exc):
                return None
            raise
        if n < FCST_MIN_BYTES:
            raise FetchError(f"forecast file too small ({n} bytes) for {valid.isoformat()}")
    raw = _extract_raw(valid)
    dest.write_text(json.dumps({str(k): v for k, v in raw.items()}) + "\n", encoding="utf-8")
    return raw


def fetch_forecast_daily(
    *,
    start: date,
    end: date,
    cache_dir: Path | None = None,
    head_fn=None,
    extract_fn=None,
    workers: int = 8,
) -> tuple[dict[int, dict[np.datetime64, float]], dict[str, int]]:
    from concurrent.futures import ThreadPoolExecutor, as_completed

    days = valid_days(start=start, end=end)
    getter = extract_fn or (
        lambda d: extract_valid(d, cache_dir=cache_dir, head_fn=head_fn, skip_head=False)
    )
    by_day: dict[date, dict[int, float] | None] = {}
    with ThreadPoolExecutor(max_workers=max(1, int(workers))) as pool:
        futs = {pool.submit(getter, day): day for day in days}
        done = 0
        for fut in as_completed(futs):
            day = futs[fut]
            by_day[day] = fut.result()
            done += 1
            if done == 1 or done % 50 == 0 or done == len(days):
                print(f"fcst {done}/{len(days)} {day.isoformat()}", flush=True)
    out: dict[int, dict[np.datetime64, float]] = {int(c): {} for c in COMIDS}
    n_ok = 0
    n_hole = 0
    for day in days:
        rec = by_day[day]
        if rec is None:
            n_hole += 1
            continue
        stamp = np.datetime64(day.isoformat())
        for c in COMIDS:
            if int(c) not in rec:
                raise FetchError(f"forecast day {day.isoformat()} missing COMID {c}")
            out[int(c)][stamp] = float(rec[int(c)])
        n_ok += 1
    counts = {"attempted": len(days), "fetched": n_ok, "holes": n_hole}
    if n_ok == 0:
        raise FetchError("forecast window is empty; do not fall back to AnA")
    return out, counts


def align_pack(
    *,
    dates: list[date],
    usgs: dict[str, dict[np.datetime64, float]],
    fcst: dict[int, dict[np.datetime64, float]],
):
    from nwmlead.config import GAGE_IDS
    from nwmlead.pack import GagePack

    stamps = [np.datetime64(d.isoformat()) for d in dates]
    n = len(stamps)
    q = np.full((n, len(GAGE_IDS)), np.nan, dtype=float)
    f = np.full((n, len(GAGE_IDS)), np.nan, dtype=float)
    for g, gage in enumerate(GAGES):
        gid = str(gage["id"])
        cid = int(gage["comid"])
        for i, stamp in enumerate(stamps):
            if stamp in usgs.get(gid, {}):
                q[i, g] = usgs[gid][stamp]
            if stamp in fcst.get(cid, {}):
                f[i, g] = fcst[cid][stamp]
    return GagePack(
        dates=np.asarray(stamps),
        usgs_cfs=q,
        fcst_cfs=f,
        gage_ids=GAGE_IDS,
        source="medium_range_p24",
    )
