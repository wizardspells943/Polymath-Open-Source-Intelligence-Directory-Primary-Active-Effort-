"""Checks that need no AI and no internet. An error blocks the entry; a warning is for the checker to look at."""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass
from pathlib import Path

from jsonschema import Draft202012Validator

from .core import Entry, Repo, canonical_url, config, content_hash, norm, schema, similarity, slugify, source_id

SECRET = re.compile(r"(sk-ant-[\w-]{10,}|xai-[\w-]{20,}|sk-(?:proj-)?[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
NUMBER = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")


@dataclass(frozen=True)
class Finding:
    level: str  # error | warning
    code: str
    where: str
    message: str

    def __str__(self) -> str:
        return f"{self.level.upper():7} {self.code:18} {self.where}: {self.message}"


def _schema_findings(doc: dict, validator: Draft202012Validator, where: str) -> list[Finding]:
    out = []
    for e in sorted(validator.iter_errors(doc), key=lambda e: list(map(str, e.absolute_path))):
        spot = ".".join(map(str, e.absolute_path)) or "top level"
        code = "missing-source" if e.validator == "minItems" and e.absolute_path and e.absolute_path[-1] == "evidence" else "format"
        msg = "this claim has no source" if code == "missing-source" else e.message[:220]
        out.append(Finding("error", code, where, f"{spot}: {msg}"))
    return out


def _numbers(text: str) -> set[str]:
    return {n.replace(",", "").rstrip(".") for n in NUMBER.findall(norm(text))}


def best_credibility(claim: dict, sources: dict[str, dict], grading: dict) -> int:
    """The best number a claim may carry, given what it rests on."""
    recs = [sources[ev["source"]] for ev in claim["evidence"] if ev["source"] in sources]
    strong = [r for r in recs if r["reliability"] in "AB" and r["type"] not in grading["capped_at_3"]]
    if len({norm(r["publisher"]) for r in strong}) >= 2:
        return 1
    return 2 if strong else 3


def too_weak(meta: dict, sources: dict[str, dict], grading: dict) -> list[str]:
    """Claims that are not backed well enough for a verified entry, even when the source does say them."""
    need = grading["verified_needs"]
    return [c["id"] for c in meta["claims"] if c["credibility"] > need["worst_credibility"]
            or not any(sources.get(ev["source"], {}).get("reliability", "F") <= need["worst_reliability"] for ev in c["evidence"])]


def check_entry(entry: Entry, repo: Repo, taxonomy: dict, grading: dict, validator: Draft202012Validator) -> list[Finding]:
    where, m = repo.rel(entry.path), entry.meta
    out: list[Finding] = []
    err = lambda code, msg: out.append(Finding("error", code, where, msg))
    warn = lambda code, msg: out.append(Finding("warning", code, where, msg))

    dom, sub = m.get("domain"), m.get("subdomain")
    if dom not in taxonomy:
        err("unknown-topic", f"'{dom}' is not a domain in config/taxonomy.yaml")
    elif sub not in taxonomy[dom]["subdomains"]:
        err("unknown-topic", f"'{sub}' is not a subdomain of {dom} ({taxonomy[dom]['name']}) in config/taxonomy.yaml")

    shape = _schema_findings(m, validator, where)
    out += shape
    if shape:
        return out  # the rules below rely on the shape

    if not m["id"].startswith(f"{dom}-{sub}-"):
        err("wrong-id", f"the id {m['id']} does not match the topic {dom}-{sub}")
    want = f"entries/{dom}/{m['id']}-{m['slug']}.md"
    if where != want:
        err("wrong-place", f"this file should be {want}")

    claim_ids = [c["id"] for c in m["claims"]]
    if len(set(claim_ids)) != len(claim_ids):
        err("duplicate", "two claims have the same id")
    seen: dict[str, str] = {}
    for c in m["claims"]:
        key = norm(c["statement"])
        if key in seen:
            err("duplicate", f"{c['id']} says the same as {seen[key]}")
        seen[key] = c["id"]
        missing = [ev["source"] for ev in c["evidence"] if ev["source"] not in repo.sources]
        for s in missing:
            err("missing-source", f"{c['id']} cites {s}, and there is no sources/{s}.json")
        if missing:
            continue
        recs = [repo.sources[ev["source"]] for ev in c["evidence"]]
        if not all({"type", "primary", "reliability", "publisher"} <= set(r) for r in recs):
            continue  # reported against the source file
        if not any(r["primary"] for r in recs):
            err("no-primary-source", f"{c['id']} rests only on secondary sources")
        best = best_credibility(c, repo.sources, grading)
        if c["credibility"] < best:
            why = {2: "that takes two strong sources from different publishers", 3: "its sources are too weak for that"}[best]
            err("grade-too-high", f"{c['id']} is graded {c['credibility']}, and the best it can carry is {best}: {why}")

    for h in m["hypotheses"]:
        for b in h["basis"]:
            if b not in claim_ids:
                err("format", f"{h['id']} is based on {b}, which is not a claim here")
        if norm(h["statement"]) in seen:
            err("hypothesis-as-fact", f"{h['id']} is also listed as the claim {seen[norm(h['statement'])]}")

    known = {e.id for e in repo.entries}
    for link in m["links"]:
        if link["target"] == m["id"]:
            err("bad-link", "the entry links to itself")
        elif link["target"] not in known:
            err("bad-link", f"links to {link['target']}, which does not exist")

    for o in m.get("study", {}).get("outcomes", []):
        if o["claim"] not in claim_ids:
            err("format", f"the outcome '{o['name']}' points to {o['claim']}, which is not a claim here")
    if m.get("study", {}).get("retracted") == "yes" and m["status"] == "verified":
        err("retracted", "a retracted study can't be verified")

    backed = " ".join([c["statement"] + " " + " ".join(ev["excerpt"] for ev in c["evidence"]) for c in m["claims"]] + [str(m.get("study", ""))]
                      + [f"{repo.sources[s].get('title')} {repo.sources[s].get('published_at')}" for s in entry.cited() if s in repo.sources])
    loose = sorted(_numbers(m["title"] + " " + m["summary"] + " " + entry.body) - _numbers(backed))
    if loose:
        warn("number-not-in-claim", f"the text uses {', '.join(loose[:8])}, and no claim, quote or source date has it")
    if not entry.body:
        err("format", "there is no text under the block, so a person has nothing to read")

    out += _check_status(entry, repo, grading, where)
    return out


def _check_status(entry: Entry, repo: Repo, grading: dict, where: str) -> list[Finding]:
    m, v, out = entry.meta, entry.meta["verification"], []
    err = lambda code, msg: out.append(Finding("error", code, where, msg))
    if v:
        maker, checker = m["provenance"]["collector"], v["checker"]
        if maker["run"] == checker["run"]:
            err("checked-own-work", "the same run drafted and checked this entry")
        if (maker["provider"], maker["model"]) == (checker["provider"], checker["model"]):
            out.append(Finding("warning", "same-model", where, "one model did both jobs, so its mistakes are less likely to be caught"))
        if v["content_hash"] != content_hash(m, entry.body):
            err("changed-after-check", "the entry was edited after it was checked, so it needs checking again")
        if {c["id"] for c in v["claims"]} != {c["id"] for c in m["claims"]}:
            err("unchecked-claim", "the check does not cover every claim, or covers one that is gone")
        verdicts = {c["verdict"] for c in v["claims"]}
        if v["result"] == "pass" and verdicts != {"pass"}:
            err("unchecked-claim", "the result says pass, and not every claim passed")
    if m["status"] == "verified":
        if not v or v["result"] != "pass":
            err("not-checked", "an entry is verified only after the second AI has passed every claim")
        if not m["last_verified"]:
            err("not-checked", "a verified entry needs its last_verified date")
        for cid in too_weak(m, repo.sources, grading):
            err("too-weak", f"{cid} is too weak for a verified entry; find a better source or drop the claim")
    if m["status"] == "disputed" and not m["disputes"]:
        err("format", "a disputed entry must say what the dispute is")
    if m["last_verified"]:
        age = (dt.date.today() - dt.date.fromisoformat(m["last_verified"])).days
        if age > grading["recheck_after_days"]:
            out.append(Finding("warning", "due-for-recheck", where, f"last checked {age} days ago"))
    return out


def check_sources_offline(repo: Repo, grading: dict) -> list[Finding]:
    validator, out = Draft202012Validator(schema("source", repo.root)), []
    dois: dict[str, str] = {}
    cited = set().union(*(e.cited() for e in repo.entries)) if repo.entries else set()
    for stem, rec in repo.sources.items():
        where = repo.rel(repo.source_paths[stem])
        shape = _schema_findings(rec, validator, where)
        out += shape
        if shape:
            continue
        if rec["id"] != stem or rec["id"] != source_id(rec["url"]):
            out.append(Finding("error", "wrong-id", where, f"the id for {canonical_url(rec['url'])} should be {source_id(rec['url'])}"))
        best = grading["best_reliability"][rec["type"]]
        if rec["reliability"] < best:
            out.append(Finding("error", "grade-too-high", where, f"a {rec['type']} source can't be graded better than {best}"))
        if rec["primary"] and rec["type"] in grading["never_primary"]:
            out.append(Finding("error", "no-primary-source", where, f"a {rec['type']} source is never primary"))
        if rec["doi"]:
            doi = rec["doi"].lower()
            if doi in dois:
                out.append(Finding("error", "duplicate", where, f"the same paper is already {dois[doi]}"))
            dois[doi] = stem
        if stem not in cited:
            out.append(Finding("warning", "unused-source", where, "no entry cites this source"))
    return out


def check_duplicates(repo: Repo) -> list[Finding]:
    out, ids, titles, claims = [], {}, {}, {}
    for e in repo.entries:
        where = repo.rel(e.path)
        for table, key, what in ((ids, e.id, "id"), (titles, norm(str(e.meta.get("title", ""))), "title")):
            if key and key in table:
                out.append(Finding("error", "duplicate", where, f"has the same {what} as {repo.rel(table[key].path)}"))
            table.setdefault(key, e)
        claims_here = e.meta.get("claims")
        for c in claims_here if isinstance(claims_here, list) else []:
            if not isinstance(c, dict) or not c.get("statement"):
                continue
            key = norm(str(c["statement"]))
            if key in claims and claims[key] is not e:
                out.append(Finding("error", "duplicate", where, f"{c.get('id')} is already a claim in {claims[key].id}"))
            claims.setdefault(key, e)
    for i, a in enumerate(repo.entries):
        for b in repo.entries[i + 1:]:
            ta, tb = str(a.meta.get("title", "")), str(b.meta.get("title", ""))
            if norm(ta) != norm(tb) and a.meta.get("domain") == b.meta.get("domain") and similarity(ta, tb) >= 0.6:
                out.append(Finding("warning", "near-duplicate", repo.rel(b.path), f"the title is close to {a.id}, \"{ta}\""))
    return out


def check_secrets(root: Path) -> list[Finding]:
    out = []
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if not p.is_file() or rel.parts[0] in {".git", "node_modules", "dist", ".venv"} or p.suffix in {".pyc", ".png", ".jpg", ".pdf"}:
            continue
        if SECRET.search(p.read_text(encoding="utf-8", errors="ignore")):
            out.append(Finding("error", "secret", rel.as_posix(), "looks like it holds a key or token; remove it and revoke that key"))
    return out


def validate(root: Path, only: str | None = None) -> list[Finding]:
    repo = Repo.load(root)
    taxonomy, grading = config("taxonomy", root), config("grading", root)
    validator = Draft202012Validator(schema("entry", root))
    out = [Finding("error", "format", repo.rel(p), msg) for p, msg in repo.broken]
    for e in repo.entries:
        out += check_entry(e, repo, taxonomy, grading, validator)
    out += check_sources_offline(repo, grading) + check_duplicates(repo) + check_secrets(root)
    if only:
        e = repo.entry(only)
        mine = {repo.rel(e.path)} | {f"sources/{s}.json" for s in e.cited()}
        out = [f for f in out if f.where in mine or f.level == "error"]
    return out


__all__ = ["Finding", "validate", "best_credibility", "slugify"]
