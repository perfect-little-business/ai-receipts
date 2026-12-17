#!/usr/bin/env python3
"""ai-receipts: hours for a team of one and a team of four, from items.json.

  python3 team_math.py items.json        writes hours.json beside it and prints a summary

items.json is a list of objects {category, status, what, solo_hours, roles}, or of arrays
[category, status, what, solo_hours, roles]. Method: references/hours-rubric.md.
"""
import json, os, sys
from collections import Counter, OrderedDict

SPECIALIST_SPEED = 0.85   # a specialist does their own kind of work about 15% faster
COORDINATION = 1.25       # handoffs, reviews and meetings add about 25%
WEEK = 40


def norm(item):
    if isinstance(item, dict):
        return item["category"], item["status"], item.get("what", ""), float(item["solo_hours"]), item.get("roles", {})
    c, s, w, h, r = item
    return c, s, w, float(h), r


def shares(cat):
    """Whole-number percentages that add to exactly 100 (largest remainder)."""
    total = sum(cat.values())
    raw = {k: v / total * 100 for k, v in cat.items()}
    out = {k: int(v) for k, v in raw.items()}
    for k in sorted(raw, key=lambda k: raw[k] - out[k], reverse=True)[: 100 - sum(out.values())]:
        out[k] += 1
    return out


def main(path):
    items = [norm(i) for i in json.load(open(path))]
    cat, roles, status = OrderedDict(), Counter(), Counter()
    for c, s, _, h, r in items:
        cat[c] = cat.get(c, 0) + h
        status[s.split("+")[0]] += 1
        for k, v in (r or {"operator": 1}).items():
            roles["operator" if k == "ops" else k] += h * v
    solo = sum(cat.values())
    load = {k: v * SPECIALIST_SPEED * COORDINATION for k, v in roles.items()}
    bottleneck = max(load, key=load.get)
    pct = shares(cat)
    res = {
        "items": len(items),
        "status": dict(status),
        "solo_hours": round(solo, 1),
        "solo_weeks": round(solo / WEEK, 1),
        "team_person_hours": round(sum(load.values())),
        "team_weeks": round(load[bottleneck] / WEEK, 1),
        "bottleneck_role": bottleneck,
        "role_hours": {k: round(v, 1) for k, v in load.items()},
        "categories": [[k, round(cat[k], 1), pct[k]] for k in sorted(cat, key=cat.get, reverse=True)],
        "method": f"solo = sum of item hours; team = role hours x {SPECIALIST_SPEED} x {COORDINATION}; weeks at {WEEK}h",
    }
    out = os.path.join(os.path.dirname(os.path.abspath(path)), "hours.json")
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
