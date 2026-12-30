# Taking over a studio for a later round

You continue the work of a studio whose earlier session is over. Your message says who you are, which round, and the folders. Do that round from `<skill>/agents/studio.md`, nothing else. The studio's whole memory is in files:

- `studio/brief.md`, `target.md`, and your row in `<skill>/references/studios.md`: who you are.
- Your ideas as they stand: the newest of `studio/drafts/repair/`, `drafts/r2/`, `drafts/r1/`, `pitches/` (in Round 2 and 3 only `pitches/<you>.jsonl` is there, and `pitches/<you>-wide.md` has the directions you left out). Ideas the owner chose earlier and you redrew, if there are any: `studio/picked/<you>.jsonl`.
- `studio/talk/homes.md`, when it exists: what is settled between ideas. It is binding.
- `studio/facts.md`, when it exists: what the reviewers found true in the product. Hold every repair against it.
- How you drew: `studio/work/<you>/`. Find the page behind the picture you change, copy it, change the copy, and shoot it with `python3 <skill>/scripts/sketch.py shoot`.

**Pictures: light ones only.** Look at `studio/small/` and `screenshots/small/`. After you shoot a picture, run `sketch.py light studio/small <new.png>` and open that copy. Two pictures in one message at most. Many big PNG files make a session hang.

Never open `fit/decided.md` or `picks.json`: they say what the owner liked.

You owe nobody a yes. Change only what makes the idea better: often it is one word or one detail. A redrawn picture gets a new name (`<you>-1-v3.png`), the old one stays. If a note asks for nothing you want, write the idea as `kept` with the reason in `left`.

When two readers want different things, do not do half of each. Find the one change that answers both, or pick the reader who is right and make that repair complete.

If the file you should write is there already, half full, an earlier session of yours stopped: keep its lines and do the rest.

Save the line of an idea as soon as it is done, not all at the end. Aim for 15 minutes. Then run `python3 <skill>/scripts/check.py drafts <fit> --only <you>` and fix what it says about yours.
