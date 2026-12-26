"""Opening sources: does the page exist, and does it hold the words we quote?"""
from __future__ import annotations

import html.parser
import io
import ipaddress
import os
import re
import socket
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote, urljoin, urlsplit

import requests

from .core import Entry, Repo, norm
from .validate import Finding

AGENT = {"User-Agent": "Mozilla/5.0 (compatible; polymath-source-check/0.1)", "Accept": "text/html,application/pdf,text/plain,*/*;q=0.8"}
DOI_API = "https://doi.org/api/handles/"
MAX_BYTES = 25_000_000
THIN = 400  # fewer characters than this means the page did not really load


@dataclass
class Page:
    state: str  # ok | broken | unread
    text: str = ""
    note: str = ""


class _Text(html.parser.HTMLParser):
    SKIP = {"script", "style", "noscript", "template", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.depth = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.depth += 1
        elif tag not in {"b", "i", "em", "strong", "span", "a", "sub", "sup"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.depth:
            self.depth -= 1

    def handle_data(self, data):
        if not self.depth:
            self.parts.append(data)


def _html_text(raw: str) -> str:
    p = _Text()
    p.feed(raw)
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+", " ", "".join(p.parts))).strip()


def _pdf_text(raw: bytes) -> str:
    from pypdf import PdfReader

    return "\n".join((page.extract_text() or "") for page in PdfReader(io.BytesIO(raw)).pages[:200])


def _public(url: str) -> bool:
    """Only ordinary web addresses. A model must not be able to point this at a private machine."""
    p = urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname or p.username:
        return False
    if os.environ.get("POLYMATH_ALLOW_LOCAL") == "1":  # tests only
        return True
    if os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy"):
        try:
            return ipaddress.ip_address(p.hostname).is_global
        except ValueError:
            return "." in p.hostname and not p.hostname.endswith((".local", ".internal", ".localhost"))
    addresses = {info[4][0] for info in socket.getaddrinfo(p.hostname, None)}
    return all(ipaddress.ip_address(a).is_global for a in addresses)


def _get(url: str) -> Page:
    for _ in range(6):
        try:
            if not _public(url):
                return Page("broken", note="not a public web address")
        except socket.gaierror:
            return Page("broken", note="that site does not exist")
        try:
            r = requests.get(url, headers=AGENT, timeout=(10, 30), allow_redirects=False, stream=True)
            if r.is_redirect:
                url = urljoin(url, r.headers["Location"])
                continue
            if r.status_code in (404, 410):
                return Page("broken", note=f"the site answers {r.status_code}, page not found")
            if r.status_code >= 400:
                return Page("unread", note=f"the site answers {r.status_code}, so a script can't read it")
            raw = b""
            for chunk in r.iter_content(65536):
                raw += chunk
                if len(raw) > MAX_BYTES:
                    return Page("unread", note="the file is too large for a script to read")
        except requests.RequestException as e:
            return Page("unread", note=f"no answer from the site ({type(e).__name__})")
        kind = r.headers.get("Content-Type", "").lower()
        try:
            if "pdf" in kind or raw[:5] == b"%PDF-":
                text = _pdf_text(raw)
            elif "html" in kind or raw.lstrip()[:1] == b"<":
                r.encoding = r.encoding if "charset" in kind else "utf-8"
                text = _html_text(raw.decode(r.encoding or "utf-8", "replace"))
            else:
                text = raw.decode("utf-8", "replace")
        except Exception as e:  # a damaged file must not stop the run
            return Page("unread", note=f"the file can't be read ({type(e).__name__})")
        if len(text) < THIN:
            return Page("unread", text, "the page has almost no text without a browser")
        return Page("ok", text)
    return Page("unread", note="too many redirects")


def doi_exists(doi: str) -> bool | None:
    try:
        r = requests.get(DOI_API + quote(doi, safe="/"), headers=AGENT, timeout=(10, 20))
        code = r.json().get("responseCode")
    except (requests.RequestException, ValueError):
        return None
    return {1: True, 100: False}.get(code)


def open_source(rec: dict, cache: Path | None = None) -> Page:
    """Read one source. A saved copy in the cache folder is used first when there is one."""
    if cache and (cache / f"{rec['id']}.txt").exists():
        return Page("ok", (cache / f"{rec['id']}.txt").read_text(encoding="utf-8"), "saved copy")
    if rec.get("doi") and doi_exists(rec["doi"]) is False:
        return Page("broken", note=f"doi.org has no paper with the DOI {rec['doi']}")
    page = _get(rec.get("read_at") or rec["url"])
    m = re.match(r"https?://arxiv\.org/abs/(.+)$", rec.get("read_at") or rec["url"])
    if m and page.state == "ok":
        full = _get(f"https://arxiv.org/pdf/{m.group(1)}")
        if full.state == "ok":
            page.text += "\n\n" + full.text
    if page.state != "broken" and rec.get("read_at") and rec["read_at"] != rec["url"]:
        front = _get(rec["url"])
        if front.state == "broken":
            return front
    return page


def open_all(records: list[dict], cache: Path | None = None) -> dict[str, Page]:
    with ThreadPoolExecutor(8) as pool:
        return dict(zip([r["id"] for r in records], pool.map(lambda r: open_source(r, cache), records)))


# --- finding a quote ---------------------------------------------------------

def _squash(text: str) -> tuple[str, list[int]]:
    """Letters and digits only, with where each came from, so line breaks and dashes don't matter."""
    out, pos = [], []
    for i, ch in enumerate(text):
        for c in unicodedata.normalize("NFKC", ch).lower():
            keep = c.isalnum() or (c == "." and 0 < i < len(text) - 1 and text[i - 1].isdigit() and text[i + 1].isdigit())
            if keep:
                out.append(c)
                pos.append(i)
    return "".join(out), pos


def find_quote(quote_text: str, text: str) -> int | None:
    """Where the quote starts in the text, or None. '...' in a quote may skip words, never reorder them."""
    hay, pos = _squash(text)
    at, start = 0, None
    parts = [p for p in (_squash(p)[0] for p in re.split(r"\.\.\.|\u2026|\[\u2026\]|\[\.\.\.\]", quote_text)) if p]
    if sum(map(len, parts)) < 6:
        return None
    for part in parts:
        i = hay.find(part, at)
        if i < 0:
            return None
        start = pos[i] if start is None else start
        at = i + len(part)
    return start


def around(text: str, quotes: list[str], limit: int) -> str:
    """The whole text if it is short; otherwise its start and the parts near each quote."""
    if len(text) <= limit:
        return text
    spans = [(0, limit // 3)]
    room = max(600, (limit - limit // 3) // max(1, len(quotes)) // 2)
    for q in quotes:
        i = find_quote(q, text)
        if i is not None:
            spans.append((max(0, i - room), min(len(text), i + room)))
    merged: list[list[int]] = []
    for a, b in sorted(spans):
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(b, merged[-1][1])
        else:
            merged.append([a, b])
    return "\n[... part of the page left out ...]\n".join(text[a:b] for a, b in merged)


def check_sources(repo: Repo, entries: list[Entry], pages: dict[str, Page] | None = None, cache: Path | None = None) -> list[Finding]:
    """Open what the entries cite. A dead link or a quote that isn't there blocks the entry."""
    ids = sorted({s for e in entries for s in e.cited() if s in repo.sources})
    pages = pages if pages is not None else open_all([repo.sources[i] for i in ids], cache)
    out = []
    for i in ids:
        page, where = pages[i], f"sources/{i}.json"
        if page.state == "broken":
            out.append(Finding("error", "broken-link", where, f"{repo.sources[i]['url']}: {page.note}"))
        elif page.state == "unread":
            out.append(Finding("warning", "link-not-confirmed", where, f"{repo.sources[i]['url']}: {page.note}"))
    for e in entries:
        for c in e.meta["claims"]:
            for ev in c["evidence"]:
                page = pages.get(ev["source"])
                if page and page.state == "ok" and find_quote(ev["excerpt"], page.text) is None:
                    out.append(Finding("error", "quote-not-found", repo.rel(e.path), f"{c['id']}: these words are not at {ev['source']}: \"{norm(ev['excerpt'])[:90]}\""))
    return out


def save_text(folder: Path, pages: dict[str, Page]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for i, page in pages.items():
        if page.state == "ok":
            (folder / f"{i}.txt").write_text(page.text, encoding="utf-8")


__all__ = ["Page", "open_all", "check_sources", "find_quote", "around", "save_text"]
