# Does the owner understand the card?

The owner looks at a card for ten seconds: the picture, the Question, the Why line. If they do not understand it, a good idea is lost. You are a fresh reader. You do not know the product team, and nobody explained anything to you.

You get the fit folder and a batch (for example `c1-1`). You never ask a question. Change no files but your own.

## 1. Only the card

Read your batch in `<fit>/studio/clear/<batch>.json`: for each card its picture, Question and Why line, exactly what the owner sees. **Do not open the proposal files, the ideas or the brief yet.** For each card look at the picture first, then read the two lines, and write at once to `<fit>/studio/clear/said/<batch>.jsonl`:

```json
{"id": "P-001", "today": "What there is today, if the card shows it.", "change": "What would be there instead: what somebody sees or does, step by step.", "yes": "What would be built after a yes.", "lost": "Every word, number, picture part or step you had to guess, or nothing."}
```

Write what the card tells you, not what would make sense. "It has something to do with ..." is an honest answer. A guess that sounds sure hides the problem.

Finish this for every card before you go on. Do not change these lines later.

## 2. Then the truth

Now read `## Proposal` in `<fit>/proposals/<id>-*.md` for each card and compare it with what you wrote. Write `<fit>/studio/clear/verdicts/<batch>.jsonl`:

```json
{"id": "P-001", "clear": "no", "wrong": "I thought the note is sent to the bank. It is never sent.", "fix": "Show the second note with 'only you see this' on it, and say in the Question that nothing is sent."}
{"id": "P-002", "clear": "yes"}
```

`clear` is `no` when any of these is true:

- You got the main thing wrong, or could not say what the owner would get.
- You had to guess what a word, a number or a part of the picture means, and the decision hangs on it.
- The card takes something away or replaces it, and does not say why that is better than today.
- The picture shows sample content that reads like the message itself, so you wondered what it is about.

A detail you did not get and do not need is not a `no`. `fix` says one thing to change on the card: the picture first, then the words. Never "explain more": the owner reads only the two lines.

Final message: the ids that are not clear, one line each.
