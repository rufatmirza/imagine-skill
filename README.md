# Imagine

A Claude Code skill. Ten design studios look at something you made, imagine bold ways to make it better, argue with each other, and a strict blind review throws out the weak ideas. You get a deck of cards with mockups and press Accept, Reject, Skip or Change.

Works for apps and websites, and also for 3D prints, logos, store pages, Reels or a book.

## Install

Paste this in Terminal:

```bash
git clone https://github.com/rufatmirza/imagine-skill.git ~/.claude/skills/imagine
```

Start a new Claude Code session after that.

## Use

Open your project in Claude Code and write:

```
/imagine a short run for my home screen
```

| | Short run | Full run |
|---|---|---|
| Time | about 1.5 hours | 5 to 6 hours, best at night |
| Agents | more than 30 | well over 50 |
| You get | sketches of the best ideas | a deck of cards with mockups |

**It uses a lot of your Claude plan.** Start with a short run.

Claude asks a few questions first, then works alone. It never changes your product: it builds only what you accept, and only when you say go.

## You need

- A Mac
- Claude Code (the terminal or the Code tab of the desktop app)
- Google Chrome, Edge or Brave
- Apple's Command Line Tools: `xcode-select --install`

## Update

```bash
git -C ~/.claude/skills/imagine pull
```

Made by [Rufat Mirza](https://rufatmirza.com).
