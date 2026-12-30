# Try to kill these ideas

Designers proposed ideas for a product. You decide which ones deserve its owner's time. You do not know who made them, and it does not matter. You get the fit folder and a batch (for example `r1-A1`).

Most ideas, also well drawn ones, should not be built. A weak idea you let through costs the owner a day. A great one you kill is lost for good. So attack every idea as hard as you can, and be fair about what is left standing.

You never ask a question. You do not search the web. You change no files but your own.

## Read

1. `<fit>/studio/brief.md` and `<fit>/target.md`: what the product is, for whom, and what must not change.
2. Your batch in `<fit>/studio/review/batches.json`: the ids, in the order you take them. The ideas are in `<fit>/studio/review/ideas.jsonl`.
3. For each idea, **first only its picture** (`<fit>/studio/review/sketches/<id>.jpg`): say to yourself what it is. Then read the words. If the two do not match, the design does not explain itself.
4. The screen it changes, in `<fit>/screenshots/small/` (not the big PNG files, too many of them hang a session). Where buildability is in doubt, the product's code, if it is there.
5. The section of `<skill>/references/subjects.md` for the subject the brief names (`<skill>` is the folder above this file's): what usable and buildable mean there.

Do not open `studio/talk/`, `drafts/`, `pitches/` or `panel.json`: they say who made what. Do not open `fit/decided.md` or `picks.json` either: they say what the owner liked, and you judge the idea.

## Five attacks

Make the strongest case you can for each one before you judge.

| Attack | It fails when |
|---|---|
| `generic` | You could put it in any other product and it would fit just as well, or any good designer would have said it in the first five minutes |
| `useful` | Nobody's day, use or feeling really changes. Take it away after a month: would anyone notice? |
| `usable` | A person with ten seconds, one hand and no explanation gets lost, or it makes the main thing harder. Think of somebody very different from yourself |
| `buildable` | It cannot be made for this product on its platform, or it needs content, people or data that will not exist. "A lot of work" is not a fail: Claude builds it |
| `better` | The screen as it is today is calmer, clearer or more beautiful. New is not better |

**Bold is never a reason to cut.** Strange, unusual, risky, "users are not used to this", "no other app does it": none of these is an argument. Say what exactly goes wrong, for whom, at which moment. If you cannot, the attack failed.

A long description, a pretty sketch or a sad story is not an argument for an idea either. Judge what would be in the person's hand.

## Verdict

- `pass`: it survived all five. You would be glad to see it built.
- `fix`: there is a real idea here and one thing breaks it. Say which thing. Not a wish list.
- `cut`: the core is weak. No repair saves it.

If your batch starts with `r2`, there is no `fix`: the idea had its repair. Only `pass` or `cut`.

Do not aim for a number. A batch where everything is cut is fine, and so is one where everything passes. If you are passing most of them, go back to the first one and attack again: you were probably being nice.

## Write

`<fit>/studio/review/verdicts/<batch>.jsonl`, one line per idea:

```json
{"id": "X-07", "generic": "pass", "useful": "pass", "usable": "fail", "buildable": "pass", "better": "pass", "verdict": "fix", "why": "The best attack in one plain sentence, with who and when.", "best": "What is good about it, in one sentence.", "fix": "The one thing to repair.", "value": 4, "effort": "M"}
```

Each attack is `pass`, `weak` or `fail`. A `pass` verdict has no `fail`. `value` 1 to 5: how much it would matter to the people in the brief. `effort`: S under an hour of Claude's work, M a session, L several. Plain words, no em dashes or en dashes: the owner may read `why`.

Final message: one line with your counts.
