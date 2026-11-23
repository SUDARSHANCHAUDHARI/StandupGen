#!/usr/bin/env python3
"""
standup_gen.py — StandupGen (SudarshanTechLabs)

Collects recent commits across all repos and formats them as standup notes.
Stdlib only (shells out to git).

Usage:
  python3 standup_gen.py                 # commits from the last 1 day, all authors
  python3 standup_gen.py --days 3
  python3 standup_gen.py --author sunny.sudarshan@gmail.com
  python3 standup_gen.py --md            # also write standup-YYYY-MM-DD.md
  python3 standup_gen.py --root PATH
"""
import os
import re
import sys
import argparse
import subprocess
from pathlib import Path
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
DEFAULT_ROOT = Path.home() / "SUDARSHAN_CODE" / "sudarshan_repos"
PRUNE = {"node_modules", "build", ".gradle", "DerivedData", "graphify-out",
         "Pods", ".venv", "venv", "dist", ".next", "vendor"}

B, DIM, G, CY, W = "\033[1m", "\033[90m", "\033[32m", "\033[36m", "\033[0m"

# Commit subjects, author names and folder names come from other repos: untrusted text.
_CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f]")
_MD_SPECIAL = re.compile(r"([\\`|\[\]])")


def tty_safe(s: str) -> str:
    """Drop C0/C1 control characters (ANSI escapes, CR, BEL) before printing to a terminal."""
    return _CONTROL.sub("", s)


def md_escape(s: str) -> str:
    """Escape untrusted text for one Markdown line: \\ ` | [ ] backslashed, & < > as entities, newlines to spaces."""
    s = s.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
    s = _CONTROL.sub("", s)
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return _MD_SPECIAL.sub(r"\\\1", s)


def find_repos(root: Path) -> list:
    repos = []
    for dirpath, dirnames, _ in os.walk(root):
        if (Path(dirpath) / ".git").exists():
            repos.append(Path(dirpath))
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d not in PRUNE and not d.startswith(".")]
    return sorted(repos)


def commits_since(repo: Path, since: str, author: str) -> list:
    # Each scanned repo's .git/config is untrusted: no fsmonitor, no signature check (gpg.program).
    args = ["-c", "core.fsmonitor=false", "--no-optional-locks", "-C", str(repo),
            "log", "--no-show-signature", f"--since={since}", "--no-merges",
            "--pretty=format:%h%x09%an%x09%s"]
    if author:
        args += [f"--author={author}"]
    try:
        out = subprocess.run(["git"] + args, capture_output=True, text=True, timeout=15).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return []
    rows = []
    for line in out.splitlines():
        parts = line.split("\t", 2)
        if len(parts) == 3:
            rows.append({"hash": parts[0], "author": parts[1], "subject": parts[2]})
    return rows


def build(root: Path, days: int, author: str) -> dict:
    since = f"{days}.days.ago" if days != 1 else "1.day.ago"
    by_repo = {}
    total = 0
    for repo in find_repos(root):
        cs = commits_since(repo, since, author)
        if cs:
            name = str(repo.relative_to(root)) if str(repo).startswith(str(root)) else repo.name
            by_repo[name] = cs
            total += len(cs)
    return {"by_repo": by_repo, "total": total, "days": days, "author": author}


def render_md(data: dict) -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    win = "yesterday" if data["days"] == 1 else f"last {data['days']} days"
    lines = [f"# Standup — {today}", "",
             f"_{data['total']} commits across {len(data['by_repo'])} repos ({win}"
             + (f", author={md_escape(data['author'])}" if data['author'] else "") + ")_", ""]
    if not data["by_repo"]:
        lines.append("_No commits in this window._")
        return "\n".join(lines)
    for repo, cs in sorted(data["by_repo"].items(), key=lambda x: -len(x[1])):
        lines.append(f"### {md_escape(repo)}")
        for c in cs:
            lines.append(f"- {md_escape(c['subject'])}  `{md_escape(c['hash'])}`")
        lines.append("")
    return "\n".join(lines)


def render_term(data: dict):
    win = "yesterday" if data["days"] == 1 else f"last {data['days']} days"
    print(f"\n{B}  Standup — {data['total']} commits · {len(data['by_repo'])} repos ({win}){W}\n")
    if not data["by_repo"]:
        print(f"  {DIM}No commits in this window.{W}\n")
        return
    for repo, cs in sorted(data["by_repo"].items(), key=lambda x: -len(x[1])):
        print(f"  {CY}{tty_safe(repo)}{W}")
        for c in cs:
            print(f"    • {tty_safe(c['subject'])}  {DIM}{tty_safe(c['hash'])}{W}")
        print()


def main():
    if "--about" in sys.argv:
        print("\n  StandupGen v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
              "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")
        return
    ap = argparse.ArgumentParser(description="StandupGen — recent commits → standup notes")
    ap.add_argument("--days", type=int, default=1)
    ap.add_argument("--author", default="", help="filter by author name/email substring")
    ap.add_argument("--root", default=str(DEFAULT_ROOT))
    ap.add_argument("--md", action="store_true", help="also write standup-<date>.md")
    a = ap.parse_args()
    if a.days < 1:
        ap.error("--days must be 1 or more")

    data = build(Path(a.root), a.days, a.author)
    render_term(data)
    if a.md:
        out = HERE / f"standup-{datetime.now().strftime('%Y-%m-%d')}.md"
        out.write_text(render_md(data), encoding="utf-8")
        print(f"  {G}wrote {out}{W}\n")


if __name__ == "__main__":
    main()
