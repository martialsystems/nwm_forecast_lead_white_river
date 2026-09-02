# Copyright (c) 2026 Martial Systems LLC
"""Fail closed: this table is a forecast lead, not AnA and not v2.1."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

from nwmlead.config import ANA_RMSE_TOKENS, V21_RMSE_TOKENS
from nwmlead.errors import ClaimBanError, MixColumnError

_BANS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("casualty", re.compile(r"\b(deaths?|fatalit(?:y|ies)|casualt(?:y|ies)|killed)\b", re.I)),
    ("climate", re.compile(r"\b(cmip\d*|downscal(?:e|ed|ing)|gcm)\b", re.I)),
    ("par", re.compile(r"\b(lives|people|population)\s+at\s+risk\b", re.I)),
    ("p100", re.compile(r"\b100-year\s+exceedance\b", re.I)),
    ("p_forecast", re.compile(r"\bP\(sfha\s*\|\s*hydro\)\s+is\s+(?:a\s+)?(?:flood\s+)?forecast\b", re.I)),
    ("hand_firm", re.compile(r"\bHAND (?:mask|wet(?: area)?|bathtub) is (?:a |the )?FIRM\b", re.I)),
    ("flood_warning", re.compile(r"\bflood warning\b|\bemergency forecast\b", re.I)),
    ("nwm_now_wins", re.compile(r"\bNWM now wins\b", re.I)),
    ("ana_as_forecast", re.compile(r"\bAnA is (?:a |the )?(?:flood )?forecast\b", re.I)),
    ("p_sfha", re.compile(r"\bp_sfha\b", re.I)),
)


def scan_text(text: str) -> list[str]:
    hits = [name for name, pat in _BANS if pat.search(text or "")]
    if "\u2014" in (text or ""):
        hits.append("em_dash")
    return hits


def require_clean(text: str, *, source: str) -> None:
    hits = scan_text(text)
    if hits:
        raise ClaimBanError(f"{source}: banned claims {hits}")


def require_forecast_table(text: str, *, source: str) -> None:
    start = text.find("| Gage |")
    if start < 0:
        return
    end = text.find("\n## ", start)
    block = text[start : end if end > 0 else start + 2500]
    header = block.split("\n", 1)[0]
    if re.search(r"\bAnA\b", header) or re.search(r"v2\.1", header, re.I):
        raise MixColumnError(f"{source}: forecast table header mixed AnA or v2.1")
    for tok in V21_RMSE_TOKENS + ANA_RMSE_TOKENS:
        if f"| {tok} |" in block or f"|{tok}|" in block:
            raise MixColumnError(f"{source}: forecast table contains locked RMSE token {tok}")


def require_paths_clean(paths: Iterable[Path]) -> None:
    for path in paths:
        if path.is_file():
            require_clean(path.read_text(encoding="utf-8"), source=str(path))
