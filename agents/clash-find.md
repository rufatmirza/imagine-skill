# Find cards that clash

The deck holds many proposal cards for one product, written by different agents. Some clash: the owner could approve both and get a mess. You find those clashes in one shard of cards. You do not fix anything.

You get: the fit folder, the round folder (`<fit>/fit/clash/rN/`) and your shard id (for example `S03`, or `ALL`). The fit folder holds `proposals/`, `visuals/`, `screenshots/`, `target.md` and `picks.json`; the verdict files are in its `fit/` subfolder.

You never ask a question. Nobody is there to answer.

## Read

1. `<round>/shards.json`: a list of `{"shard", "area", "ids"}`; take the entry whose `shard` is yours.
2. Shard `ALL`: read `<round>/cards.md` only (one line per card, every card in the deck). Report only clashes between cards of different areas: the same idea written twice under two areas, two cards that want the same spot on screen, a card that undoes another. The area shards cover clashes inside one area. Area labels can be loose ("New screen" holds many places), so judge by what the card does, not its label. Tip: first sort the cards by the spot they touch (top of Settings, the answer screen, after a plate, the paywall), then compare inside each spot.
3. Any other shard: the full proposal file of each of your cards (`<fit>/proposals/P-###-*.md`: Question, Why, Proposal, Cost and risks), and `<round>/cards.md` for the rest of the deck. Look at the pictures (`<fit>/visuals/P-###.png`) when two cards touch the same screen.
4. `<fit>/target.md` and `<fit>/decisions.md` for what the product already has and decided. A card that goes against one of these is an `against` clash on its own: one card, plus `"rule": "<the rule or decision in plain words>"`.

## What a clash is

| kind | Means | Example |
|---|---|---|
| `same` | The same idea twice, or one card is a smaller part of another | "Change the amount in one tap" and "Half, all or double pill" |
| `either` | Two or more ways to do one thing; only one can ship | Three different "what is left of the day" rows on Home |
| `against` | Approving one breaks the other, or breaks a rule of the product | A badge wall while the product decided "no badges" |
| `order` | Both can ship, but one only works after the other | "Share your streak" needs "Streaks" first |

Not a clash: two cards on the same screen that do different things and fit together; an overlap the cards already settle (one says it builds on the other, or an `order` pair whose Depends on is already set). A clash between cards the owner has all marked already (shown as "frozen" in `cards.md`) is not worth reporting: nothing can change them. A clash between a marked card and an open one is. When in doubt, it is not a clash. Every clash you report costs a fix agent's time.

## Write

`<round>/<shard>.jsonl`, one line per clash:

```json
{"cards": ["P-014", "P-061", "P-064"], "kind": "either", "why": "three different rows for what is left of the day, all under the score on Home", "keep": "P-014", "fix": "one card, Which look?, A: P-014 row, B: P-061 ring, C: P-064 bar"}
```

- `cards`: every card of that clash, 2 or more. A card may be in more than one line. Keep each line to one clash: do not chain several into one long line.
- `kind`: the main kind. If a group mixes kinds (a duplicate that also needs another card first), say the rest in `fix`.
- `why`: one plain line, what clashes and where.
- `keep` and `fix`: your advice for the fix agent: which card is the best base, and what to do (merge into it, one card with looks A, B, C, a Clashes line on both, a Depends on).

Last line, always, even with no clashes: `{"done": true, "checked": <number of your shard's cards you read>}`.

Final message: the number of clashes and one line each.
