# Polymath Open-Source Intelligence Directory

This project is open source so that anybody can work on it and learn, and to help the scientific community advance research in STEM.

A structured, multi-agent OSINT knowledge base on the topics of Science, Technology, Engineering, and Mathematics. The goal of this is to push innovation in the field by making a dedicated software that can take complex topics across these fields and use AI to visualize and graph them into understandable and interactive interfaces for scientists.

"Open-source intelligence" (OSINT) means knowledge built only from sources that anyone can open: papers, datasets, and what agencies and labs publish themselves.

## Where it stands

It is early. There are three sample entries, and none is marked verified yet. `STATUS.md` says what is done and what comes next.

## Read an entry

Entries are plain text files in [`entries/`](entries), sorted by field. The text for people is at the bottom of each file. The block above it holds the same facts in a form that programs and AIs can use:

- **Claims:** what a source shows. Each one quotes the words that back it and names the source.
- **Hypotheses:** ideas that go beyond the sources, each with what would change our mind.
- **Open questions:** what nobody has shown yet, or what we couldn't find.

Two grades say how far to trust a claim. The number is for the claim: 1 is confirmed, 2 probably true, 3 possibly true, and it goes down to 5 for improbable and 6 for can't be judged. The letter is for the source, from A for completely reliable to F for can't be judged.

An entry's status is `working` (drafted, don't rely on it), `verified` (every claim checked and approved), `disputed` or `retired`.

## How an entry is made

1. Someone asks for one in an issue.
2. One AI finds the sources and drafts it. Automatic checks refuse a dead link, a missing source, a duplicate or an unknown topic.
3. A second AI, from another company, reads the sources and judges every claim.
4. Steve, who runs the project, reads the result and decides whether it goes in.

`AGENTS.md` has the rules that both AIs follow. `DECISIONS.md` says why it is built this way.

## Take part

You don't need to write code. Report a mistake, ask for an entry, or fix one: [`CONTRIBUTING.md`](CONTRIBUTING.md) shows how. `CODEMAP.md` says where everything is.

## Licenses

| What | License |
|---|---|
| The entries and source records, in `entries/` and `sources/` | [CC BY 4.0](LICENSE-CC-BY-4.0.txt): use, share and change them, as long as you credit the Polymath Open-Source Intelligence Directory and say what you changed |
| Everything else: the scripts, prompts, formats and documents | [MIT](LICENSE) |

Short quotes in the entries belong to the sources they come from.
