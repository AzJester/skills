# What to read for

Tools find patterns. These are the things only a reader finds. Read the section that fits, starting with the code that does the most damage when it is wrong.

## Contents

1. Does it do the job
2. Edges
3. When something fails
4. Data and money
5. Two things at once
6. Security
7. Code an AI wrote
8. Tests
9. Proving a finding

## 1. Does it do the job

- Say in one sentence what the change is supposed to do. Then find the lines that do it. If you cannot, that is the first finding.
- Is it joined up? Search for each function's name and see who calls it besides the tests. Look for the screen, the command or the schedule that starts it. A tidy module nobody calls is not done.
- Follow one real input from the door to the end. Write down the value at each step.
- Read each condition out loud, then its opposite. Off by one, `and` where it needs `or`, `<` where it needs `<=`.
- Is anything computed and never used, or returned and never checked?
- Do the name, the comment and the code agree? When they do not, one of them is wrong.
- Who else calls this? A change that is right here can break them.

## 2. Edges

Empty, one, many and far too many. Zero, negative and huge. Missing, null and an empty string. Duplicates. Spaces, capitals, accents and emoji. The last day of the month, February 29, midnight and the hour that repeats when clocks go back. A file that is empty, locked or half written. The first run, when nothing exists yet. The second run, when something does: start it, use it, stop it and start it again.

Every setting left out, one at a time. A missing setting often turns into the word `undefined` or `None` and carries on, and then a date filter matches everything.

## 3. When something fails

- What happens when the network, the disk, the database or the other service says no? Or says nothing for ten minutes?
- After a failure halfway through, what is left behind? Can it run again safely?
- Does the error reach a person who can act on it, with enough detail to act?
- Is a failure ever turned into a normal-looking answer? This is the worst kind, because nobody goes looking.
- Do retries repeat something that must happen once, such as a payment or an email?
- Can one bad request stop it for everyone? Send an empty one, a broken one and an apostrophe. Then ask what brings it back, and what the restart does.
- Does the screen say it worked without looking at the answer? Refuse something on purpose and see.

## 4. Data and money

- Money in floating point. Rounding once per line or once per total. Which way halves go: Python's `round` sends 2.5 to 2, and 2.675 to two places comes out 2.67. The currency.
- Units. Feet or meters, seconds or milliseconds, bytes or megabytes.
- Time zones. Stored in one, shown in another.
- A change to a stored format: what happens to records written yesterday?
- Deletes and updates with a filter that could be empty, or turn into the word `undefined`, `null` or `None`.

## 5. Two things at once

- Check, then act: can something change in between?
- Shared state touched from two threads, two requests or two copies of the service.
- Two people editing the same record. Does the second one silently win?
- Locks taken in different orders. Locks held while waiting on the network.

## 6. Security

- Everything from outside is hostile until checked: forms, headers, file names, file contents, other services, model output.
- For each action, ask who is allowed to do it and where the code checks. A hidden button is not a check. Change an ID in the address and see whether it hands over someone else's record.
- Sign-in that happens in front of the code, on a proxy or a company page. Can someone reach the program without going through it? Can the request itself say who is asking, in a header or a field?
- Values glued into queries, commands, file paths, web pages or prompts.
- Secrets in the code, the logs, the error messages or the build. A signing key left at "change-me" lets anyone sign in as anyone.
- What does an error page show a stranger?
- Model output that gets run, saved or sent. Treat it like text from a stranger. If the product itself is an AI product, `ai-red-team` attacks it from the outside.

## 7. Code an AI wrote

It compiles, it reads well and it is confident. Look for these before anything else:

- **Things that do not exist.** A package, function, option or endpoint that sounds right. Look up every one you do not know. Made-up package names are a security problem too, because someone can register them.
- **Made-up results.** A catch that returns sample data, a default rate or `True`, or a stand-in that always says yes when a package is missing. It demos perfectly.
- **A forgotten wait.** An async check asked with no `await`. It hands back a promise, and a promise counts as yes, so everyone is an admin.
- **The easy half.** A TODO where the hard part goes. A comment saying what a real version would do.
- **Tests bent to pass.** Assertions loosened, cases deleted, expected values copied from the output, the function under test replaced by a stand-in.
- **The wrong version.** An interface from an older or newer release than the one installed.
- **Copies.** The same helper written three times, each slightly different, next to one the project already had.
- **Comments that promise.** "Validates input" above a line that does not.
- **Too much.** Options, layers and files nobody asked for. Ask what can be deleted.

If you wrote the code earlier in this conversation, say so. You will tend to see what you meant. Suggest a fresh chat for anything that matters.

## 8. Tests

- Pick the most important line of the change. If you broke it, which test would fail? If none would, say so.
- Does a test cover the failure path, or only the sunny day?
- Do the tests check the result, or that some function was called?
- Can the test fail at all? One that only checks something inside `catch` passes when nothing goes wrong.
- Count them before and after. Did any disappear or start being skipped?

## 9. Proving a finding

Best to worst:

1. You ran it and it failed. Give the input, what you expected and what happened
2. A short script or test that anyone can run to see it fail
3. A path you traced by hand, line by line, with the values
4. "This looks wrong." That is a question, so ask it as one

Try to knock each finding down before you report it. Is there a check earlier on? Can that value really get there? Half of what looks like a bug has a guard three files away.
