"""python -m polymath <command>. Run it with --help for the list."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import catalog, pipeline
from .core import ROOT, Repo, config, load_yaml, source_id, write_json
from .providers import ProviderError
from .sources import check_sources, open_all, save_text
from .validate import Finding, too_weak, validate


def _report(found) -> int:
    errors = [f for f in found if f.level == "error"]
    for f in sorted(found, key=lambda f: (f.level, f.where)):
        print(f)
        if os.environ.get("GITHUB_ACTIONS") == "true":
            print(f"::{f.level} title={f.code}::{f.where}: {f.message}".replace("\n", " "))
    print(f"{len(errors)} errors, {len(found) - len(errors)} warnings")
    return 1 if errors else 0


def _read_json(path: str | None):
    return json.loads(Path(path).read_text(encoding="utf-8")) if path else None


def _signed(path: str | None):
    return load_yaml(Path(path).read_text(encoding="utf-8")) if path else None


def summary(root: Path, entry_id: str) -> str:
    """What Steve reads on the pull request."""
    repo = Repo.load(root)
    e = repo.entry(entry_id)
    m, v = e.meta, e.meta["verification"]
    maker, checker = m["provenance"]["collector"], v["checker"]
    line = {
        "pass": "**Ready for you.** The second AI passed every claim. Merging marks the entry verified.",
        "changes_requested": "**The second AI asks for changes.** The table says which.",
        "disputed": "**The two AIs still disagree, so this one is your call.** Both views are in the entry under `disputes`.",
    }[v["result"]]
    if v["result"] == "pass" and m["status"] != "verified":
        weak = too_weak(m, repo.sources, config("grading", root))
        line = f"**The second AI passed every claim, but {', '.join(weak)} is too weakly backed to call verified.** Merging keeps the entry as working." if weak else \
            "**The second AI passed every claim.** The entry is still marked working."
    clean = lambda t: str(t).replace("|", "/").replace("\n", " ").replace("@", "@\u200b")
    rows = [f"| {c['id']} | {clean(c['statement'])} | {c['credibility']} | {j['verdict']} | {clean(j['reason'])} |" for c, j in zip(m["claims"], v["claims"])]
    sources = [f"- {repo.sources[s]['reliability']}, {repo.sources[s]['type']}: [{clean(repo.sources[s]['title'])}]({repo.sources[s]['url']})" for s in sorted(e.cited())]
    return "\n".join([
        line, "", f"> {clean(v['summary'])}", "", f"### {e.id} {clean(m['title'])}", "", clean(m["summary"]), "",
        "| Claim | What it says | Grade | Check | Why |", "|---|---|---|---|---|", *rows, "", "Sources:", *sources, "",
        f"Drafted by {maker['provider']} {maker['model']}, checked by {checker['provider']} {checker['model']}, round {v['round']}.",
    ])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="polymath", description="Checks and runs the two-AI workflow.")
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="cmd", required=True)
    add = lambda name, text: sub.add_parser(name, help=text, description=text)

    p = add("validate", "check every entry and source, without the internet")
    p.add_argument("--entry", help="report warnings for this entry only")
    p = add("check-sources", "open the cited pages and look for the quoted words")
    p.add_argument("entries", nargs="*", help="entry ids; all of them if left out")
    p.add_argument("--cache", type=Path, help="folder of saved page texts to use first")
    p.add_argument("--save-text", type=Path, help="keep the page texts in this folder")

    p = add("collect", "have the collector draft an entry, and check the draft")
    p.add_argument("--task", type=Path, help="file with the task")
    p.add_argument("--number", type=int, required=True, help="the issue number; it becomes the entry's number")
    p.add_argument("--round", type=int, default=1)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--answer", help="use this JSON file as the AI's answer")
    p.add_argument("--signed", help="YAML file saying which AI wrote the answer")
    p.add_argument("--name", default="", help="what to call the task when it has no issue")
    p.add_argument("--cache", type=Path)
    p = add("apply", "write a drafted entry into the repo and check it again")
    p.add_argument("bundle")

    p = add("check", "have the verifier check an entry")
    p.add_argument("entry")
    p.add_argument("--round", type=int, default=1)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--answer")
    p.add_argument("--signed")
    p.add_argument("--cache", type=Path)
    p = add("settle", "write the verifier's result into the entry")
    p.add_argument("review")
    p.add_argument("--promote", action="store_true", help="mark it verified if every claim passed")

    p = add("prompt", "print what an AI would be sent, to paste into a chat by hand")
    p.add_argument("job", choices=["collector", "verifier"])
    p.add_argument("--task", type=Path)
    p.add_argument("--number", type=int, default=0)
    p.add_argument("--entry")
    p.add_argument("--cache", type=Path)
    p = add("promote", "mark an entry verified after it passed the check (Steve only)")
    p.add_argument("entry")
    p = add("summary", "print the text for the pull request")
    p.add_argument("entry")
    p = add("unchecked", "make sure these entries don't claim a check they haven't had (run on pull requests from forks)")
    p.add_argument("entries", nargs="+")
    p = add("source-id", "print the id for a web address, for writing a source file by hand")
    p.add_argument("url")
    p = add("who", "print which provider has a job")
    p.add_argument("job", choices=["collector", "verifier"])
    p = add("catalog", "build catalog.json and CATALOG.md")
    p.add_argument("--out", type=Path, default=Path("dist"))

    a = ap.parse_args(argv)
    root = a.root.resolve()
    try:
        return _run(a, root)
    except ProviderError as e:
        print(f"Stopped: {e}", file=sys.stderr)
        return 1
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr)
            return 1
        raise


def _run(a, root: Path) -> int:
    if a.cmd == "validate":
        return _report(validate(root, a.entry))
    if a.cmd == "check-sources":
        repo = Repo.load(root)
        entries = [repo.entry(i) for i in a.entries] or repo.entries
        records = [repo.sources[s] for s in sorted({s for e in entries for s in e.cited() if s in repo.sources})]
        pages = open_all(records, a.cache)
        if a.save_text:
            save_text(a.save_text, pages)
        return _report(check_sources(repo, entries, pages))
    if a.cmd == "collect":
        task = a.task.read_text(encoding="utf-8") if a.task else ""
        bundle, _, found = pipeline.collect(root, task, a.number, a.round, _read_json(a.answer), _signed(a.signed), a.cache, name=a.name)
        write_json(a.out, bundle)
        print(f"Drafted {bundle['entry']['id']}")
        return _report(found)
    if a.cmd == "apply":
        entry = pipeline.install(Repo.load(root), _read_json(a.bundle))
        print(entry.id)
        return _report(validate(root, entry.id))
    if a.cmd == "check":
        outcome = pipeline.check(root, a.entry, a.round, _read_json(a.answer), _signed(a.signed), a.cache)
        write_json(a.out, outcome)
        print(f"{a.entry}: {outcome['verification']['result']}")
        return 0
    if a.cmd == "settle":
        entry = pipeline.settle(root, _read_json(a.review), a.promote)
        print(entry.meta["verification"]["result"])
        return _report(validate(root, entry.id))
    if a.cmd == "prompt":
        repo = Repo.load(root)
        system, _ = pipeline.prompt(a.job, root)
        if a.job == "collector":
            user, shape = pipeline.collector_message(repo, a.task.read_text(encoding="utf-8"), a.number), "draft"
        else:
            e = repo.entry(a.entry)
            pages = open_all([repo.sources[s] for s in sorted(e.cited())], a.cache)
            user, shape = pipeline.verifier_message(repo, e, pages, config("agents", root)["limits"]["max_source_chars"]), "review"
        print(system, user, "Answer with one JSON object of this shape and nothing else:", (root / "schema" / f"{shape}.schema.json").read_text(encoding="utf-8"), sep="\n\n---\n\n")
        return 0
    if a.cmd == "promote":
        print(f"{pipeline.promote(root, a.entry).id} is marked verified")
        return 0
    if a.cmd == "summary":
        print(summary(root, a.entry))
        return 0
    if a.cmd == "unchecked":
        repo = Repo.load(root)
        return _report([Finding("error", "unearned-check", repo.rel(e.path), "set status to working, last_verified to null and verification to null; the check comes after this is merged")
                        for e in map(repo.entry, a.entries) if e.meta.get("status") != "working" or e.meta.get("verification") or e.meta.get("last_verified")])
    if a.cmd == "source-id":
        print(source_id(a.url))
        return 0
    if a.cmd == "who":
        print(config("agents", root)[a.job]["provider"])
        return 0
    n, s = catalog.build(root, a.out)
    print(f"{n} entries and {s} sources written to {a.out}")
    return 0
