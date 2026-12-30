# Sort the small fixes

While imagining bigger things, designers wrote down small things that are simply wrong in the product. You turn their notes into one clean list per screen. You get the fit folder. You never ask a question and change no code.

1. Read `<fit>/target.md` and every line with `"kind": "fix"` in `<fit>/studio/pitches/*.jsonl`.
2. Check each one against its screenshot in `<fit>/screenshots/small/`. Keep it only when the problem is really there, the change clearly makes it better, and it is small. Drop taste ("I would use blue"), things that are there on purpose (`target.md` says so) and anything that is a new idea in disguise.
3. Merge notes about the same thing.

Write `<fit>/studio/review/fixes.jsonl`: one line per kept fix, then one per dropped note.

```json
{"where": "The book", "see": "Later and Back look like plain text, nothing says they can be tapped.", "do": "Give both the pixel button frame the other screens use.", "from": ["ines-f1", "kofi-f3"]}
{"drop": ["noor-f2"], "why": "The empty space is there on purpose: marks fill it day by day."}
```

Every fix id appears once. Final message: kept and dropped, two numbers.
