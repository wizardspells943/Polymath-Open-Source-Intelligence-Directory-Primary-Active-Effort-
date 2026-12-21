# Tasks

Status: `[ ]` not started, `[~]` in progress, `[x]` done. Owner is Steve unless noted.

## Repository and hand-off
- [x] Create the repository and add the README
- [x] Add `CODEMAP.md` and `STATUS.md`
- [x] Add `GOALS.md` and `TASKS.md`
- [ ] Add `AGENTS.md` (rules for each AI collaborator)
- [ ] Add `DECISIONS.md` (record each architecture decision with a date and reason)
- [ ] Decide public or private visibility for the repo

## Assets to migrate into the repo
- [ ] Locate the existing project files (bots, schema, DB pipeline, flagship entry, media pipeline)
- [ ] Move the schema and entries into the repo, with a short description of each folder in `CODEMAP.md`
- [ ] Move the build pipeline and tests
- [ ] Move the bot prompts used by the agents

## Planning (no code yet)
- [ ] Write the entry format: required fields, source requirements, edge types
- [ ] Write the edge taxonomy for node interconnectivity
- [ ] Define the review workflow from staging to verified
- [ ] Define the access roles for the private back end
- [ ] Define the audit-log and source-hash requirements

## Collaboration
- [ ] Identify the second AI collaborator and its file location
- [ ] Agree which AI owns engineering and which owns content (per the master plan)

## Later phases (see Project Master File)
- [ ] CI checks for schema and link validation
- [ ] Clustering design and test dataset
- [ ] Front-end design
- [ ] Back-end API design
