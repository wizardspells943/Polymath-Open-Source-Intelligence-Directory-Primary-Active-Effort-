# Code map

One line per directory or key file. Update this in the same commit whenever something is added, moved or removed.

| Path | What it is |
|---|---|
| `README.md` | Start here: what the directory is, how to read it, how to take part |
| `CONTRIBUTING.md` | How anybody can report a mistake, ask for an entry or send one in |
| `LICENSE`, `LICENSE-CC-BY-4.0.txt` | MIT for the code; CC BY 4.0 for `entries/` and `sources/` |
| `CODEMAP.md` | This map: read first, before searching the code |
| `STATUS.md` | What is done, in progress and next: the hand-off file between sessions and agents |
| `GOALS.md` | Project goals, scope and open questions |
| `TASKS.md` | Task list with status, grouped by workstream |
| `DECISIONS.md` | Each design decision, with its date and reason |
| `AGENTS.md` | The rules every AI follows here. `CLAUDE.md` only points to it |
| `SETUP.md` | The steps only Steve can do, in order, and how to use it day to day |
| `config/agents.yaml` | Which AI drafts and which one checks. Swap them here |
| `config/taxonomy.yaml` | The topic list |
| `config/grading.yaml` | How sources and claims are graded |
| `prompts/` | What the collector and the verifier are told |
| `schema/` | The formats: an entry, a source, and what each AI hands back |
| `entries/<domain>/` | The entries. A block of fields on top, text for people below |
| `sources/` | One file per source, shared by every entry that cites it |
| `polymath/` | The scripts. `python -m polymath --help` lists the commands |
| `polymath/validate.py` | The checks that need no internet |
| `polymath/sources.py` | Opens links and looks for the quoted words |
| `polymath/providers.py` | Talks to Grok, OpenAI and Claude |
| `polymath/pipeline.py` | Draft, check and settle: the steps between the two AIs |
| `tests/` | Proof that the checks catch bad entries, and a dry run of the workflow |
| `.github/workflows/research.yml` | Runs the two AIs on an issue labelled `status:ready` |
| `.github/workflows/check-entry.yml` | Has the second AI check an entry that is already on `main` |
| `.github/workflows/validate.yml` | The gate on every pull request |
| `.github/workflows/labels.yml` | Makes the labels in `.github/labels.json` |
| `.github/ISSUE_TEMPLATE/` | The forms for a research task and for a mistake |
