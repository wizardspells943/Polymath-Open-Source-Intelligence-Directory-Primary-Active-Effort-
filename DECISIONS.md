# Decisions

Newest first. Each one has a date, what was decided and why. A proposal stays a proposal until Steve merges it.

## Dec 25, 2026: open source (decided by Steve)

1. **The repo is public and stays public,** so that anybody can work on it and learn, and to help the scientific community advance research in STEM. This replaces the earlier plan to keep it private until the product is complete. The agent workflow and the review step, which `GOALS.md` listed under the private back end, are therefore public too.
2. **MIT for the code, CC BY 4.0 for the entries and source records.**
3. **Only the owner's account can start a paid run.** Issues, labels, re-runs and pull requests by anyone else don't. The keys sit in a GitHub environment that only `main` can read. An entry sent in by hand starts unchecked, whatever it says about itself.

## Dec 25, 2026: the two-AI setup (proposed in the setup pull request)

1. **The AIs answer, the scripts write.** Neither AI holds a key to the repo. Each hands back JSON, and plain code checks it, writes the files and opens the pull request. A page that tries to trick an AI therefore can't make it change the repo.
2. **The jobs that hold an AI key can't write, and the jobs that can write hold no AI key.** If one step goes wrong, it can't do the damage of both.
3. **Either AI can be swapped in `config/agents.yaml`.** Grok drafts and Claude checks to begin with, because two companies' models are less likely to share a mistake. The plan of Dec 21 used Claude's own GitHub action. A shared script replaced it so that both jobs work the same way whichever AI has them.
4. **A pass needs a real quote.** The checker has to give the words that back each claim. The script looks for them on the page and turns the pass into a "change" when they aren't there.
5. **Verified takes Steve.** The check writes `verified` in the pull request. It takes effect only when Steve merges.
6. **At most two rounds of changes.** After that the entry is marked disputed with both views in it, and Steve decides. This also caps the cost.
7. **The entry number is the issue number,** so that two runs can never pick the same one. Numbers from 9001 are samples.
8. **Claims, hypotheses and open questions are separate lists,** as Steve asked. The checks refuse a hypothesis that is also listed as a claim.
9. **Primary sources only.** News, reviews and social posts are refused as the only backing for a claim. The plan's search of X was dropped for that reason.
10. **The entry format is version 0.1, a stand-in.** An earlier format, topic list and set of entries exist outside this repo. When they are moved in, that format wins, and `schema/`, `config/taxonomy.yaml` and the checks get fitted to it. The topic list covers STEM only, so an entry on another field is refused until a topic for it is added.
11. **An entry can hold a study record** (design, people, sizes, results, limits), so that reviews of published research can feed in later.
