"""Runs the real steps of .github/workflows/research.yml on this machine.

GitHub is replaced by a local git remote and a stand-in `gh` that writes down what it was told. The AI is a stand-in too.
It shows that the steps fit together. It does not show that GitHub's settings or the real services are right.
"""
import json
import os
import re
import shutil
import subprocess
import sys

import pytest

from conftest import REAL
from polymath.core import load_yaml, source_id

SRC = source_id("https://lab.example.org/cart")
FLOWS = {p.stem: load_yaml(p.read_text(encoding="utf-8")) for p in (REAL / ".github/workflows").glob("*.yml")}
FLOW = FLOWS["research"]
pytestmark = pytest.mark.skipif(not shutil.which("jq") or os.name == "nt", reason="needs bash and jq")


@pytest.fixture
def github(tmp_path, draft, review):
    def git(*a, cwd):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", *a], cwd=cwd, check=True, capture_output=True)

    main = tmp_path / "main"
    shutil.copytree(REAL, main, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", "dist", "out", "entries", "sources"))
    (main / "entries").mkdir()
    cfg = main / "config/agents.yaml"
    cfg.write_text(cfg.read_text(encoding="utf-8").replace("provider: grok", "provider: claude").replace("model: grok-4.7", "model: stand-in"), encoding="utf-8")
    git("init", "-q", "-b", "main", cwd=main)
    git("add", ".", cwd=main)
    git("commit", "-qm", "start", cwd=main)
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "clone", "-q", "--bare", str(main), str(remote)], check=True)

    bin_ = tmp_path / "bin"
    bin_.mkdir()
    (bin_ / "draft.json").write_text(json.dumps(draft))
    (bin_ / "review.json").write_text(json.dumps(review).replace("SRC", SRC))
    (bin_ / "claude").write_text(f"""#!{sys.executable}
import json, sys
job = "review" if "Your job: verifier" in sys.argv[sys.argv.index("--system-prompt") + 1] else "draft"
print(json.dumps({{"is_error": False, "structured_output": json.load(open({str(bin_)!r} + "/" + job + ".json"))}}))
""")
    (bin_ / "gh").write_text(f"""#!{sys.executable}
import json, sys
open({str(bin_)!r} + "/gh.log", "a").write(json.dumps(sys.argv[1:]) + "\\n")
if sys.argv[1:3] == ["issue", "view"]:
    print("Speed of the cart")
""")
    for name in ("claude", "gh"):
        (bin_ / name).chmod(0o755)
    return tmp_path


def run_job(root, job, where, round_no=1, outputs=None, flow="research", entry=""):
    """Do what a runner does: each checkout and each `run` step in order, passing outputs along."""
    outputs = outputs or {}
    branch = "research/issue-7" if flow == "research" else f"check/{entry}"
    where.mkdir()
    steps = {}

    def fill(text):
        def value(m):
            expr = m.group(1).strip()
            for pattern, table in ((r"steps\.(\w+)\.outputs\.(\w+)", steps), (r"needs\.(\w+)\.outputs\.(\w+)", outputs)):
                hit = re.fullmatch(pattern, expr)
                if hit:
                    return table.get(hit.groups(), "")
            return {"github.event.repository.default_branch": "main", "github.event_name": "issues", "github.event.issue.title": "Speed of the cart",
                    "github.event.issue.body": "How fast was it? $(touch pwned) `touch pwned`", "github.token": "stand-in", "env.BRANCH": branch, "inputs.entry": entry}.get(expr, "")
        return re.sub(r"\$\{\{(.*?)\}\}", value, text)

    base = {"PATH": f"{root / 'bin'}{os.pathsep}{os.path.dirname(sys.executable)}{os.pathsep}{os.environ['PATH']}", "HOME": str(root), "ISSUE": "7", "ROUND": str(round_no),
            "BRANCH": branch, "ENTRY": entry, "GH_REPO": "o/r", "RUN_URL": "https://example.org/run", "HTTPS_PROXY": "http://127.0.0.1:9", "CLAUDE_CODE_OAUTH_TOKEN": "stand-in",
            "GITHUB_RUN_ID": "1", "GITHUB_JOB": job, "GITHUB_ACTIONS": "true"}
    spec = FLOWS[flow]["jobs"][job]
    for step in spec["steps"]:
        script, rule = step.get("run"), step.get("if", "")
        if rule == "inputs.round > 1" and round_no == 1:
            continue
        if step.get("uses", "").startswith("actions/checkout@"):
            to = where / step.get("with", {}).get("path", ".")
            subprocess.run(["git", "clone", "-q", "-b", fill(step.get("with", {}).get("ref", "main")), str(root / "remote.git"), str(to)], check=True)
        if step.get("uses", "").startswith("actions/download-artifact@"):
            name = step["with"]["name"] + ".json"
            (where / "out").mkdir(exist_ok=True)
            shutil.copy(root / name, where / "out" / name)
        if not script or "install" in script:
            continue
        hit = re.fullmatch(r"steps\.(\w+)\.outputs\.(\w+) (==|!=) '(\w+)'", rule)
        if hit and (steps.get(hit.groups()[:2]) == hit[4]) != (hit[3] == "=="):
            continue
        env = {k: fill(str(v)) for k, v in {**spec.get("env", {}), **step.get("env", {})}.items()}
        env = {k: v for k, v in env.items() if v or k not in base}
        out = root / f"{job}-output.txt"
        out.write_text("")
        done = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", fill(script)], cwd=where, env={**base, **env, "GITHUB_OUTPUT": str(out)}, capture_output=True, text=True)
        assert done.returncode == 0, f"{job}: {step.get('name')}\n{done.stdout}\n{done.stderr}"
        for line in out.read_text().splitlines():
            key, _, value = line.partition("=")
            steps[step.get("id"), key] = value
    for name in ("draft.json", "review.json"):
        if (where / "out" / name).exists():
            shutil.copy(where / "out" / name, root / name)
    return {(job, k): v for (_, k), v in steps.items()}


def trip(root, round_no=1):
    run_job(root, "draft", root / f"draft-{round_no}", round_no)
    found = run_job(root, "publish", root / f"publish-{round_no}", round_no)
    run_job(root, "check", root / f"check-{round_no}", round_no, found)
    result = run_job(root, "settle", root / f"settle-{round_no}", round_no, found)["settle", "result"]
    calls = [json.loads(line) for line in (root / "bin/gh.log").read_text().splitlines()]
    (root / "bin/gh.log").unlink()
    return result, calls


def on_branch(root, path):
    return subprocess.run(["git", "--git-dir", str(root / "remote.git"), "show", f"research/issue-7:{path}"], check=True, capture_output=True, text=True, encoding="utf-8").stdout


ENTRY = "entries/PH/PH-CLM-0007-speed-of-the-test-cart-in-2020.md"


def test_a_good_task_ends_in_a_pull_request_for_steve(github):
    result, calls = trip(github)
    assert result == "pass"
    text = on_branch(github, ENTRY)
    assert "status: verified" in text and "ran_on: github-actions" in text
    created = next(c for c in calls if c[:2] == ["pr", "create"])
    assert created[created.index("--label") + 1] == "status:your-call" and created[created.index("--head") + 1] == "research/issue-7"
    assert ["workflow", "run", "validate.yml", "--ref", "research/issue-7"] in calls
    assert not list(github.rglob("pwned")), "text from an issue was run as a command"
    assert not any(c[:2] == ["pr", "merge"] for c in calls)


def test_a_bad_claim_goes_round_and_then_to_steve(github):
    path = github / "bin/review.json"
    review = json.loads(path.read_text())
    review["claims"][0] |= {"verdict": "dispute", "reason": "The page gives another figure.", "fix": None}
    path.write_text(json.dumps(review))
    for round_no in (1, 2):
        result, calls = trip(github, round_no)
        assert result == "changes_requested" and not any(c[:2] == ["pr", "create"] for c in calls)
        assert ["workflow", "run", "research.yml", "--ref", "main", "-f", "issue=7", "-f", f"round={round_no + 1}"] in calls
    result, calls = trip(github, 3)
    assert result == "disputed" and "status: disputed" in on_branch(github, ENTRY)
    created = next(c for c in calls if c[:2] == ["pr", "create"])
    assert created[created.index("--label") + 1] == "status:disputed"


def test_an_entry_on_main_can_be_checked_by_hand(github):
    trip(github)
    remote = ["git", "--git-dir", str(github / "remote.git")]
    subprocess.run([*remote, "update-ref", "refs/heads/main", "research/issue-7"], check=True)  # Steve merges
    review = json.loads((github / "bin/review.json").read_text())
    review["claims"][0] |= {"verdict": "change", "reason": "The page has a newer figure.", "fix": "Use the newer figure."}
    (github / "bin/review.json").write_text(json.dumps(review))
    run_job(github, "check", github / "again-1", flow="check-entry", entry="PH-CLM-0007")
    run_job(github, "settle", github / "again-2", flow="check-entry", entry="PH-CLM-0007")
    text = subprocess.run([*remote, "show", f"check/PH-CLM-0007:{ENTRY}"], check=True, capture_output=True, text=True, encoding="utf-8").stdout
    assert "status: working" in text and "last_verified: null" in text and "result: changes_requested" in text
    created = next(json.loads(line) for line in (github / "bin/gh.log").read_text().splitlines() if '"create"' in line)
    assert created[created.index("--head") + 1] == "check/PH-CLM-0007"


# --- what a stranger can and can't do ---

def allowed(rule, **github):
    """Work out a workflow's `if` the way GitHub does. Names it doesn't know stop the test."""
    text = rule.replace("&&", " and ").replace("||", " or ")
    text = re.sub(r"github\.([\w.]+)", lambda m: repr(github.get(m[1], "")), text)
    assert not re.search(r"\b(inputs|env|secrets|contains|always)\b", text)
    return bool(eval(" ".join(text.split()), {"__builtins__": {}}))


OWNER, BOT, STRANGER, HELPER = "steve", "github-actions[bot]", "stranger", "helper-with-write-access"


@pytest.mark.parametrize("event, label, sender, starter, runs", [
    ("issues", "status:ready", OWNER, OWNER, True),
    ("issues", "status:ready", STRANGER, STRANGER, False),
    ("issues", "status:ready", HELPER, HELPER, False),
    ("issues", "status:ready", OWNER, HELPER, False),  # someone else presses re-run
    ("issues", "question", OWNER, OWNER, False),
    ("issues", "status:ready", BOT, BOT, False),
    ("workflow_dispatch", "", OWNER, OWNER, True),
    ("workflow_dispatch", "", BOT, BOT, True),  # the workflow asking for its own next round
    ("workflow_dispatch", "", STRANGER, STRANGER, False),
    ("workflow_dispatch", "", HELPER, HELPER, False),
    ("pull_request", "status:ready", OWNER, OWNER, False),
])
def test_only_the_owner_starts_a_paid_run(event, label, sender, starter, runs):
    who = {"event_name": event, "event.label.name": label, "event.sender.login": sender, "actor": sender, "triggering_actor": starter, "repository_owner": OWNER}
    assert allowed(FLOW["jobs"]["draft"]["if"], **who) is runs
    if event == "workflow_dispatch":
        assert allowed(FLOWS["check-entry"]["jobs"]["check"]["if"], **who) is (starter == OWNER)


def test_every_other_paid_job_waits_for_the_first():
    jobs = FLOW["jobs"]
    assert jobs["publish"]["needs"] == "draft" and jobs["check"]["needs"] == "publish" and set(jobs["settle"]["needs"]) == {"publish", "check"}
    assert not any("always()" in str(j.get("if")) for j in jobs.values())


def test_nothing_a_stranger_sends_starts_a_workflow_with_keys_or_write_access():
    for name, flow in FLOWS.items():
        events = set(flow[True] if True in flow else flow["on"])  # YAML reads a bare `on` as true
        assert events <= {"issues", "workflow_dispatch", "pull_request", "push"}, name  # never pull_request_target, issue_comment or workflow_run
        if "pull_request" in events:
            assert "secrets." not in json.dumps(flow) and flow["permissions"] == {"contents": "read"} and not any("permissions" in j for j in flow["jobs"].values())
        if "push" in events:
            assert flow[True]["push"]["branches"] == ["main"]
        if "issues" in events:
            assert flow[True]["issues"] == {"types": ["labeled"]}


def test_issue_forms_never_add_a_label():
    for form in (REAL / ".github/ISSUE_TEMPLATE").glob("*.yml"):
        assert "labels" not in load_yaml(form.read_text(encoding="utf-8"))


def test_keys_are_only_read_where_the_branch_rule_applies():
    """Jobs with a key sit in the `ai-keys` environment and run the scripts on main, not the ones on a working branch."""
    for flow in FLOWS.values():
        for name, job in flow["jobs"].items():
            if "secrets." not in json.dumps(job):
                continue
            assert job["environment"] == "ai-keys", name
            for step in job["steps"]:
                if step.get("uses", "").startswith("actions/checkout@"):
                    assert step["with"]["persist-credentials"] is False
                    assert "ref" not in step["with"] or step["with"]["path"] == "branch"


def test_jobs_with_an_ai_key_cannot_write_and_the_others_have_no_key():
    seen = 0
    for flow in (FLOW, FLOWS["check-entry"]):
        assert flow["permissions"] == {}
        for name, job in flow["jobs"].items():
            has_key = "secrets." in json.dumps(job)
            seen += has_key
            assert not (has_key and "write" in job["permissions"].values()), name
            assert has_key == (name in ("draft", "check"))
    assert seen == 3
    for flow in FLOWS.values():
        for job in flow["jobs"].values():
            for step in job["steps"]:
                assert "${{" not in step.get("run", "").replace("${{ steps.", ""), "values go in through env, never into the script text"
                if "uses" in step:
                    assert re.search(r"@[0-9a-f]{40}$", step["uses"]), "outside actions are fixed to one exact version"
