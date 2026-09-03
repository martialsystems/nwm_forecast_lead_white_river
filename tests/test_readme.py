# Copyright (c) 2026 Martial Systems LLC

from pathlib import Path

from nwmlead.claims import require_forecast_table, scan_text
from nwmlead.config import ANA_REPO, HYDRO_GIST, LOCKED_ANA, LOCKED_V21, QUESTION, V21_REPO

REPO = Path(__file__).resolve().parents[1]


def test_readme_opens_with_the_question() -> None:
    text = (REPO / "README.md").read_text(encoding="utf-8")
    body = "\n".join(text.splitlines()[1:]).lstrip()
    assert body.startswith(QUESTION)
    assert "medium_range" in text
    assert "+24 h" in text or "+24" in text
    assert "f024" in text
    assert "962" in text
    assert "833" in text
    assert "NWM now wins" not in text
    assert "1,316" not in text
    assert LOCKED_V21 in text
    assert LOCKED_ANA in text
    assert V21_REPO in text
    assert ANA_REPO in text
    assert "Research index: https://gist.github.com/martialsystems/66b896b0a4a0b8cba2b478aef64312f3" in text
    assert "Open_the_research_console" not in text
    assert "66b896b0a4a0b8cba2b478aef64312f3" in text
    assert "NWM v2.1 vs yesterday" in text
    assert "NWM analysis 2025-26" in text
    assert "Parent: [![" not in text
    assert "Open_the_research_console" not in text
    assert HYDRO_GIST.split("/")[-1] in text
    assert scan_text(text) == []
    assert "\u2014" not in text
    assert "What it is not" not in text
    require_forecast_table(text, source="README.md")
    for name in ("METHODOLOGY.md", "AGENTS.md", "CHECKLIST.md"):
        other = (REPO / name).read_text(encoding="utf-8")
        assert "\u2014" not in other
        assert "What it is not" not in other
