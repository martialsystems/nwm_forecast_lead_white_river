# Copyright (c) 2026 Martial Systems LLC
"""Daily Q at four gages: USGS and forecast, aligned on valid date."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np


@dataclass
class GagePack:
    dates: np.ndarray
    usgs_cfs: np.ndarray
    fcst_cfs: np.ndarray
    gage_ids: tuple[str, ...]
    source: str = "fixture"
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def n_days(self) -> int:
        return int(self.dates.shape[0])

    @property
    def n_gages(self) -> int:
        return int(self.usgs_cfs.shape[1])
