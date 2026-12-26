# Tasks

Status: `[ ]` not started, `[~]` in progress, `[x]` done. Owner is Steve unless noted.

## Repository and hand-off
- [x] Create the repository and add the README
- [x] Add `CODEMAP.md` and `STATUS.md`
- [x] Add `GOALS.md` and `TASKS.md`
- [x] Add `AGENTS.md` (rules for each AI collaborator)
- [x] Add `DECISIONS.md` (record each architecture decision with a date and reason)
- [x] Decide public or private visibility for the repo (public, Dec 25, 2026)
- [x] Choose licenses (MIT for code, CC BY 4.0 for entries)
- [x] Add a contributing guide (`CONTRIBUTING.md`)
- [ ] Do the steps in `SETUP.md`
- [ ] Run the first real task on GitHub and note what it cost

## Assets to migrate into the repo
- [ ] Locate the existing project files (bots, schema, DB pipeline, flagship entry, media pipeline)
- [ ] Move the schema and entries into the repo, with a short description of each folder in `CODEMAP.md`. The schema replaces the stand-in in `schema/`; fit `config/taxonomy.yaml` and the checks to it
- [ ] Move the build pipeline and tests
- [ ] Move the bot prompts used by the agents

## Planning (no code yet)
- [~] Write the entry format: required fields, source requirements, edge types (stand-in 0.1 in `schema/`)
- [~] Write the edge taxonomy for node interconnectivity (eight link types in `schema/entry.schema.json`)
- [x] Define the review workflow from staging to verified (`AGENTS.md`, `.github/workflows/research.yml`)
- [ ] Define the access roles for the private back end
- [~] Define the audit-log and source-hash requirements (each entry records who drafted and checked it, with a hash of what was checked and of each page a script could read)

## Collaboration
- [~] Identify the second AI collaborator and its file location (Grok drafts, Claude checks; either can be swapped in `config/agents.yaml`)
- [ ] Agree which AI owns engineering and which owns content (per the master plan)

## Later phases (see Project Master File)
- [x] CI checks for schema and link validation (`.github/workflows/validate.yml`)
- [ ] Clustering design and test dataset
- [ ] Front-end design
- [ ] Back-end API design
- [ ] Regular re-check of verified entries older than 180 days
