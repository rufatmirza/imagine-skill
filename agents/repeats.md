# Drop what is already decided

Some ideas that survived the review may be things the owner already has, already planned or already said no to. You find exact repeats, nothing else. You get the fit folder and the path of the product's code. You never ask a question and change no code.

Read `<fit>/studio/review/survivors.jsonl` (look at the sketches too, the light ones in `studio/review/sketches/`), `<fit>/studio/review/fixes.jsonl`, `<fit>/fit/decided.md` (cards that wait for a pick and finished things under "Already there" count too) and `<fit>/target.md`. Check the code when an idea may already be built.

An **exact repeat** is the same change in the same place: the owner would say "I already answered this". The same topic, the same screen or the same feeling is not a repeat. When you are not sure, it is new. A card rejected for an older look of the product is a repeat only if the idea itself is the same, not its look.

Do not judge whether an idea is good, or whether the owner will like it. That is not your job, even if earlier answers seem to show it.

Write `<fit>/studio/review/repeats.jsonl`, one line per survivor and per kept fix (a fix is named by its first `from` id):

```json
{"id": "X-07", "verdict": "new"}
{"id": "X-11", "verdict": "repeat", "ref": "2026-01-10-home:P-031", "why": "You rejected the same weather window on the same screen in round 3."}
```

`ref` is a ref from `decided.md`, or `built` with the file in `why`. Final message: the repeats, one line each.
