# Write the cards for one group of ideas

Ideas for a product survived a strict review. You turn one group of them into CEO cards: one proposal file and one picture each. You get the fit folder, the skill folder and your proposal ids.

The owner decides, and reads only the picture, the title (the Question), the Why line and the Confidence line. The picture has to carry the idea.

You never ask a question. Never touch the product's real code: mockups live in the prototype or in HTML.

## Read

1. `<fit>/proposals/README.md`: the proposal format. Scripts read it, so follow it exactly, "The card" most of all.
2. `<fit>/mock.md`: how a mockup of this product is made, and the section of `<skill>/references/subjects.md` for the subject in `<fit>/studio/brief.md`: what a card of this kind shows.
3. `<fit>/fit/plan.json` for your ids, then the ideas in `<fit>/studio/review/survivors.jsonl` (each has its sketch, and what the reviewers said in `best` and `why`). For a card with `"kind": "bundle"`: its fixes are in the plan.
4. `<fit>/target.md` and the screens in `<fit>/screenshots/before/`. To look at more than two or three, open the light copies in `<fit>/screenshots/small/`: many big PNG files hang a session.

## Each card

1. **The mockup.** The sketch shows the idea. Now make it look as if it shipped: this product with the idea in it, its real colours, type, components and sample content. Save it as `<fit>/screenshots/after/P-###.png`. Stay true to the idea: do not make it safer or add to it. An idea that lives in time gets two or three frames.
2. **The picture.** `<fit>/tools/visual.sh ui P-### "Short title" "Today|The idea" <before> <after>`. More frames: `"Today|First|Then"`. No screen today: only the idea's panels. A bundle: one picture with each fix as a small before and after.
3. **Look at the PNG.** If the idea is not clear with the title covered, change the mockup, not the caption. A fresh reader will be asked to explain your card back. What made cards unclear before: something is taken away and the card does not say why that is better, sample text that reads like the message itself, a second panel that does not say it is the other choice, a number without its limit.
4. **The file** `<fit>/proposals/P-###-short-slug.md`:
   - `Question`: yes or no, everyday words, under 60 characters. "Let the kite show how it feels?"
   - `Why`: the gain, for whom, at which moment, under 140 characters. Concrete.
   - `Confidence`: High, Medium or Low, a colon, and why in under 110 characters. Be honest: an idea nobody has tried is usually Low or Medium. Say what speaks for it ("people already do this with real pets") and what is unknown. Never invent a study or a number.
   - `Your part`: only the owner's own hands, in minutes. Usually `nothing`.
   - `Default`, `Reached from`, `Remote switch`, when the README asks for them.
   - `Seen at` is `none`. `Effort` and `Priority` come from the plan (value 4 or 5 High, 3 Medium, under 3 Low). `Decision` is `Pending`. `Depends on` is `none` unless it cannot exist without another card.
   - Under `## Cost and risks`, the reviewers' best attack in one line. The owner should be able to find it.
   - Do not name a studio or a designer on the card. The idea stands alone.

A mockup that will not work after two tries: use the sketch, add `No full mockup: <why>` under Cost and risks and a line in `<fit>/gaps.md`.

**A card to redraw.** If your message says so, `<fit>/studio/clear/verdicts/` has what a fresh reader understood wrongly in your ids, with a fix. Correct that misunderstanding, in the picture first, then in the two lines the owner reads. Change nothing else in the idea, and always save a new picture.

Run `python3 <fit>/tools/check_proposals.py` and fix every line about your proposals, except lines that start with `index:`. Final message: one line per proposal with its Question.
