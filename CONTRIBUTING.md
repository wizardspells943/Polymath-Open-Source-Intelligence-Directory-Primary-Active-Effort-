# Taking part

Anybody can help, at any level. If something here is unclear, open an issue and ask. That is a contribution too.

## Report a mistake

Open an [issue](../../issues/new/choose), pick **Report a mistake**, and say which entry, what is wrong and which source shows it. This is the most useful thing you can do.

## Ask for an entry

Open an [issue](../../issues/new/choose) and pick **Research task**. Ask for one narrow subject, and add any papers or data you already know.

Opening an issue doesn't start the AIs, because each run costs money. Steve picks the tasks to run.

## Fix or write an entry yourself

You need a GitHub account. For a small fix, GitHub's pencil button on a file makes the fork, the branch and the pull request for you.

1. **Fork** the repo and make a branch.
2. **Edit the entry,** or copy an existing one to start a new one. Open an issue for a new entry first, and use its number: issue 57 on nuclear physics becomes `PH-NUC-0057`.
3. **Back every claim.** Quote the exact words from a primary source that you opened yourself: the paper, the dataset, the agency or the lab. News, reviews and social posts don't count. Each source has a file in `sources/`, and `python -m polymath source-id <web address>` prints the name to give it.
4. **Mark it unchecked.** Set `status: working`, `last_verified: null` and `verification: null`, also when you change an entry that was verified. It gets a new check after it is merged.
5. **Say who wrote it.** If an AI helped, put its company and model there instead, and say so in the pull request.

   ```yaml
   provenance:
     collector:
       provider: human
       model: your-github-name
       prompt: by-hand
       run: your-github-name-2027-01-15
       ran_on: local
     created_at: '2027-01-15T09:00:00Z'
     task: 'issue #57'
   ```

6. **Run the checks** if you can. You need Python 3.13.

   ```
   python -m pip install -r requirements.txt
   python -m polymath validate
   python -m pytest -q
   ```

7. **Open a pull request.** The same checks run there. If this is your first one, they wait for Steve to allow them.

## Change the scripts, the format or the topic list

Open an issue first and say what you want to change and why. Keep each pull request to one thing, and add a test when you change a check.

## Ground rules

- Never make up a number, a quote, a date or a source. If you don't know, write it under open questions.
- Keep your own ideas under hypotheses.
- Leave out anything that would help someone hurt people.
- Never put a key, a password or anyone's private details in a file, an issue or a pull request. Everything here is public.
- Be kind, and argue with the source and not with the person.

## Licenses for what you add

By sending a contribution you agree that it comes in under the same licenses as the rest: [CC BY 4.0](LICENSE-CC-BY-4.0.txt) for anything in `entries/` and `sources/`, and [MIT](LICENSE) for everything else. Only send what is yours to share.
