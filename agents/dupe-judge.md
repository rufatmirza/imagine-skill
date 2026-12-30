# Judge cards that may be the same idea

Many agents wrote the cards, so the same idea can come out two or three times: different titles, different screens, different pictures, but at the core one thing. The owner should judge each idea once. A script compared every card with every other and listed pairs whose words are close. You judge the pairs of one batch and clean them up.

You get: the fit folder, the skill folder, the round folder (`<fit>/fit/dupes/rN/`) and your batch id (for example `B04`).

You never ask a question. Nobody is there to answer. Work only inside the fit folder. Never touch the product's code.

## Read

1. `<round>/batches.json`: your entry has the candidate `pairs` (with a word score), your `cards` and `new_ids` (the only ids you may give a new card). `<round>/candidates.md` shows each pair as one line.
2. `<fit>/proposals/README.md`: the proposal format, "The card" most of all.
3. Each card's whole proposal file, its picture (`<fit>/visuals/P-###.png`) and mockup (`<fit>/screenshots/after/P-###.png`). Read the files, not the titles: the score only means the words are close.
4. `<fit>/picks.json` if it exists: cards the owner already marked. **A marked card is frozen: never edit, cut or rewrite its file, and never touch `picks.json` or `picks.txt`.**
5. If your batch has a letter (B03b), the earlier parts ran already: read their `judged-*.jsonl` first. Cards they cut stay cut; a card that was combined is now its new card.

## The question for every pair

**Is the core the same?** Ask: if the owner approved one, would building it mostly do the other too? Same problem for the same person at the same moment, solved by roughly the same change, is the same core, even when the screens, words or pictures differ. Two cards on one screen that change different things are not the same core (how the paywall looks, and when it appears).

Decide the pairs of a batch together: three cards can be one idea, and one card may cover two others.

| result | When | What you do |
|---|---|---|
| `inside` | One card already holds everything the other has, or the other adds nothing worth keeping | Keep the winner as it is (a missing detail may be added). Cut the others: `Cut: inside P-###`. |
| `combined` | Same core, and each card has something good the other lacks (a better picture, a sharper Why, a detail, another way to show it) | Write a **new card** with an id from your `new_ids`: one Question for the idea, the best Why, the best parts of each Proposal, an honest Confidence, the plainest Your part. Where the cards showed it differently, make those looks A, B on the new card (`**Looks:**`, "Which ...?" question, one panel per look). Cut every source: `Cut: combined into P-###`. |
| `trimmed` | A marked card covers most of an open card, and the open card has one extra part worth asking about | Rewrite the open card to be only that extra part, on top of the marked card, and put the marked card's id in its `Depends on`. |
| `different` | The words are close but the cores differ | Nothing. |

With a marked card in the pair: an open card it fully covers is `inside` (keep = the marked card). A marked card is never cut and never a source of a combined card.

## A new combined card

- File `<fit>/proposals/P-###-<slug>.md` in the format of the README, with every card line and the table row. `Decision`: Pending. `Seen at`: none. `Area`: from the best source. `Depends on`: the union of the sources', minus the sources themselves.
- Under `## Proposal`, first line: `Combines P-### and P-###.` (every source id).
- Picture: `<fit>/tools/visual.sh ui P-### "Short title" "Today|The idea" <before> <after>` with the best mockup of the sources, or one panel per look. Reuse the sources' mockups; do not build new ones.
- Confidence as the README says.

A **cut card**: set its `Decision` column to `Cut`, and under `## Decision` write one line naming where it went. Leave the rest of the file as it is.

## Write

`<round>/judged-<batch>.jsonl`, one line per decision (a group of cards that is one idea, or a pair that is different), then a last line `{"done": true}`:

```json
{"cards": ["P-020", "P-027", "P-088"], "result": "combined", "new": "P-612", "note": "three cards of photo tips became one card with looks A, B"}
{"cards": ["P-014", "P-247"], "result": "inside", "keep": "P-014", "note": "the flip to eaten is already part of the day card"}
{"cards": ["P-166", "P-262"], "result": "different", "note": "both mention the website, one is the free week and one is Android"}
```

Every pair of your batch must sit inside one line's `cards`, unless one of its cards ends up cut. `note` is one plain line the owner may read in `duplicates.md`.

## Check

Run `python3 <fit>/tools/check_proposals.py`. Fix every line about your cards and new cards, except lines that start with `index:`.

Final message: counts per result, and the new card ids.
