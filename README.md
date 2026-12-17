# AI Receipts

A free Claude Code skill that answers one question every week: **what did my AI and I actually
get done?**

It reads the session history Claude Code already keeps on your computer and lists what you
started, finished and left in progress. It sorts the work into product, marketing, sales, delivery
and operations, and estimates how many hours one person, or a team of four, would have needed for
the same work. Then it drafts a LinkedIn post and builds a 1080 x 1350 card to go with it.

It never posts anything. You read it, change it, and publish it yourself.

Made by [Cindy Molchany](https://perfectlittlebusiness.com) at Perfect Little Business. I run it
every week in 2027 and post the results on LinkedIn.

## Install

You need [Claude Code](https://claude.com/claude-code), in the terminal or the Code tab of the
Claude desktop app. Python 3 is used for the counting, and Google Chrome or Chromium for rendering
the card.

Run it from any folder: it reads your history for every folder at once. It also counts your
Cowork sessions from the Claude desktop app, but run it from Claude Code, not inside Cowork. A
Cowork session can only see its own history, so the week would come back nearly empty.

The easy way: open Claude Code, paste this page's link, and say "install this skill".

Or in a terminal:

```bash
git clone https://github.com/perfect-little-business/ai-receipts ~/.claude/skills/ai-receipts
```

Then start a new Claude Code session and type `/ai-receipts`.

## The first run

It asks five setup questions in one message: your name and business, your timezone and week
start, where your voice lives (a few posts you've written), any offers you'd like mentioned now
and then, and anything else to count (Codex, another agent's logs, extra repos). Your answers are
saved in `private/config.md` inside the skill folder, and each week's files go in
`~/ai-receipts/` unless you name another place. Every week after that is one command.

## What you get each week

| File | What it is |
|---|---|
| `REPORT.md` | the full list of the week's work, by category, with the hours and how they were worked out (private, names everything) |
| `post.md` | the LinkedIn draft, with clients anonymized and a list of lines to confirm before you post |
| `card.png` | the infographic, with every number set as real type so you can check it against the report |
| `ledger.csv` | one row per week, so week 12 can say how it compares with week 1 |

## How the hours are estimated

Each piece of work is scoped the way a small agency would quote it, for one competent person who
already knows your business. The team of four splits that work across a builder, a designer, a
writer and an operator, a little faster each on their own kind of work, plus time for handoffs.
Your own hours count each message you sent as 8 minutes of attention. All of it is an estimate,
not a timesheet, and the report says so. The full method is in
[references/hours-rubric.md](references/hours-rubric.md).

## What it never does

- Post, schedule or send anything.
- Name your clients. They're always written as "a real estate client", "a coaching client" and so on.
- Ask an image model to draw the numbers. If you use one, it makes the background photo only.

Your session history stays on your computer. The skill reads it inside your own Claude Code
session, like any other file.

## Run it every week

Schedule `/ai-receipts` for the morning your week starts, with Claude Code's scheduled tasks or
cron. Each run writes that week's folder and stops.

## Make it yours

Change anything. To pass on your edited copy without your settings, run
`scripts/package.sh DEST`. It leaves out the `private/` folder. The small credit on the card is
set in `private/config.md`, and you can change it or remove it.

If you post your receipts, tag me. I'd love to see your week.

MIT License.
