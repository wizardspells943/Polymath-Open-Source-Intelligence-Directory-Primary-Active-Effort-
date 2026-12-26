"""The automatic checks: a good entry gets through, and each kind of bad one is stopped for the right reason."""
import http.server
import json
import shutil
import threading

import pytest
from jsonschema import Draft202012Validator

from conftest import PAGE, REAL, edit, edit_json
from polymath import sources
from polymath.core import Repo, canonical_url, config, source_id
from polymath.validate import validate


def errors(root):
    return {f.code for f in validate(root) if f.level == "error"}


def test_good_entry_is_accepted(good):
    assert validate(good[0]) == []


def test_the_real_repo_passes():
    assert [f for f in validate(REAL) if f.level == "error"] == []


@pytest.mark.parametrize("name", ["entry", "source", "draft", "review"])
def test_formats_are_valid_schemas(name):
    Draft202012Validator.check_schema(json.loads((REAL / f"schema/{name}.schema.json").read_text()))


# --- the four Steve will meet most ---

def test_missing_source_is_rejected(good):
    root, path = good
    next((root / "sources").glob("*.json")).unlink()
    assert errors(root) == {"missing-source"}


def test_claim_without_a_source_is_rejected(good):
    root, path = good
    edit(path, lambda m: m["claims"][0].update(evidence=[]))
    assert errors(root) == {"missing-source"}


def test_unknown_topic_is_rejected(good):
    root, path = good
    edit(path, lambda m: m.update(subdomain="ZZZ"))
    assert "unknown-topic" in errors(root)


@pytest.mark.parametrize("same, says", [("id", "same id as"), ("title", "same title as"), ("claim", "already a claim in")])
def test_duplicate_is_rejected(good, same, says):
    root, path = good
    twin = root / "entries/PH/PH-CLM-0008-speed-of-the-test-cart-in-2020.md"
    shutil.copy(path, twin)

    def differ(m):
        if same != "id":
            m["id"] = "PH-CLM-0008"
        if same != "title":
            m["title"] = "A different cart altogether"
        if same != "claim":
            for c in m["claims"]:
                c["statement"] = "In another hall, " + c["statement"]

    edit(twin, differ)
    assert [f.message for f in validate(root) if f.code == "duplicate" and says in f.message]


def test_same_claim_twice_in_one_entry_is_rejected(good):
    root, path = good
    edit(path, lambda m: m["claims"][1].update(statement=m["claims"][0]["statement"].upper()))
    assert errors(root) == {"duplicate"}


def test_same_paper_filed_twice_is_rejected(good):
    root, _ = good
    first = next((root / "sources").glob("*.json"))
    edit_json(first, lambda s: s.update(doi="10.1234/abc"))
    url = "https://mirror.example.org/cart"
    twin = root / "sources" / f"{source_id(url)}.json"
    shutil.copy(first, twin)
    edit_json(twin, lambda s: s.update(url=url, id=source_id(url)))
    assert errors(root) == {"duplicate"}


class Site(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        code, kind, body = {
            "/good": (200, "text/html; charset=utf-8", f"<html><script>var x='hidden words'</script><p>{PAGE}</p></html>"),
            "/moved": (302, "", ""), "/gone": (404, "text/html", "not found"), "/blocked": (403, "text/html", "no"),
            "/empty": (200, "text/html", "<html><script>app()</script></html>"),
        }.get(self.path, (404, "text/html", ""))
        self.send_response(code)
        if code == 302:
            self.send_header("Location", "/good")
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *_):
        pass


@pytest.fixture
def site(monkeypatch):
    monkeypatch.setenv("POLYMATH_ALLOW_LOCAL", "1")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site)
    threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.mark.parametrize("page, code, level", [("/good", None, None), ("/moved", None, None), ("/gone", "broken-link", "error"),
                                               ("/blocked", "link-not-confirmed", "warning"), ("/empty", "link-not-confirmed", "warning")])
def test_links_are_opened(good, site, page, code, level):
    root, _ = good
    edit_json(next((root / "sources").glob("*.json")), lambda s: s.update(read_at=site + page, url=site + page))
    repo = Repo.load(root)
    found = sources.check_sources(repo, repo.entries)
    assert [(f.code, f.level) for f in found] == ([(code, level)] if code else [])


def test_quote_that_is_not_on_the_page_is_rejected(good, site):
    root, path = good
    edit_json(next((root / "sources").glob("*.json")), lambda s: s.update(url=site + "/good"))
    edit(path, lambda m: m["claims"][0]["evidence"][0].update(excerpt="The cart moved at 5.20 \u00b1 0.05 metres per second"))
    repo = Repo.load(root)
    assert "quote-not-found" in {f.code for f in sources.check_sources(repo, repo.entries)}


def test_paper_that_does_not_exist_is_rejected(good, monkeypatch):
    root, _ = good
    monkeypatch.setattr(sources, "doi_exists", lambda doi: False)
    edit_json(next((root / "sources").glob("*.json")), lambda s: s.update(doi="10.1234/not-real"))
    repo = Repo.load(root)
    assert "broken-link" in {f.code for f in sources.check_sources(repo, repo.entries)}


@pytest.mark.parametrize("url", ["http://127.0.0.1/x", "http://169.254.169.254/latest", "file:///etc/passwd", "http://10.0.0.1/", "https://a:b@example.org/"])
def test_private_addresses_are_never_opened(url):
    assert sources._get(url).state == "broken"


# --- grading, status and honesty rules ---

def test_secondary_source_alone_is_rejected(good):
    root, _ = good
    edit_json(next((root / "sources").glob("*.json")), lambda s: s.update(type="news", primary=False, reliability="D"))
    assert "no-primary-source" in errors(root)


def test_news_cannot_be_called_primary(good):
    root, _ = good
    edit_json(next((root / "sources").glob("*.json")), lambda s: s.update(type="news", reliability="D"))
    assert "no-primary-source" in errors(root)


def test_grade_1_needs_two_publishers(good):
    root, path = good
    edit(path, lambda m: m["claims"][0].update(credibility=1))
    assert errors(root) == {"grade-too-high"}


def test_preprint_cannot_be_graded_a(good):
    root, _ = good
    edit_json(next((root / "sources").glob("*.json")), lambda s: s.update(type="preprint"))
    assert [f for f in validate(root) if f.code == "grade-too-high" and f.where.startswith("sources/")]


def test_verified_without_a_check_is_rejected(good):
    root, path = good
    edit(path, lambda m: m.update(status="verified", last_verified="2026-01-01"))
    assert "not-checked" in errors(root)


def test_hypothesis_dressed_as_a_claim_is_rejected(good):
    root, path = good
    edit(path, lambda m: m["hypotheses"][0].update(statement=m["claims"][0]["statement"]))
    assert "hypothesis-as-fact" in errors(root)


def test_link_to_nowhere_is_rejected(good):
    root, path = good
    edit(path, lambda m: m.update(links=[{"relation": "supports", "target": "PH-CLM-9999"}]))
    assert "bad-link" in errors(root)


def test_number_that_no_claim_backs_is_flagged(good):
    root, path = good
    path.write_text(path.read_text(encoding="utf-8") + "\nIt weighed 87 kilograms.\n", encoding="utf-8")
    assert [f.code for f in validate(root)] == ["number-not-in-claim"]


def test_key_in_a_file_is_caught(good):
    root, _ = good
    (root / "notes.txt").write_text("xai-" + "a1B2" * 10)
    assert errors(root) == {"secret"}


@pytest.mark.parametrize("text", ["no block at all", "---\nid: [\n---\nx", "---\nid: a\nid: b\n---\nx", "---\n- a\n---\nx"])
def test_unreadable_file_is_reported_not_crashed_on(good, text):
    root, path = good
    path.write_text(text, encoding="utf-8")
    assert "format" in errors(root)


def test_malformed_entry_does_not_crash_the_checks(good):
    root, path = good
    edit(path, lambda m: m.update(claims=["just text", 3], title=None))
    assert "format" in errors(root)


# --- small parts ---

@pytest.mark.parametrize("a, b", [
    ("https://arxiv.org/pdf/2103.06258v2.pdf", "http://www.arxiv.org/abs/2103.06258"),
    ("https://dx.doi.org/10.1080/ABC.1", "https://doi.org/10.1080/abc.1"),
    ("https://a.org/x/?utm_source=z&b=2&a=1#top", "https://A.org/x?a=1&b=2"),
])
def test_one_page_has_one_id(a, b):
    assert canonical_url(a) == canonical_url(b) and source_id(a) == source_id(b)


@pytest.mark.parametrize("quote, found", [
    ("moved at 4.20 \u00b1 0.05 metres", True), ("MOVED AT 4.20 +/- 0.05 METRES", True), ("moved at ... last ten metres", True),
    ("last ten metres ... moved at", False), ("moved at 42.0 \u00b1 0.05", False), ("the", False),
])
def test_finding_a_quote(quote, found):
    broken_lines = PAGE.replace("metres per", "me-\ntres per")
    assert (sources.find_quote(quote, broken_lines) is not None) is found


def test_long_source_is_cut_around_the_quotes():
    text = "a" * 50_000 + " the needle sits here " + "b" * 50_000
    cut = sources.around(text, ["the needle sits here"], 5_000)
    assert "the needle sits here" in cut and len(cut) < 7_000


def test_topic_codes_are_well_formed():
    for code, topic in config("taxonomy").items():
        assert len(code) == 2 and code.isupper() and topic["name"]
        assert all(isinstance(k, str) and len(k) == 3 and k.isupper() for k in topic["subdomains"])
