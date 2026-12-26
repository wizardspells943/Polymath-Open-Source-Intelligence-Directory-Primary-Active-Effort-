"""Reading and writing entries and sources, and the ids and hashes that tie them together."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import yaml

ROOT = Path(__file__).resolve().parent.parent


class _Loader(yaml.SafeLoader):
    """YAML that leaves dates as text and refuses a key written twice."""


_Loader.yaml_implicit_resolvers = {
    k: [(tag, rx) for tag, rx in v if tag != "tag:yaml.org,2002:timestamp"]
    for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def _mapping(loader, node, deep=False):
    seen = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=True)
        if key in seen:
            raise yaml.constructor.ConstructorError(None, None, f"the key '{key}' is written twice", key_node.start_mark)
        seen.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


_Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)


def load_yaml(text: str):
    return yaml.load(text, Loader=_Loader)


def config(name: str, root: Path = ROOT) -> dict:
    return load_yaml((root / "config" / f"{name}.yaml").read_text(encoding="utf-8"))


def schema(name: str, root: Path = ROOT) -> dict:
    return json.loads((root / "schema" / f"{name}.schema.json").read_text(encoding="utf-8"))


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# --- text and web addresses -------------------------------------------------

def norm(text: str) -> str:
    """Text made comparable: same case, quotes, dashes and spaces."""
    text = unicodedata.normalize("NFKC", text).replace("\u00ad", "")
    text = re.sub("[\u2018\u2019\u201b\u2032`]", "'", text)
    text = re.sub("[\u201c\u201d\u201f\u2033]", '"', text)
    text = re.sub("[\u2010-\u2015\u2212]", "-", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", norm(text))) - {"a", "an", "the", "of", "in", "on", "and", "for", "to", "is", "by", "at", "with"}


def similarity(a: str, b: str) -> float:
    x, y = words(a), words(b)
    return len(x & y) / len(x | y) if x and y else 0.0


_TRACKING = re.compile(r"^(utm_.*|gclid|fbclid|mc_[ce]id|ref|ref_src|igshid)$", re.I)


def canonical_url(url: str) -> str:
    """One spelling per page, so two entries that cite the same page share one source record."""
    p = urlsplit(url.strip())
    host = (p.hostname or "").lower()
    port = f":{p.port}" if p.port and p.port not in (80, 443) else ""
    path = re.sub(r"/{2,}", "/", p.path)
    query = urlencode(sorted((k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if not _TRACKING.match(k)))
    if host in ("dx.doi.org", "www.doi.org"):
        host = "doi.org"
    if host == "doi.org":
        path, query = path.lower(), ""
    if host in ("www.arxiv.org", "arxiv.org"):
        host = "arxiv.org"
        m = re.match(r"^/(?:abs|pdf|html)/(.+?)(?:v\d+)?(?:\.pdf)?$", path)
        if m:
            path, query = f"/abs/{m.group(1)}", ""
    if len(path) > 1:
        path = path.rstrip("/")
    return urlunsplit(("https", host + port, path or "/", query, ""))


def source_id(url: str) -> str:
    return "src-" + hashlib.sha256(canonical_url(url).encode()).hexdigest()[:10]


def slugify(title: str) -> str:
    text = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")[:80].rstrip("-")


# --- entries ----------------------------------------------------------------

@dataclass
class Entry:
    path: Path
    meta: dict
    body: str

    @property
    def id(self) -> str:
        return str(self.meta.get("id", self.path.stem))

    def cited(self) -> set[str]:
        claims = self.meta.get("claims")
        found = [c.get("evidence") for c in claims if isinstance(c, dict)] if isinstance(claims, list) else []
        return {ev["source"] for part in found if isinstance(part, list) for ev in part if isinstance(ev, dict) and isinstance(ev.get("source"), str)}


class ParseError(ValueError):
    pass


def parse_entry(path: Path) -> Entry:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n?(.*)\Z", text, re.S)
    if not m:
        raise ParseError("the file must start with a block between two --- lines")
    try:
        meta = load_yaml(m.group(1))
    except yaml.YAMLError as e:
        raise ParseError(f"the block at the top is not valid YAML: {e}") from e
    if not isinstance(meta, dict):
        raise ParseError("the block at the top must be a list of named fields")
    return Entry(path, meta, m.group(2).strip())


class _Dumper(yaml.SafeDumper):
    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


def dump_entry(meta: dict, body: str) -> str:
    head = yaml.dump(meta, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=100)
    return f"---\n{head}---\n\n{body.strip()}\n"


def content_hash(meta: dict, body: str) -> str:
    """Fingerprint of everything the checker signed off. Any later edit changes it."""
    keep = {k: meta.get(k) for k in ("title", "type", "domain", "subdomain", "summary", "hypotheses", "links", "study")}
    keep["claims"] = [{"id": c["id"], "statement": c["statement"], "credibility": c["credibility"], "evidence": c["evidence"]} for c in meta["claims"]]
    keep["body"] = norm(body)
    return hashlib.sha256(json.dumps(keep, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


@dataclass
class Repo:
    root: Path
    entries: list[Entry] = field(default_factory=list)
    sources: dict[str, dict] = field(default_factory=dict)
    source_paths: dict[str, Path] = field(default_factory=dict)
    broken: list[tuple[Path, str]] = field(default_factory=list)

    @classmethod
    def load(cls, root: Path = ROOT) -> "Repo":
        repo = cls(root)
        for p in sorted((root / "entries").rglob("*.md")):
            if p.name.lower() == "readme.md":
                continue
            try:
                repo.entries.append(parse_entry(p))
            except (ParseError, UnicodeDecodeError) as e:
                repo.broken.append((p, str(e)))
        for p in sorted((root / "sources").glob("*.json")):
            try:
                rec = json.loads(p.read_text(encoding="utf-8"))
                repo.sources[p.stem] = rec
                repo.source_paths[p.stem] = p
            except ValueError as e:
                repo.broken.append((p, f"not valid JSON: {e}"))
        return repo

    def entry(self, entry_id: str) -> Entry:
        for e in self.entries:
            if e.id == entry_id:
                return e
        raise SystemExit(f"No entry with the id {entry_id}.")

    def rel(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
