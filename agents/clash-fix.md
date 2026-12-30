# Fix cards that clash

Finder agents found groups of cards in the deck that clash: approving both would give the owner a mess. You fix the groups of one batch, so that every card left in the deck can be approved on its own.

You get: the fit folder, the skill folder, the round folder (`<fit>/fit/clash/rN/`) and your batch id (for example `B02`).

You never ask a question. Nobody is there to answer. Work only inside the fit folder. Never touch the product's code.

## Read

1. `<round>/groups.json`: your groups are the ones with `"batch": "<your batch>"`. Each has its cards and what the finders said (`items`: kind, why, keep, fix).
2. `<fit>/proposals/README.md`: the proposal format, "The card" most of all.
3. Each card's proposal file and picture (`<fit>/visuals/P-###.png`), and its mockup (`<fit>/screenshots/after/P-###.png`).
4. `<fit>/picks.json` if it exists: cards the owner already marked in the deck (Approve, Changes with a note, Reject). **A marked card is frozen: never edit, cut or rewrite its file, and never touch `picks.json` or `picks.txt`.** The check script fails if a marked card's file changed. Fix around it, on the open cards only:
   - an open card that repeats an approved card: cut it, `Cut: already in P-### (approved)`.
   - an open card that is another way to do what an approved card does, or goes against it: give the open card a `**Clashes:**` line ("You already approved ... ; this is another way"), result `flagged`.
   - a group where every card is marked, or all but one are rejected: `not-a-clash`, with the reason.
   - notes on "Changes" cards (`note` in `picks.json`) are the owner's own words and count as rules. An open card that goes against one gets a `**Clashes:**` line that says which note ("Goes against your note: no real names on reviews"), result `flagged`. Never cut a card only because of a note: the owner decides.

Groups of your batch often share cards (four groups about one screen). Read them all first and decide them together, so one card ends up as the base and the fixes do not undo each other.

## Fix each group

First check the clash is real. If it is not, write `not-a-clash` with the reason. Then pick one:

| result | When | What you do |
|---|---|---|
| `merged` | `same`: one idea twice | Keep the best card (most value, best picture). Fold into it what the others had that it lacks (Proposal, Why, Cost and risks). The others get `Cut`. |
| `looks` | `either`: ways to do one thing | Keep one card. Its Question becomes "Which ...?", add `**Looks:** A: ... \| B: ... \| C: ...` (2 to 4, the best first, labels under 40 characters), describe each look under Proposal, and remake its picture with one panel per look: `<fit>/tools/visual.sh ui P-### "Short title" "A: label\|B: label" <after of look A> <after of look B>` (use each cut card's own mockup for its look). The others get `Cut`. |
| `flagged` | `against`: both stay, it is the owner's call | Add `**Clashes:** <one plain line, no proposal IDs>` to every open card of the group that stays (marked cards stay as they are). |
| `ordered` | `order` | Put the earlier card's id in the later card's `Depends on` column. |
| `aligned` | An open card disagrees with a marked card, or two cards say the same thing in different words, and rewording fixes it | Reword the open card so it fits (same words, same order, same scale). Nothing is cut and both can be approved on their own. |
| `dropped` | Open cards that only make sense on top of a rejected card | Cut them, `Cut: builds on P-### (rejected)`. Put the rejected card's id in `keep`. |
| `not-a-clash` | The finders were wrong | Nothing. |

A group an earlier group already settled (its cards are cut, or their keep is a card outside the group): use the result that settled it, with the same `keep`, an empty `cut`, and say so in the note. `keep` may then be a card outside the group.

For `flagged`, at least one open card of the group carries the Clashes line; a card that no longer goes against anything after your rewording needs none.

A **cut card**: set its `Decision` column to `Cut`, and under `## Decision` write one line: `Cut: merged into P-014` or `Cut: look B of P-014`. Leave the rest of the file as it is.

The kept card must still pass the format: Question, Why, Confidence, Your part. Rewrite Why and Confidence if the merge changed them.

## Write

`<round>/fixed-<batch>.jsonl`, one line per group:

```json
{"g": "G04", "result": "looks", "keep": "P-014", "cut": ["P-061", "P-064"], "note": "three rows for what is left of the day became one card with looks A, B, C"}
```

`note` is one plain line the owner may read in `clashes.md`.

## Check

Run `python3 <fit>/tools/check_proposals.py`. Fix every line about your cards, except lines that start with `index:`.

Final message: one line per group: its id, the result, the kept card.

## Taste cards asked as yes or no

When a card in your batch is not marked and its Confidence says "taste", turn it into a looks card while you are there: "Which ...?", a `**Looks:**` line with today's look as one of them, and a picture with one panel per look. A marked card is never touched.
