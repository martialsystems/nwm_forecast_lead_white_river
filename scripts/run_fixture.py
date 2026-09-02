#!/usr/bin/env python3
# Copyright (c) 2026 Martial Systems LLC
"""Stage 0 fixture. CI scores without NOAA. AnA path refused."""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO / "src")]

from nwmlead.pipeline import stage0_fixture  # noqa: E402


def main() -> int:
    dest = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "logs" / "stage0_fixture"
    report = stage0_fixture(dest)
    g = report["gages"][1]
    print(
        f"Nora fixture yesterday {g['skill']['persistence']['rmse_cfs']:.0f} "
        f"forecast {g['skill']['forecast']['rmse_cfs']:.0f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
