# Hours rubric

How to put a human number on a piece of work. The goal is a number a skeptical reader would
accept, not the biggest number you can defend.

## The person you are pricing

One competent person who already knows the business, the tools and the client. No learning curve,
no research rabbit holes, no meetings. That is the "team of one". It is deliberately generous to
the human, so the comparison stays honest.

## Baselines (solo hours)

| Kind of work | Hours |
|---|---|
| Short email or reply, drafted | 0.25 to 0.5 |
| Client email that needs looking things up | 0.5 to 1 |
| Social post, written and checked | 0.5 to 1 |
| Checking a batch of drafts against rules | 1 per 25 |
| Newsletter issue, topic to sent | 8 to 12 |
| Long strategy document, one major revision | 6 to 10 |
| Research plus a case-study page | 3 to 5 |
| New landing or sales page (copy, design, build) | 12 to 20 |
| Redesign of an existing page (same words) | 6 to 10 |
| The same edit across many pages | 2 to 5 minutes a page |
| Bug found and fixed (sign-in, payments, data) | 4 to 8 |
| Small app feature | 8 to 16 |
| Medium app feature, AI-powered or with several screens | 24 to 48 |
| Automation between two systems (payment opens an account) | 8 to 16 |
| Pricing or checkout change, tested | 4 to 8 |
| A new AI agent or bot set up, with its instructions | 4 to 12 |
| A reusable skill or script built and tested | 6 to 12 |
| Inbox pass (sort, archive, flag) | 0.25 each |
| Written briefing or daily summary | 0.3 to 0.5 each |
| Recurring report or check, per run that did something | 0.5 to 1 |
| Meeting or call recap with action plan | 2 to 3 |

When nothing fits, ask what an agency would quote and take the low end.

## Rules

- **Count outcomes, not effort.** Three sessions that fixed one bug are one bug fix.
- **Rework is free.** Time the AI spent correcting its own mistakes is not added on top.
- **Runs that did nothing count zero.** A scheduled job that found nothing to do is not work.
- **Err low on what you cannot see.** If the record is thin, take the bottom of the range.
- **Write the hours down per item** in `items.json`, so anyone can argue with a line, not a total.

## Roles (for the team of four)

Split each item's hours across four roles, adding to 1:

- **builder**: code, automations, integrations, data
- **designer**: layout, visuals, UI
- **writer**: copy, emails, posts, documents, research write-ups
- **operator**: admin, scheduling, inbox, checking, coordination, client follow-up

## Team-of-four math (`scripts/team_math.py`)

- Specialists are about 15% faster on their own kind of work: role hours x 0.85.
- Handoffs, reviews and meetings add about 25%: x 1.25.
- **Person-hours** = sum over roles of (role hours x 0.85 x 1.25). It is usually a little MORE than
  the solo number. That is real, and worth saying.
- **Calendar weeks** = the busiest role's hours / 40. The busiest role is the bottleneck: name it.

## Your own hours (`scripts/scan_week.py`)

Each message you sent counts as 8 minutes of your attention, and overlapping minutes are merged.
It measures time at the keyboard with Claude only. Say so whenever the number is used, and say
what it leaves out (calls, chats with other agents, thinking in the shower).
