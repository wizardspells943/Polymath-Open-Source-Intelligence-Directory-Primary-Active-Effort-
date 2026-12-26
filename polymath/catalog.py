"""One file of every entry for programs and AIs, and one page of them for people."""
from __future__ import annotations

from pathlib import Path

from .core import Repo, config, now, write_json


def build(root: Path, out: Path) -> tuple[int, int]:
    repo, taxonomy = Repo.load(root), config("taxonomy", root)
    entries = sorted(repo.entries, key=lambda e: e.id)
    write_json(out / "catalog.json", {
        "built_at": now(),
        "entries": [{**e.meta, "body": e.body, "path": repo.rel(e.path)} for e in entries],
        "sources": [repo.sources[k] for k in sorted(repo.sources)],
        "links": [{"from": e.id, **link} for e in entries for link in e.meta["links"]],
    })
    lines = ["# Catalogue", "", f"{len(entries)} entries, {len(repo.sources)} sources."]
    for code, topic in taxonomy.items():
        mine = [e for e in entries if e.meta["domain"] == code]
        if mine:
            lines += ["", f"## {topic['name']}", "", "| Entry | Status | Claims | Last verified |", "|---|---|---|---|"]
            lines += [f"| [{e.id} {e.meta['title'].replace('|', '/')}]({repo.rel(e.path)}) | {e.meta['status']} | {len(e.meta['claims'])} | {e.meta['last_verified'] or 'not yet'} |" for e in mine]
    (out / "CATALOG.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(entries), len(repo.sources)
