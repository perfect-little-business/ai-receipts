# card.json

```json
{
 "label": "AI Receipts · Week 3 of 52 · Jan 18 to 24, 2027",
 "headline": "What my AI team and I got done in one week",
 "lede": "One plain sentence on what was counted.",
 "status": [["38", "pieces of work"], ["24", "finished"], ["12", "in progress"], ["2", "just started"]],
 "compare_title": "How long it would take people (estimate)",
 "compare": [
  {"name": "One person", "sub": "about 11 work weeks", "hours": 455, "value": "455 hours"},
  {"name": "Team of four", "sub": "about 5 weeks, with handoffs", "hours": 480, "value": "480 hours"},
  {"name": "Me, with AI", "sub": "one week", "hours": 16, "value": "16 of my hours", "you": true}
 ],
 "categories_title": "Where the work went",
 "categories": [["Product", 36], ["Marketing", 25], ["Operations", 20], ["Delivery", 13], ["Sales", 3], ["Other", 3]],
 "close_label": "The 2027 experiment",
 "close_text": "One or two sentences: the series line and the call to action.",
 "footnote": "Estimates, not timesheets · Your Name",
 "credit": "AI Receipts by Perfect Little Business"
}
```

- Keep the headline under about 45 characters, or it runs to three lines.
- `categories` percentages must add to 100 (team_math.py makes sure of it). At most 7.
- Every number here must match REPORT.md.
- Theme (`private/theme.json`, optional): `ground`, `panel`, `ink`, `muted`, `border`, `label`,
  `you_bar`, `people_bar`, `segments` (list of colours), `deep`, `deep_label`, `font_sans` and
  `font_mono` (paths to .woff2 files), `backdrop` (a .jpg for the bottom band).
