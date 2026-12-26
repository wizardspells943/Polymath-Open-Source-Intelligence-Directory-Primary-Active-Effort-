# Project goals

## Mission
Build the Polymath Open-Source Intelligence Directory: a structured, multi-agent OSINT knowledge base across STEM fields, where entries are linked into one navigable graph, and where AI can visualize, graph, research and interpret cross-domain data.

## Goals
1. **Public front end.** An open-source directory that people can browse, search and read. It is built and released separately from the back end.
2. **Private back end ("black box").** Holds the data store, ingest and build pipeline, agent workflows and the staging-to-verified review step. It stays private until the product is ready to ship. (Changed Dec 25, 2026: the agent workflow and the review step are public, see `DECISIONS.md`.)
3. **Node interconnectivity.** Entries link to each other through a typed edge taxonomy. Relationships are traceable and checkable, not just listed.
4. **Clustering at scale.** Once the directory grows, clusters and centrality should keep the graph readable. Leiden clustering and betweenness centrality are the planned methods.
5. **Cybersecurity-hardened data layer.** Encryption at rest, role-based access, a tamper-evident audit log, and source hashing so every entry can be traced to its origin.
6. **Two-AI collaboration.** Both AI collaborators work from the same repo, using the hand-off files (`STATUS.md`, `TASKS.md`, `DECISIONS.md`) so either can pick up the work cold.
7. **Verified content.** Every entry has sources and passes a review step before it is published.

## Out of scope for now
- Writing application code or the API. This phase only defines goals and tasks.
- Public launch of the product. The repo itself is open source since Dec 25, 2026.

## Open questions
- Which AI is the second collaborator (the master plan calls it Agent B), and where its existing files live.
