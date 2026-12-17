#!/usr/bin/env python3
"""ai-receipts: scan one week of Claude Code (and optional Codex) sessions.

Reads only files already on this computer: Claude Code transcripts (~/.claude/projects),
Cowork sessions from the Claude desktop app (unless --no-cowork), and Codex with --codex. Writes three files to --out:
  sessions.json  one record per session that had activity in the window
  digest.md      a readable per-session digest for Claude to build the inventory from
  stats.json     the headline counts (sessions, your messages, your hours, commits, PRs)

Standard library only. Usage:
  python3 scan_week.py --out DIR [--start YYYY-MM-DD] [--days 7] [--week-start monday]
                       [--codex] [--extra-repo PATH ...]

With no --start, the window is the last N full days before today, in local time.
With --week-start monday (or sunday), the window is the last full week ending
before today on that boundary (use this for a weekly series).
"""
import argparse, datetime as dt, glob, json, os, re, subprocess, sys
from collections import Counter

HOME = os.path.expanduser("~")
MSG_MINUTES = 8   # each message you send counts as this many minutes of your attention
EXCLUDE = []      # folder fragments to skip, set with --exclude

# Messages that look like user turns but are not a person typing.
NOT_HUMAN = (
    "<", "This session is being continued", "Another Claude session", "Stop hook",
    "Task (from", "Background (from", "Caveat:",
    "[Request interrupted",
)


def local_window(args):
    tz = dt.datetime.now().astimezone().tzinfo
    today = dt.datetime.now(tz).replace(hour=0, minute=0, second=0, microsecond=0)
    if args.start:
        start = dt.datetime.strptime(args.start, "%Y-%m-%d").replace(tzinfo=tz)
        end = start + dt.timedelta(days=args.days)
    elif args.week_start:
        wd = 0 if args.week_start == "monday" else 6
        back = (today.weekday() - wd) % 7 or 7
        end = today - dt.timedelta(days=back) + dt.timedelta(days=7)
        if end > today:
            end -= dt.timedelta(days=7)
        start = end - dt.timedelta(days=7)
    else:
        end = today
        start = end - dt.timedelta(days=args.days)
    return start, end


def parse_ts(s):
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text")
    return ""


def cowork_roots():
    """Where the Claude desktop app keeps Cowork sessions. Each Cowork session gets its own
    .claude folder there, in the same transcript format as Claude Code, so the same reader works."""
    bases = [os.path.join(HOME, "Library", "Application Support", "Claude"),   # macOS
             os.path.join(os.environ.get("APPDATA", ""), "Claude"),             # Windows
             os.path.join(HOME, ".config", "Claude")]                            # Linux
    pats = [os.path.join(b, "local-agent-mode-sessions", "**", ".claude", "projects", "*", "*.jsonl")
            for b in bases if os.path.isdir(b)]
    return pats


def transcript_files(include_cowork=True):
    """Every Claude Code transcript, plus Cowork's, each tagged with where it came from."""
    files = [(f, "claude-code") for f in glob.glob(os.path.join(HOME, ".claude", "projects", "*", "*.jsonl"))]
    if include_cowork:
        seen = {os.path.realpath(f) for f, _ in files}
        for pat in cowork_roots():
            for f in glob.glob(pat, recursive=True):
                if os.path.realpath(f) not in seen:
                    files.append((f, "cowork"))
    return files


def scan_claude(start, end, include_cowork=True):
    out = []
    for f, source in transcript_files(include_cowork):
        try:
            if os.path.getmtime(f) < start.timestamp() or os.path.getsize(f) < 1500:
                continue
        except OSError:
            continue
        s = {"source": source, "file": f, "id": os.path.basename(f)[:8], "cwd": None,
             "title": None, "scheduled": None, "first": None, "last": None, "you": [],
             "your_times": [], "tool_calls": 0, "files_changed": set(), "commits": [],
             "closing_notes": [], "last_reply": ""}
        for line in open(f, errors="ignore"):
            try:
                d = json.loads(line)
            except Exception:
                continue
            t = d.get("type")
            if t == "custom-title":
                s["title"] = d.get("customTitle") or d.get("title")
            if t == "queue-operation" and "scheduled-task name=" in str(d.get("content", "")):
                m = re.search(r'scheduled-task name="([^"]+)"', d["content"])
                s["scheduled"] = m.group(1) if m else "scheduled"
            if t not in ("user", "assistant"):
                continue
            ts = parse_ts(d.get("timestamp", ""))
            if not ts or not (start <= ts < end):
                continue
            s["cwd"] = s["cwd"] or d.get("cwd")
            s["first"] = s["first"] or ts.isoformat()
            s["last"] = ts.isoformat()
            msg = d.get("message", {}) or {}
            if t == "user":
                txt = text_of(msg.get("content")).strip()
                if d.get("isMeta"):
                    continue
                cmd = re.search(r"<command-name>([^<]+)</command-name>", txt)
                if cmd and not d.get("isSidechain"):
                    args_m = re.search(r"<command-args>([^<]*)</command-args>", txt)
                    s["you"].append((cmd.group(1).strip() + " " + (args_m.group(1) if args_m else "")).strip()[:400])
                    s["your_times"].append(ts.isoformat())
                elif "<scheduled-task name=" in txt:
                    m = re.search(r'scheduled-task name="([^"]+)"', txt)
                    s["scheduled"] = s["scheduled"] or (m.group(1) if m else "scheduled")
                elif txt and not txt.startswith(NOT_HUMAN) and not d.get("isSidechain"):
                    s["you"].append(txt[:400])
                    s["your_times"].append(ts.isoformat())
            else:
                for c in msg.get("content", []) or []:
                    if not isinstance(c, dict):
                        continue
                    if c.get("type") == "text" and c.get("text", "").strip():
                        s["last_reply"] = c["text"].strip()[:700]
                    if c.get("type") != "tool_use":
                        continue
                    s["tool_calls"] += 1
                    name, inp = c.get("name", ""), c.get("input", {}) or {}
                    if name in ("Edit", "Write", "NotebookEdit"):
                        s["files_changed"].add(inp.get("file_path", ""))
                    if name == "Bash":
                        for cm in re.findall(r'commit[^\n]*?-m\s+["\']([^"\'\n]{5,160})', inp.get("command", "")):
                            s["commits"].append(cm)
                    if name.endswith("wrap_up") and inp.get("recap"):
                        s["closing_notes"].append(inp["recap"][:400])
        if s["first"]:
            s["files_changed"] = sorted(x for x in s["files_changed"] if x)[:20]
            s["you_count"] = len(s["you"])
            # A one-message, no-action session is almost always a script calling `claude -p`,
            # not a person: count it as automated so it never inflates your hours.
            if not s["scheduled"] and s["you_count"] == 1 and s["tool_calls"] == 0:
                s["scheduled"] = "one-shot prompt"
            if any(x and x in (s.get("cwd") or "") for x in EXCLUDE):
                continue
            out.append(s)
    return out


def scan_codex(start, end):
    out = []
    for f in glob.glob(os.path.join(HOME, ".codex", "sessions", "**", "*.jsonl"), recursive=True):
        if os.path.getmtime(f) < start.timestamp():
            continue
        s = {"source": "codex", "file": f, "id": os.path.basename(f)[-14:-6], "cwd": None, "title": None,
             "scheduled": None, "first": None, "last": None, "you": [], "your_times": [], "tool_calls": 0,
             "files_changed": [], "commits": [], "closing_notes": [], "last_reply": ""}
        for line in open(f, errors="ignore"):
            try:
                d = json.loads(line)
            except Exception:
                continue
            p = d.get("payload", {}) or {}
            if d.get("type") == "session_meta":
                s["cwd"] = p.get("cwd")
            ts = parse_ts(d.get("timestamp", ""))
            if not ts or not (start <= ts < end):
                continue
            s["first"] = s["first"] or ts.isoformat()
            s["last"] = ts.isoformat()
            if p.get("type") == "message" and p.get("role") == "user":
                txt = " ".join(c.get("text", "") for c in p.get("content", []) if isinstance(c, dict)).strip()
                if txt and not txt.startswith(("<", "# AGENTS")):
                    s["you"].append(txt[:400]); s["your_times"].append(ts.isoformat())
            if p.get("type") in ("function_call", "local_shell_call", "custom_tool_call"):
                s["tool_calls"] += 1
            if p.get("type") == "message" and p.get("role") == "assistant":
                s["last_reply"] = " ".join(c.get("text", "") for c in p.get("content", []) if isinstance(c, dict))[:700]
        if s["first"] and (s["you"] or s["tool_calls"]):
            s["you_count"] = len(s["you"])
            out.append(s)
    return out


def your_hours(sessions):
    times = sorted(parse_ts(t) for s in sessions if not s["scheduled"] for t in s["your_times"])
    spans = []
    for t in times:
        a = t - dt.timedelta(minutes=MSG_MINUTES)
        if spans and a <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], t)
        else:
            spans.append([a, t])
    hours = sum((b - a).total_seconds() for a, b in spans) / 3600
    days = sorted({t.astimezone().date().isoformat() for t in times})
    return round(hours, 1), days, len(times)


def git_root(path):
    """The repo's main working tree, so a linked worktree is not counted as a second repo."""
    try:
        r = subprocess.run(["git", "-C", path, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                           capture_output=True, text=True, timeout=10)
        common = r.stdout.strip()
        if not common:
            return None
        return os.path.dirname(common) if common.endswith("/.git") else common
    except Exception:
        return None


def git_counts(roots, start, end):
    res = {}
    for root in sorted(roots):
        try:
            r = subprocess.run(["git", "-C", root, "log", "--all", f"--since={start.isoformat()}", f"--until={end.isoformat()}",
                                "--format=%an"], capture_output=True, text=True, timeout=20)
            authors = Counter(x for x in r.stdout.splitlines() if x)
            if authors:
                res[root] = {"commits": sum(authors.values()), "authors": dict(authors.most_common(5))}
        except Exception:
            pass
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--start")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--week-start", choices=["monday", "sunday"])
    ap.add_argument("--codex", action="store_true")
    ap.add_argument("--no-cowork", action="store_true", help="skip Cowork sessions from the Claude desktop app")
    ap.add_argument("--extra-repo", action="append", default=[])
    ap.add_argument("--exclude", action="append", default=[], help="skip sessions whose folder contains this text")
    args = ap.parse_args()
    start, end = local_window(args)
    EXCLUDE.extend(args.exclude)
    os.makedirs(args.out, exist_ok=True)

    sessions = scan_claude(start, end, not args.no_cowork) + (scan_codex(start, end) if args.codex else [])
    live = [s for s in sessions if not s["scheduled"] and (s["you_count"] or s["tool_calls"])]
    sched = [s for s in sessions if s["scheduled"]]
    sched_working = [s for s in sched if s["tool_calls"] > 4]
    hours, days, nmsg = your_hours(sessions)

    roots = {r for r in (git_root(s["cwd"]) for s in sessions if s.get("cwd") and os.path.isdir(s["cwd"])) if r}
    roots |= {os.path.expanduser(p) for p in args.extra_repo}
    commits = git_counts(roots, start, end)

    stats = {
        "window": {"start": start.isoformat(), "end": end.isoformat(), "timezone": str(start.tzinfo)},
        "sessions_you_worked_in": len([s for s in live if s["you_count"]]),
        "sessions_without_you": len([s for s in live if not s["you_count"]]),
        "your_messages": nmsg,
        "your_hours_estimate": hours,
        "your_hours_method": f"each message you sent counts as {MSG_MINUTES} minutes of attention, overlaps merged",
        "days_you_worked": days,
        "automated_runs": len(sched),
        "automated_runs_that_did_work": len(sched_working),
        "automated_by_job": dict(Counter(s["scheduled"] for s in sched).most_common()),
        "tool_actions": sum(s["tool_calls"] for s in sessions),
        "sessions_by_source": dict(Counter(s["source"] for s in sessions)),
        "commits_total": sum(v["commits"] for v in commits.values()),
        "commits_by_repo": commits,
        "by_folder": dict(Counter((s.get("cwd") or "?").replace(HOME, "~") for s in live).most_common()),
    }
    json.dump(stats, open(os.path.join(args.out, "stats.json"), "w"), indent=1, default=str)
    for s in sessions:
        s.pop("your_times", None)
    json.dump(sessions, open(os.path.join(args.out, "sessions.json"), "w"), indent=1, default=str)

    with open(os.path.join(args.out, "digest.md"), "w") as o:
        o.write(f"# Week digest {start.date()} to {(end - dt.timedelta(days=1)).date()}\n\n")
        o.write("## Sessions you worked in or started\n\n")
        for s in sorted(live, key=lambda x: x["first"]):
            where = (s.get("cwd") or "?").replace(HOME, "~")
            o.write(f"### {s['first'][:16]} · {where} · {s['source']} · you {s['you_count']} msgs · {s['tool_calls']} actions\n")
            if s["title"]:
                o.write(f"Title: {s['title']}\n")
            for m in s["you"][:5]:
                o.write(f"- You: {m[:300].replace(chr(10), ' ')}\n")
            for n in s["closing_notes"][-3:]:
                o.write(f"- Result: {n}\n")
            if not s["closing_notes"] and s["last_reply"]:
                o.write(f"- Last reply: {s['last_reply'][:400].replace(chr(10), ' ')}\n")
            for c in s["commits"][:6]:
                o.write(f"- Commit: {c}\n")
            if s["files_changed"]:
                o.write(f"- Files: {', '.join(x.replace(HOME, '~') for x in s['files_changed'][:8])}\n")
            o.write("\n")
        o.write("## Automated runs that did real work\n\n")
        for s in sorted(sched_working, key=lambda x: x["first"]):
            note = (s["closing_notes"][-1] if s["closing_notes"] else s["last_reply"])[:300].replace("\n", " ")
            o.write(f"- {s['first'][:16]} · {s['scheduled']} · {s['tool_calls']} actions · {note}\n")
    if len(sessions) <= 1:
        print("WARNING: found one session or fewer in this window. If this is running inside Cowork, "
              "it can only see its own history: run /ai-receipts from Claude Code instead.", file=sys.stderr)
    print(json.dumps({k: stats[k] for k in ("window", "sessions_you_worked_in", "your_messages", "your_hours_estimate",
                                            "automated_runs", "automated_runs_that_did_work", "tool_actions", "commits_total")}, default=str))


if __name__ == "__main__":
    main()
