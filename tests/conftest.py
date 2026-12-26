"""A small copy of the repo with one good entry, so each test can break one thing and see it caught."""
import json
import shutil
import sys
from pathlib import Path

import pytest
import requests

REAL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REAL))

PAGE = (
    "Speed of a test cart. The laboratory measured the cart on 3 March 2020. "
    "The cart moved at 4.20 \u00b1 0.05 metres per second over the last ten metres of the track. "
    "The measurement was repeated twelve times with a laser gate. No run was left out. "
    "The team notes that air in the hall was still and that the track was level to within one millimetre. "
) + "Further notes on the track, the gate and the timing electronics follow in the appendix. " * 6


@pytest.fixture(autouse=True)
def no_internet(monkeypatch):
    """Tests may only talk to this machine."""
    real = requests.Session.send

    def send(self, request, **kw):
        assert request.url.startswith("http://127.0.0.1"), f"a test tried to reach {request.url}"
        return real(self, request, **kw)

    monkeypatch.setattr(requests.Session, "send", send)


@pytest.fixture
def repo(tmp_path):
    for name in ("config", "schema", "prompts"):
        shutil.copytree(REAL / name, tmp_path / name)
    shutil.copy(REAL / "AGENTS.md", tmp_path)
    (tmp_path / "entries").mkdir()
    (tmp_path / "sources").mkdir()
    return tmp_path


@pytest.fixture
def draft():
    return {
        "title": "Speed of the test cart in 2020", "type": "topic", "domain": "PH", "subdomain": "CLM",
        "summary": "A laboratory timed a cart on a level track with a laser gate. It moved at 4.20 metres per second, give or take 0.05, over the last stretch.",
        "body": "## What was measured\n\nThe cart moved at 4.20 \u00b1 0.05 metres per second (c1). The run was repeated (c2).",
        "sources": [{"key": "s1", "url": "https://lab.example.org/cart?utm_source=x", "read_at": None, "title": "Speed of a test cart", "publisher": "Example Laboratory",
                     "type": "government", "primary": True, "reliability": "A", "published_at": "2020-03-03", "doi": None, "access": "open"}],
        "claims": [
            {"statement": "The cart moved at 4.20 \u00b1 0.05 metres per second.", "credibility": 2,
             "evidence": [{"source_key": "s1", "excerpt": "The cart moved at 4.20 \u00b1 0.05 metres per second", "where": "Results"}]},
            {"statement": "The laboratory repeated the measurement twelve times.", "credibility": 2,
             "evidence": [{"source_key": "s1", "excerpt": "The measurement was repeated twelve times with a laser gate.", "where": "Results"}]},
        ],
        "hypotheses": [{"statement": "A rougher track would slow the cart by a measurable amount.", "basis": [1], "would_change_if": "A run on a rough track gave the same speed."}],
        "open_questions": ["How the speed changes with load."], "links": [], "study": None,
    }


@pytest.fixture
def review():
    return {
        "claims": [
            {"id": "c1", "verdict": "pass", "source": "SRC", "quote": "The cart moved at 4.20 \u00b1 0.05 metres per second", "reason": "Same figure and unit.", "fix": None, "credibility": 2},
            {"id": "c2", "verdict": "pass", "source": "SRC", "quote": "repeated twelve times", "reason": "The page says twelve.", "fix": None, "credibility": 2},
        ],
        "sources": [{"id": "SRC", "opened": True, "reliability": "A", "note": ""}],
        "unsupported_text": [], "topic_ok": True, "duplicate_of": None, "summary": "Both claims hold.",
    }


COLLECTOR = {"provider": "grok", "model": "test-collector", "prompt": "collector@v1", "run": "run-1", "ran_on": "local"}
VERIFIER = {"provider": "claude", "model": "test-verifier", "prompt": "verifier@v1", "run": "run-2", "ran_on": "local"}


@pytest.fixture
def cache(tmp_path_factory):
    from polymath.core import source_id

    folder = tmp_path_factory.mktemp("pages")
    (folder / f"{source_id('https://lab.example.org/cart')}.txt").write_text(PAGE, encoding="utf-8")
    return folder


@pytest.fixture
def good(repo, draft, cache):
    """The repo with the good entry in it. Returns (root, path of the entry)."""
    from polymath import pipeline

    bundle, _, found = pipeline.collect(repo, "", 7, answer=draft, signed=COLLECTOR, cache=cache, say=lambda *_: None)
    assert found == []
    path = repo / "entries/PH" / "PH-CLM-0007-speed-of-the-test-cart-in-2020.md"
    assert path.exists()
    return repo, path


def edit(path, change):
    from polymath.core import dump_entry, parse_entry

    e = parse_entry(path)
    change(e.meta)
    path.write_text(dump_entry(e.meta, e.body), encoding="utf-8")


def edit_json(path, change):
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data), encoding="utf-8")
