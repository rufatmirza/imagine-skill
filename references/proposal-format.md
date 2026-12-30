# How proposals are made

Read this before writing a proposal. The scripts in `tools/` read these files, so keep the format exact. `<fit>` is the run's folder. Run `python3 <fit>/tools/check_proposals.py` when you are done.

## Files

| What | Where |
|---|---|
| One file per proposal | `<fit>/proposals/P-###-short-slug.md` |
| Its one visual | `<fit>/visuals/P-###.png` |
| Table spec of a visual that is a table | `<fit>/visuals/specs/P-###.md` |
| Real screenshots (before) | `<fit>/screenshots/before/` |
| Mockups (after) | `<fit>/screenshots/after/P-###.png` |
| The list, in review order | `<fit>/proposals/index.md`, built by `check.py index`: do not edit it |

The numbers come from `<fit>/fit/plan.json`. Never reuse a number.

## Template

One proposal is one decision.

```markdown
# P-### Short title in plain words

**TL;DR:** one or two sentences: what changes and why it matters. No jargon, no proposal IDs.

**Question:** Keep the name in pencil until day 7?

**Why:** new players stop deleting by mistake in week one, when most quit after a wrong delete.

**Confidence:** Medium: undo is standard on iPhone (HIG), but nobody has tried it as pencil.

**Your part:** nothing

| Area | Effort | Risk | Depends on | Seen at | Priority | Decision |
|---|---|---|---|---|---|---|
| Home screen | S | low | none | none | High | Pending |

![P-###](../visuals/P-###.png)

## Problem
What is wrong or missing today, pointing at the before screenshot.

## Proposal
Exactly what changes, concrete enough to build: layout, type, color, images, copy, every state, movement, gestures, accessibility, sizes.

## Why it matters
First line: one sentence. Then the detail: for the people who use it, and for the owner.

## Cost and risks
What it takes and why, what could go wrong, what is unknown.

## Decision
(empty until the owner reviews)
```

## The card (what the owner reads)

The card shows only the picture, the Question, Why, Confidence and Your part. The owner reads the title (the Question) and then wants to see at once why it is worth doing and how sure we are. These lines must carry the decision on their own.

| Line | Rule |
|---|---|
| `**Question:**` | The decision as a yes or no question, under 60 characters, ends with "?". Plain everyday words. No proposal IDs, no jargon, no design terms |
| `**Why:**` | One line, under 140 characters: the gain, for whom, at which moment. "More people finish the first week: ..." not "Improves engagement". Never repeat the Question |
| `**Confidence:**` | `High`, `Medium` or `Low`, a colon, then the reason in under 110 characters. How sure we are that it brings the gain in Why (not whether it can be built). High: established practice or the owner's own data, with the basis named (a platform guideline, a study, a number, the owner's words): the check fails a High with no basis. Medium: it follows a known pattern, but nothing shows it works for a product like this. Low: nobody does it yet, or common practice goes the other way. From general knowledge: say so. A taste call is not asked as yes or no: it becomes a "Which ...?" card with Looks |
| `**Your part:**` | Only the owner's own hands-on time for steps nobody else can do (picking, writing, accounts, signing, paying), in minutes or hours with the step: "10 minutes: pick the icon". Anything Claude can do does not count. "nothing" when zero |
| `**Looks:**` | Only when the decision is a pick between looks (the Question starts with "Which"): `A: big card over the board \| B: side panel \| C: today's size`, 2 to 4 looks, the recommended one first as A, each label under 40 characters. The deck then shows one Accept button per look, and the visual labels its pictures with the same letters |
| `**Clashes:**` | Optional. Only when this card goes against another card or a rule of the product and both stay in the deck. In plain words, no proposal IDs. The deck shows it as a warning |
| `**Default:**` | Required when the card adds a switch or a choice: what is on before anyone touches it |
| `**Reached from:**` | Required for a new screen (Area starts with "New screen"): where it opens from |
| `**Remote switch:**` | Required for a paywall, trial or price change: how it is turned off without a new version |
| `**Approved by:**` | Who must check the content before it ships, when the run's `card-rules.json` asks for it |
| `**Moves a date:**` | Optional. Only when the build time pushes a dated milestone: "Delays the launch by about 2 weeks" |

Never on the card: proposal numbers, "Depends on", effort letters, risk. They stay in the file.

Allowed values:

| Field | Values |
|---|---|
| Area | a screen name, or App-wide (free text, but the same words every time) |
| Effort | S, M, L |
| Risk | low, med, high |
| Depends on | `none`, or proposal IDs separated by commas (a reason may follow in brackets) |
| Seen at | `none` |
| Priority | High, Medium, Low |
| Decision | Pending, then Approved, Approved with changes, Rejected, Skipped (set after the review), Done (built), Cut (merged or dropped, with a line under Decision saying why or into which proposal) |

## Visuals

- One PNG, side by side. Today is a real screenshot, the idea is a mockup that looks as if it shipped: `<fit>/tools/visual.sh ui P-008 "Tab bar" "Today|The idea" <fit>/screenshots/before/10-home.png <fit>/screenshots/after/P-008.png`
- A table: write `<fit>/visuals/specs/P-001.md` (a title, `>` notes, `##` sections, markdown tables, `-` bullets; a column whose header starts with Today or Before is tinted red, one that starts with After, New or Proposed green), then `<fit>/tools/visual.sh table P-001`.
- Look at the PNG before calling it done.

## Writing

Plain, simple words. No em dashes or en dashes. No hard wrapped lines: one paragraph, bullet or table row is one line.
