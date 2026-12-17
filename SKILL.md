---
name: ai-receipts
description: Weekly AI receipts. Reads the last week of your Claude Code sessions (plus Codex and any agent logs you point it at), lists what you started, finished and left in progress, sorts the work into product, marketing, sales, delivery and operations, estimates the hours a team of one and a team of four would have needed, then drafts a LinkedIn post and renders an infographic. Never posts anything. Use on /ai-receipts, "run my receipts", "what did I get done this week", "week in review post", "how many hours did AI save me", or a weekly scheduled run.
---

# AI Receipts

One question, asked every week: **what did we actually get done?** The answer comes from the
records on your own computer, not from memory, and it ends as a post you can publish and a card
to go with it.

Made by Cindy Molchany at Perfect Little Business, and given away free. Change anything.

## What you get, each week

In `{output_dir}/{week}/`:

| File | What it is | Private? |
|---|---|---|
| `digest.md`, `stats.json`, `sessions.json` | the raw scan | yes, it names everything |
| `items.json` | one line per piece of work, with hours | yes |
| `REPORT.md` | the full inventory, the categories, the hours, the method | yes |
| `post.md` | the LinkedIn draft, anonymized, plus anything you should confirm | ready to edit |
| `card.json`, `card.png` | the infographic and its numbers | ready to post |

Plus one running file, `{output_dir}/ledger.csv`, one row per week, so week 12 can say how it
compares with week 1.

## Step 0. Settings (first run only)

**Where it runs.** Run it from Claude Code (the terminal app, or the Code tab in the Claude
desktop app), from any folder: it reads the history for every folder at once, not just the one
you're in. It also counts the user's Cowork sessions from the Claude desktop app. Do not run it
inside Cowork itself: a Cowork session can only see its own history, so the week comes back
nearly empty. If the scan finds one session or fewer, stop and say this instead of drafting.

Look for `config.md` in this skill's `private/` folder. If it is missing, this is the first run:
ask these in ONE message, then write `private/config.md` from `references/config-template.md`.
Unless the user names another place, the weekly folders go in `~/ai-receipts/` (say so in the
same message).

1. Your name, and your business in one line (who you serve, what you do).
2. Your timezone, and which day your week starts (default: Monday).
3. Where your voice lives, if anywhere: a few of your published posts, a voice guide file, or
   "paste 2 posts here". Without it the draft is plainer.
4. Offers you'd like a post to mention now and then, one per post, rotating (optional). Say if any
   price must never appear in a post.
5. Anything else to count: another agent's log folder, a Codex install, repos to add or folders
   to skip (optional).

Clients are always anonymized; you do not need to list them, but add any name that must never
appear even in disguise.

## Step 1. Scan the week

```bash
python3 {skill}/scripts/scan_week.py --out "{output_dir}/{week}" --week-start monday [--codex] [--exclude FOLDER] [--extra-repo PATH]
```

Use the week start, Codex flag, excludes and extra repos from config. Cowork sessions are
included by default; `--no-cowork` leaves them out. For a one-off look back
from today, use `--days 7` with no `--week-start`. The script reads only local files and prints
the headline counts. If config names agent logs (a bot's daily notes, a worklog), read the
files dated inside the window too: they are the record of work the agents did without you.

## Step 2. Build the inventory

Read `digest.md` (all of it) and the agent logs. Write `items.json`: **one item per piece of
work, not per session.** Five sessions on one client's site are one item; one session that did
three unrelated things is three items.

```json
[{"category": "Product", "status": "finished", "what": "plain sentence, anonymized",
  "solo_hours": 12, "roles": {"builder": 0.7, "designer": 0.3}}]
```

- **category:** Product (things you build for customers), Marketing, Sales, Delivery (client work),
  Operations (your own systems, agents, admin), or one the user's config adds (e.g. a side venture).
- **status:** `finished` (shipped, live, sent, merged or handed over, and the record says so),
  `in progress` (still moving, including anything done but waiting on someone else), `started`
  (opened this week, early), `ongoing` (recurring work that never "finishes": inbox, reports).
- **what:** one plain sentence a stranger understands. Anonymize as you write: "a real estate
  client", "a coaching client", "a prospect". Never a client's name, business, domain or a detail
  that identifies them.
- **solo_hours and roles:** from `references/hours-rubric.md`. Scope it the way an agency would
  quote it, and err low on anything you cannot see.

A finished claim needs evidence in the digest (a closing note, a merge, "live", "sent"). If the
record only shows work was done, not that it landed, it is `in progress`.

## Step 3. Do the math

```bash
python3 {skill}/scripts/team_math.py "{output_dir}/{week}/items.json"
```

It prints and saves `hours.json`: totals by category (percentages that add to 100), the team of
one, the team of four with its bottleneck role, and the counts by status. Your own hours come
from `stats.json` (`your_hours_estimate`). Never adjust a number by hand to make it read better.

## Step 4. Write the report

`REPORT.md`, private: the numbers table (with where each comes from), finished / in progress /
started lists, the category table, the hours method and its caveats, and anything you could not
count. Then append this week's row to `ledger.csv`
(`week_start,items,finished,in_progress,started,solo_hours,team_hours,team_weeks,your_hours`).

## Step 5. Draft the post

Follow `references/post-playbook.md`. In short:

- Read the user's voice samples first and write the way they write. If an earlier week folder
  has a `post-final.md` (the user's own rewrite), read the newest one first: it is the closest
  model there is.
- **Every number in the post must appear in REPORT.md.** Every claim about the user's life
  (what they did on Sunday, how they felt) must come from them or a record; otherwise leave it
  out or list it under "Confirm before posting".
- Anonymized, no prices unless config allows them, no promised results.
- From week 2 on, say how this week compares with last week, using the ledger.
- One call to action: the giveaway line, or one offer from config, rotating week to week.

If you can start a fresh-context reviewer (a subagent), have it check the draft against the
report and the voice samples before the user sees it, and fix what it finds.

## Step 6. Make the card

Write `card.json` (schema: `references/card-schema.md`) from `hours.json` and `stats.json`, then:

```bash
python3 {skill}/scripts/render_card.py --data card.json --out card.png [--theme {skill}/private/theme.json]
```

Look at the PNG before you hand it over. Fix overflow or crowding in `card.json` (shorter words)
before you touch the script.

**Using an image generator (Higgsfield, nano banana, anything).** Only for the backdrop photo,
generated once for the whole series and saved as the theme's `backdrop`. Never ask an image model
to draw the numbers: it misspells them, and a wrong number on a "receipts" card ends the
experiment.

## Step 7. Hand it back

Show the card, give the post, and list what to confirm. **Never post, schedule or send anything.**
The user publishes it. If they hand back their own rewrite, save it as `post-final.md` in the
week's folder (playbook, "When the user rewrites the draft").

## Running it every week

Schedule `/ai-receipts` for the morning your week starts (Claude Code's scheduled tasks or cron).
Unattended runs follow the same steps, write the files, and stop. Nothing goes out without the
user.

## Sharing this skill

`scripts/package.sh DEST` copies the skill without the `private/` folder, so your settings, theme
and paths never travel with it.
