"""Vetores compartilhados (contracts/fixtures) — mesma verdade para Python, Kotlin e JavaScript."""

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from maximolock.domain import ranking, tags, window
from maximolock.domain.canonical import canonical_json, content_hash
from maximolock.domain.people import normalize_matricula

FIX = Path(__file__).resolve().parents[2] / "contracts" / "fixtures"


def load(name: str) -> dict:
    return json.loads((FIX / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", load("tags.json")["cases"], ids=lambda c: repr(c["input"]))
def test_tag_levels_at49_at51(case: dict) -> None:
    shape = tags.classify(case["input"])
    assert (shape.level.value if shape.level else None) == case["level"]
    assert shape.parent == case["parent"]
    assert shape.area == case["area"]


@pytest.mark.parametrize("case", load("matricula.json")["cases"], ids=lambda c: repr(c["input"]))
def test_matricula_text_at41(case: dict) -> None:
    assert normalize_matricula(case["input"]) == case["normalized"]


def _scenarios() -> list[tuple[str, str, dict]]:
    data = load("dashboard_window.json")
    return [(s["id"], s["now"], c) for s in data["scenarios"] for c in s["cards"]]


@pytest.mark.parametrize(("sid", "now", "card"), _scenarios(), ids=lambda v: v if isinstance(v, str) else "")
def test_dashboard_window_at22_at31_at34(sid: str, now: str, card: dict) -> None:
    tz = ZoneInfo(load("dashboard_window.json")["timezone"])
    unlock = datetime.fromisoformat(card["unlockAt"]) if card["unlockAt"] else None
    got = window.classify(datetime.fromisoformat(now), tz, unlock, card["confirmed"])
    assert got.value == card["expected"], sid


def test_ranking_vectors_at42_at43_at50() -> None:
    data = load("ranking.json")
    tag_cat = [ranking.Candidate(t["id"], t["code"]) for t in data["tags"]]
    for q in data["tagQueries"]:
        assert [s.id for s in ranking.rank_tags(q["query"], tag_cat)] == q["expected"], q["query"]
    people = [ranking.Candidate(p["id"], p["name"], p["matricula"]) for p in data["people"]]
    for q in data["peopleQueries"]:
        assert [s.id for s in ranking.rank_people(q["query"], people)] == q["expected"], q["query"]


def test_canonical_hash_vectors() -> None:
    for case in load("canonical_hash.json")["cases"]:
        e = case["event"]
        got = content_hash(e["cardId"], e["baseVersion"], e["type"], e["occurredAt"], e["payload"])
        assert got == case["sha256"], case["id"]
        assert canonical_json(case["event"]["payload"]) == case["canonicalPayload"]


def test_canonical_rejects_float() -> None:
    with pytest.raises(ValueError):
        canonical_json({"a": 1.5})
