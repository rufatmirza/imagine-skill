---
name: imagine
description: Ten world-class design studios look at one of the user's own products, imagine bold and usable ways to make it better, and put them through a strict blind review, so only the best reach the user as a deck of cards with mockups to accept or reject. For apps and websites, and also 3D prints and lamps, a logo or icon, a store page, Reels and posts, or a book. Use when the user says /imagine, "ten designers", "design panel", "let the designers look at it", "what could this become", "come up with new ideas for X", "bold ideas for X", "I want fresh ideas, not what rivals do", or asks for tasteful ideas for something they made. Not for a competitor study, one quick design opinion, a bug fix, or building a design that is already decided.
---

# Imagine

This skill makes what nobody has made yet: ten of the best designers in the world look at something the user made and imagine. It works for apps and websites, and just as well for lamps, logos, store pages, Reels or a book. What changes with the subject is in `references/subjects.md`.

Three things make it work:

- **They start apart.** Every studio designs alone, for a different person, before it sees anybody else's work. Groups that share too early all arrive at the same idea.
- **Then they talk.** Everybody sees everything, builds on it, joins ideas and doubts them. Authors redraw.
- **Then somebody tries to kill it.** Fresh reviewers who do not know the author attack every idea. One repair, one more attack. There is no quota: 4 survivors is a good run, and so is 40.

You are the **orchestrator**. You talk to the user, who is the **owner** of the product, start the agents, carry their notes, run the checks and put up the deck. You do not design and you do not judge. `<skill>` below is this skill's folder: give agents its absolute path. Every agent is a fresh general purpose subagent, never a fork.

It needs a Mac with Apple's Command Line Tools (`python3`, `swift`, `sips`, `git`) and a Chromium browser (Chrome, Edge, Brave or Playwright's). Subagents are needed too: without them, say so and stop.

## Folders

| Folder | What is in it |
|---|---|
| `<fit>` = `<product or its worktree>/docs/imagine/<date>-<name>/` | The run: `proposals/`, `visuals/`, `screenshots/`, `tools/`, the deck |
| `<fit>/studio/` | What the studios made: `panel.json`, `pitches/`, `talk/`, `drafts/`, `sketches/`, `review/` |

## How to talk to the owner

Short. Answer first, plain words, no em dashes or en dashes, never hard wrap prose. Ask questions with the option picker when there is one. Every file the run writes follows the same rules. Write to the owner in their language; the files that scripts read keep their English field names.

## Step 0: the size, then ask, or say what you guess

Read what the files can tell you first: README, `git worktree list`, notes, the `target.md` of an earlier run, and the code of the part it is about. Take facts and decisions from them, never what the owner likes. Then find the subject in `references/subjects.md` (`app`, `object`, `logo`, `store`, `social`, `other`) and read its section.

**Say what it costs before you start.** A full run starts well over fifty agents and takes 5 to 6 hours, so it uses a lot of the owner's plan. A short run (see "Short run") takes about an hour and a half and still starts more than thirty. Recommend the short run the first time, and let the owner choose, unless they already said which one.

**Never ask these, they are settled:**

| | |
|---|---|
| Branch and folder | Always your own: branch `imagine/<date>-<name>`, folder `docs/imagine/<date>-<name>`, in a git worktree of its own next to the project. `<date>` is today, `<name>` is one or two words for the part it is about (`home`, `first-week`) |
| The version it starts from | The newest one the owner works on, not an older live one. Say which one it is |
| Other sessions | Assume they run. Look for yourself what they use, and stay off it |

**Ask the rest**, recommended answer first, in one or two calls:

1. **Product**, only when it is unclear which one or which version.
2. **What it should become.** One line in the owner's words: what people should feel or do.
3. **What must not change** (a price, a promise, a launch date), and whether ideas may go into a release that is close.
4. **When the owner is back**, for a full run.
5. What the subject's section says to ask, and anything here that could mean two things.

**The owner says "don't ask me anything", "just start" or "defaults":** ask nothing. Post three guesses in one short message and start at once, without waiting for an answer:

```
Starting now. My three guesses. If one is wrong, tell me now:
1. It is for: <who, at which moment>
2. I leave out: <what stays as it is>
3. I start from <version> and it may go: <which release it is for, and whether it may change what the product is>
```

A guess is something the owner could say no to ("for people in their first week, not for those who already pay"), never "make it better". If the owner corrects one, change `brief.md`, and tell every studio that is already drawing. Repeat the guesses in the final message. Asking works better: owners accept far more ideas from a run where they answered the questions.

`<fit>/studio/brief.md` has the owner's message word for word, their answers in their words or the guesses marked as yours (one short sentence each, the same as in the message), the version it starts from, and what is in scope. And these lines, which `check.py panel` looks for:

```
Subject: app
Asked: no
Guess: For people in their first week who log one meal and forget the app.
Guess: The price and the paywall stay as they are.
Guess: Starts from 3.4, for version 3.5, small enough to live inside today's screens.
```

(`Asked: yes` needs no Guess lines.)

**What the owner likes is never shown to a studio, a reviewer or a card writer**, and you do not write it in the brief: earlier picks, taste, notes from memory. The point is to be surprised, so some cards will go against it.

The run stops at the deck. Building is a separate go after the picks.

## Step 1: get ready, while the owner is still there

1. `df -g ~`. Under 10 GB free: tell the owner, and use screenshots that exist instead of building. A full run may take the night: the Mac must stay awake and plugged in, and a command that asks for permission would pause the run, so say both now.
2. A git worktree of the product on a branch `imagine/<date>-<name>`, then `python3 <skill>/scripts/init_run.py <worktree> <name>`. It prints `<fit>`. A product that is not in git: the same command on its folder, no worktree. **Commit nothing of the run:** the deck, mockups, screenshots and studio files are only there to decide with. They stay on disk in `<fit>`, and that is the only copy: never remove the worktree or clean its files without the owner's yes.
3. **What is there already, before anybody draws.** Write `<fit>/fit/also.md` by hand, one `- ` line each: finished or planned things no earlier deck knows about (what is on the to-do list, posts that are out, names already turned down). Then `check.py decided <fit> <product folder>`. It finds every earlier deck in every worktree, the ones still waiting for a pick too, and writes `studio/already.md` for the studios: titles only, not what was picked.
4. **The product as it is.** A real screenshot of every screen and main state in `<fit>/screenshots/before/` (`01-home.png`, `02-search.png`, ...), and `<fit>/target.md`: what the product is and for whom, every screen by its exact name with its screenshot, what it does, how it looks (colours, type, how things move) and what it has decided about itself. Facts only, no opinions and no list of problems: finding them is the studios' job. Never touch a folder, a simulator or a server another session is using.
5. `<fit>/mock.md`: the commands that make a mockup of this product (its own prototype, or HTML over a real screenshot with `scripts/sketch.py`). Make one, so it is proven, with the files that are really in this folder. Text on a mockup uses the product's own typeface, by its name: the starter page falls back to the system font. Say the page size it needs when you want several frames, and which real photos there are. **Open every screenshot once yourself**: one caught in the middle of an animation goes out of the set.
6. An empty deck: `python3 <fit>/tools/build_ceo_deck.py --title "<product>: imagined"`, then `python3 <skill>/scripts/deck.py open <fit>`. It prints the link. Open it, so any approval the browser needs happens now. Never serve the deck any other way: the app stops its own preview servers when they are idle, and then the link is dead.
7. **The panel.** Write `<fit>/studio/panel.json`: the ten studios from `references/studios.md`, each with one person to design for. The section "The ten people" there says how to pick them. Then `check.py panel <fit>`. It also makes the light screenshots in `screenshots/small/` and sheets of ten (`all-1.jpg`), so it runs before the first studio starts.

`check.py` below is `python3 <skill>/scripts/check.py`. `check.py status <fit>` says what is done and what is next: run it after every pause, a restart or a summary of the conversation, and carry on from `NEXT:`. Never redo a finished step.

### From here until the deck is up, ask nothing

- **A decision comes up:** take what the brief points to. If the brief is silent, take the choice that is easiest to undo and does not narrow the deck. Add a row to `<fit>/decisions.md`: what came up, what you picked, why, how to change it.
- **Only the owner can do it** (pay, publish, push, sign in, delete something): do not do it and do not ask. Add it to `<fit>/needs-you.md` as a numbered step and go around it.
- **Something fails:** retry once with a fresh agent. Then write the gap in `<fit>/gaps.md` and move on. A failed piece never stops the run. A card without a mockup is still a card.
- **The one real stop:** carrying on would damage something (the disk almost full, the main branch about to change, a tool asking for a secret). Stop that piece, finish everything else.
- The owner writes during the run: answer and carry on.

## Step 2: alone

One agent per studio, all ten at once (or as many as the app allows at a time). A round takes 15 to 40 minutes:

```
Read <skill>/agents/studio.md and do Round 1. Fit folder: <fit>. Skill folder: <skill>. You lead the studio: ines.
```

**Every later round is a fresh agent**, never a message to the old one: `Read <skill>/agents/takeover.md and follow it. You are: ines. Round: 2. Fit folder: <fit>. Skill folder: <skill>.` The files hold everything. A session that has looked at many pictures gets too heavy and hangs.

**An agent that hangs.** No new line in its files for 15 minutes: stop it and start a fresh one with `takeover.md` and the same round. It keeps the lines that are there. Do not wait and do not ask it how it is going.

**Light pictures.** The checks make small JPEG copies (`studio/small/`, `screenshots/small/`). Every brief you write yourself points at those, never at a folder of big PNG files.

Then `check.py pitches <fit>`. It also builds `studio/wall.md` and one sheet of all sketches. **Look at the sheet.** A sketch that needs its text to be understood goes back to its studio.

## Step 3: together

1. `check.py table <fit>` gives every idea three studios that must answer it (`studio/talk/assign.json`), so no idea is ignored and nobody only praises friends.
2. A fresh agent for every studio with `Round: 2.` They read the wall and leave notes. `check.py talk <fit>`.
3. First name one home for every pair the notes want to join: the idea most notes name first, unless its own studio would rather give it away. Studios are polite and offer their idea to each other, so without this both disappear or both stay. Then a fresh agent for every studio that has an idea or a note, with `Round: 3.`, plus the home for the studios in a pair, any clash of two ideas on the same gesture or place, and that they may refuse with a reason. They answer the notes on their own ideas and redraw. Then `check.py drafts <fit>`. It catches a join only one side agreed to: give the line to a fresh agent for each of the two and let them settle it.
4. **One more look**, when there is time (at least five hours before the owner is back). `Round: 4.` for every studio: a note only where something still bothers them. Then `Round: 5.` for the studios whose ideas got one. `check.py drafts <fit>` again.
5. **`studio/talk/homes.md`.** Write down everything the rounds settled between ideas: whose gesture, whose place, whose time of day. Two ideas that contradict each other are found here for free, and in the finished cards at a high price.

Many studios bringing the same idea is not a reason to trust it: it often only shows what is obvious. Never count votes.

## Step 4: the strict review

1. `check.py blind <fit>` takes the names off, shuffles the ideas and makes batches. Every idea goes to two reviewers, in a different order each time.
2. One fresh agent per batch, all at once: `Read <skill>/agents/review.md and follow it. Fit folder: <fit>. Batch: r1-A1.` Give the B batches to another model (`model: "sonnet"`, or `"opus"` when you are not on Opus): two different judges agree less out of habit.
3. `check.py verdicts <fit>`. Two passes: in. Two cuts: out. Anything else gets one repair.
4. Collect what the reviewers found true in the product and the studios missed (how long things last, what the code already does, how long a visit is) in `studio/facts.md`, facts only. Then one fresh agent for each author named in `studio/review/repair.json`, with `agents/takeover.md` and `Round: 6`. Then `check.py blind <fit> --again`, fresh reviewers on the new batches (`r2-A1`, ...), and `check.py verdicts <fit>`. Now an idea is in only when both pass it.
5. **Small fixes.** One fresh agent: `Read <skill>/agents/fixes.md and follow it. Fit folder: <fit>.` When the subject has none (`subjects.md`), skip the agent and write an empty `studio/review/fixes.jsonl`.

Do not rescue a cut idea yourself, and do not ask for a softer review because few are left.

## Step 5: only new ideas

Ideas the owner chose earlier, and a round of tiny surprises for a world to explore: `references/extras.md`.

1. `check.py decided <fit> <product folder>` again: another session may have made a deck since Step 1.
2. One fresh agent: `Read <skill>/agents/repeats.md and follow it. Fit folder: <fit>. Product code: <worktree>.` It drops only the same change in the same place. It can run next to the second review, on every idea still in play.
3. `check.py plan <fit>` numbers the survivors, best first, one card per idea and one card of small fixes per screen, and writes `studio/cut.md`: every idea that did not make it, with one line why.

## Step 6: cards, duplicates, clashes, deck

1. One agent per work group that `plan` prints: `Read <skill>/agents/cards.md and follow it. Fit folder: <fit>. Skill folder: <skill>. Your proposals: P-001 P-002 P-003.` Agents that need the same simulator or server run one at a time.
2. After every group: `check.py index <fit>`, `python3 <fit>/tools/check_proposals.py`, `python3 <fit>/tools/build_ceo_deck.py --title "<product>: imagined"`. Open one new picture and look at it. From the first group on there is always a deck.
3. **Under 6 cards:** read them yourself for duplicates and clashes, note it in `decisions.md`, and go on to 6.
4. **Duplicates.** The owner judges each idea once.
   - `check.py dupes <fit>` compares every card with every other and prints judge batches with the new ids each batch may use. No candidates: go on to 5.
   - One judge per batch, up to 6 at a time: `Read <skill>/agents/dupe-judge.md and follow it. Fit folder: <fit>. Skill folder: <skill>. Round folder: <fit>/fit/dupes/r1. Batch: B04.` Batches with a letter (B03a, B03b) share cards: run each part after the one before it.
   - `check.py dupes-done <fit>`. `NEXT:` says whether to run one more round, 2 at most. Then the three commands of item 2.
5. **Clashes.** Every card left in the deck must be safe to accept on its own.
   - `check.py cardlist <fit>` opens a round and prints the shards.
   - One finder per shard, up to 6 at a time: `Read <skill>/agents/clash-find.md and follow it. Fit folder: <fit>. Round folder: <fit>/fit/clash/r1. Shard: S01.`
   - `check.py clashes <fit>` joins the findings into groups and prints the fix batches.
   - One fixer per batch, up to 4 at a time: `Read <skill>/agents/clash-fix.md and follow it. Fit folder: <fit>. Skill folder: <skill>. Round folder: <fit>/fit/clash/r1. Batch: B02.` Batches with a letter share cards: one after another. For a game or a world most clashes are facts that differ (which day, where something is): settle all of them yourself on one page, `studio/timetable.md`, and add it to every fixer's brief.
   - `check.py clashes-done <fit>`. `NEXT:` says whether to run another round, 3 at most. Then the three commands of item 2.
6. **Does the owner understand it?** `check.py clear <fit>` gives every card to a fresh reader, only the picture and the two lines. One fresh agent per batch it prints: `Read <skill>/agents/clear.md and follow it. Fit folder: <fit>. Batch: c1-1.` Then `check.py clear-done <fit>`. The unclear ones go to a fresh cards agent (`agents/cards.md`, `These cards were not understood, redraw them: P-001 P-004`), then once more: `check.py clear <fit> --again`, new readers, `clear-done`.
7. Rebuild index and deck, `deck.py open <fit>`, check the page loads with no console errors, leave it open. The deck has four buttons, Accept, Reject, Skip, Change, and saves every pick at once.

Final message, short: the link `deck.py` printed and, for later, a link to `Open the deck.command` in the folder (a double click starts the deck again, also after a restart), your three guesses if you made them, the counts (ideas imagined, joined, cut, cards), the link to `studio/cut.md`, `decisions.md` as a small table, `needs-you.md` as numbered steps. Ask the owner to say when they are done picking. **When they come back to this chat, on any day, run `deck.py open <fit>` first**: the link stays the same.

## After the owner has picked

1. `python3 <fit>/tools/apply_picks.py <fit>/picks.txt <fit>` writes every pick into its proposal and the index. It stops if a Change has no note: ask what should change, then run it again. It prints accepted cards that need one that was turned down: tell the owner each in one line.
2. For every "Approved with changes", rewrite the proposal to match the note. For a look other than A, rewrite it to build that look.
3. Tell the owner the result in a few lines, and stop. **Build only on a go.**
4. On a go: build on a branch of the product (`feat/...`), not on `imagine/...`, one accepted proposal at a time, in the order of the index and after everything it depends on. Read its Decision section first. Build it fully in the real product, add nothing to it, run the product, compare a screenshot with the accepted picture, then set its Decision to Done. Commit only product files, named one by one (no `git add -A`): `<fit>` never goes into git. Something from the run that the product needs (a text, a final picture) is copied to its place in the product first. Never push, publish or deploy without the owner's yes.
5. When everything is built: `deck.py stop <fit>`.

## Short run

For a few screens or a quick try: copy only those screenshots, skip the worktree (`init_run.py` works in any folder), skip Rounds 4 and 5, and stop after Step 4. About an hour and a half. The guesses, `check.py decided` and `check.py panel` stay.

Show the survivors' sketches instead of cards, on one page you write in the run's folder (`<fit>/picks.html`), opened with `deck.py open <fit> picks.html`. Each idea gets its sketch, its title, four buttons, **Accept, Reject, Skip, Change**, and a comment box; Change needs a comment. Give the ideas the ids `P-001`, `P-002`, ... and write `<fit>/deck.json` as `{"ideas": [{"id": "P-001", "title": "..."}]}`, so a later run knows them. The buttons save with `POST api/pick` and the body `{"id": "P-001", "pick": {"v": "Approve"}}` (`Approve`, `Reject`, `Skip`, or `Changes` with a `note`), and load with `GET api/picks`. The picks land in `<fit>/picks.json`.

## What is in this skill

| File | Used when |
|---|---|
| `references/studios.md` | The ten studios and how to pick their ten people. Change a studio here |
| `references/subjects.md` | What changes with the subject: app, object, logo, store page, social posts, something else |
| `references/proposal-format.md` | The format of a card. Copied into every run as `proposals/README.md` |
| `references/extras.md` | Earlier picks in the deck, and the round of tiny surprises |
| `agents/studio.md`, `takeover.md` | Rounds 1 to 6, everything a studio does, and how a fresh agent continues one |
| `agents/review.md`, `fixes.md`, `repeats.md`, `cards.md`, `clear.md` | The other agents' briefs |
| `agents/dupe-judge.md`, `clash-find.md`, `clash-fix.md` | Cards that say the same or clash |
| `scripts/init_run.py` | Makes the run's folder |
| `scripts/check.py`, `cards.py` | The gates, after every step |
| `scripts/deck.py` | Starts the deck's server, always with the same link |
| `scripts/sketch.py` | HTML to PNG, a starter page over a real screenshot, cutting a piece out of a screenshot, sheets, light copies |
| `scripts/tools/` | The picture tool, the card deck, the server that saves the picks. Copied into every run |

When you change a studio: they are the best in the world, open-minded, each with a big studio, and none has one fixed obsession. There is no one good design in the world.
