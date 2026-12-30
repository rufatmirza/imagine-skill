# Two extra parts of a full run

Use them when they fit, skip them when they do not.

## Earlier picks go into the deck

When the owner already chose ideas (a short run, a picking page), they are not reviewed again: that is decided. The studios improve them with the owner's comments.

1. `studio/picked/list.md`: each chosen idea with a short id (`k01`), the owner's words about it, and which studio takes it. Rejected and skipped ones are listed as "not in this run".
2. With Round 3, each studio also redraws its chosen ones: `studio/picked/<studio>.jsonl`, with a field `changed` (what is new since it was chosen) and `weak`.
3. Before `check.py plan`, write `studio/review/extra.jsonl`, one line each: `{"id": "K-01", "pick": "k01", "title": "...", "where": "...", "value": 5, "effort": "M", "kind": "chosen"}`. `plan` puts these cards first, in this order, so their numbers are known early and the cards can be written while the review still runs.
4. The card says "New since you chose it: ...". Confidence stays honest.

## Tiny surprises

For a game or a world that should reward looking around. Every corner should be interesting, and a big idea per corner is too much for a small product.

1. Every studio writes ten: when it happens, what happens (one sentence), what happens the next time, how often. `studio/surprises/<studio>.jsonl`, next to Round 4.
2. One fresh agent curates all of them: merges the same ones, attacks each (needs a caption, nobody would ever see it, fits any cute game, breaks a settled rule, is in the app already), keeps a mix of easy, odd and very rare, groups them by place, nine a group at most. `kept.jsonl` and `out.jsonl` together hold every id once. Of 100, 48 stayed.
3. One card per place, a page of small scenes, one tile per surprise at the moment it happens, title under it, no other words. A flex or grid page with the surprise's id on each tile, so one can be taken out later.
4. A surprise may lean on an idea or clash with one (`only_if`, `clash`). Check these again after the review, when it is known which ideas are in.

## A card that others stand on

When several ideas need something the product does not have (for example rain, frost and snow in a small world), the owner must be able to decide that on its own. Add one line with `"kind": "base"` to `extra.jsonl`. The card says what the base is, how often it happens, and lists every card that cannot exist without it.
