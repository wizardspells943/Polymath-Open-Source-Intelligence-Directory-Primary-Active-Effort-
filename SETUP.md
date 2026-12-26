# Setting it up

Everything here is done by Steve, in this order. It takes one sitting. Never paste a key into a chat, an issue or a file: this repo is public. Each key goes straight from the site that makes it into GitHub's own secrets page.

## 1. Merge the setup pull request

The workflows only start to work once they are on `main`. Merging also makes the labels by itself.

## 2. Set two rules for workflows

Open **Settings**, **Actions**, **General**.

1. Under **Approval for running fork pull request workflows from contributors**, pick **Require approval for all external contributors** and press **Save**. A stranger's pull request then runs nothing until you allow it.
2. Under **Workflow permissions**, turn on **Allow GitHub Actions to create and approve pull requests** and press **Save**. Leave the choice above it on read only. The workflow can open pull requests with this. Nothing in it approves or merges one.

## 3. Make the locked place for the keys

Open **Settings**, **Environments**, press **New environment**, name it `ai-keys` and press **Configure environment**. Under **Deployment branches**, choose the option for selected branches, press **Add deployment branch or tag rule**, type `main` and press **Add rule**.

This is what keeps the keys safe in a public repo: only a run from `main` can read them. Do it before you add a key, and add the keys here, not on the repo's general secrets page.

## 4. Add the Grok key

1. Sign in at https://console.x.ai. Under **Billing**, buy a small amount of prepaid credit and leave automatic top-up off. The credit is then the most it can ever spend.
2. Create an API key.
3. Back in the `ai-keys` environment, press **Add environment secret**, name it `XAI_API_KEY`, paste the key and press **Add secret**.

A Grok subscription doesn't include API use, so this is paid separately.

## 5. Add the Claude key

Pick one of the two, and add it in the same place.

- **With a Claude plan:** in a terminal on your computer, where Claude Code is installed, run `claude setup-token` and sign in. Save the token it prints as `CLAUDE_CODE_OAUTH_TOKEN`. Runs then count toward the plan's limits.
- **Pay per use:** make a key at https://platform.claude.com and save it as `ANTHROPIC_API_KEY`.

## 6. Protect the main branch

**Settings**, **Rules**, **Rulesets**, **New branch ruleset**. Target the default branch, require a pull request, and require the status check named `validate`. Then set the ruleset to active.

## 7. Run the first one

1. **Issues**, **New issue**, **Research task**. Ask for one narrow subject.
2. Add the label `status:ready`. That starts the two AIs.
3. When the label changes to `status:your-call`, open the pull request. It lists every claim, its grade and what the checker said. Merge it to mark the entry verified, or close it.

If the label turns to `status:needs-attention`, the comment on the issue links to the step that stopped.

## Day to day

| You want to | Do this |
|---|---|
| Look at a stranger's pull request | Open **Files changed** first. An entry or a source is what you'd expect. Anything in `.github`, `polymath`, `config`, `prompts` or `schema` changes how the project works, so read it closely or ask an AI to, before you allow its checks or merge it. |
| Have an entry checked that is already on `main` | **Actions**, **check-entry**, **Run workflow**, and type its id. That is how a contributor's entry, or one of the three samples, becomes verified. |
| Swap an AI | Change `provider` and `model` in `config/agents.yaml`. Add the secret that file names to `ai-keys`, if it is new. |
| Rule on a disputed entry | Open its pull request. Both views are under `disputes`. Merge it as disputed, close it, or edit the issue and add `status:ready` again for a new draft. |
| Add a topic | Add a line to `config/taxonomy.yaml`. |
| Use an AI with no key | `python -m polymath prompt collector --task task.md --number 12` prints what to paste into its chat. Feed the answer back with `collect --answer`. |
| Stop everything | **Actions**, **research**, the **...** menu, **Disable workflow**. The same for **check-entry**. |

## Who can spend your money

Only you. Anyone can open an issue or a pull request, and neither starts an AI.

- The AIs start when **your** account adds `status:ready`, or when you press **Run workflow**. A label or a re-run by anyone else is ignored, also by someone you have given write access.
- Pull requests from forks get no keys from GitHub, and the one workflow that runs on them uses none.
- The jobs with a key run the scripts on `main`, never the ones on a working branch.
- `tests/test_workflow.py` checks these rules each time something changes.

Somebody you give write access to could still harm the project in other ways, so give it only to people you trust.

## What it costs

Expect roughly 20 to 60 cents for a round at pay-per-use prices of December 2026, with Grok drafting and Claude Sonnet checking. That is an estimate, not a measurement: each real run prints what it used. An entry takes one to three rounds. With a Claude plan, only the Grok part is billed. `config/agents.yaml` limits the rounds and the most that one Claude run may cost.

## On your own computer

With Python 3.13 installed, in the repo's folder:

```
python -m pip install -r requirements.txt
python -m polymath validate
python -m polymath check-sources PH-NUC-9001
python -m pytest -q
```

`check-sources` opens the real pages, so it is also the quickest way to test the links in the three samples.
