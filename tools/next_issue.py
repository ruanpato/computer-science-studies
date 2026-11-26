#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Prints the next issue to work on. Read-only: it only calls `gh` to list milestones and issues.

Rules (the same as in AGENTS.md):
  1. the current wave is the open milestone with the lowest number that still has open issues;
  2. within it, the open issue with the lowest `priority:` label wins; ties go to the lowest number;
  3. an issue is skipped while an issue under its "Depends on" heading is open, or if it is `status: blocked`.

Usage:
    tools/next_issue.py              # the next issue, and what was skipped
    tools/next_issue.py --all        # every open issue of the current wave, in order
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def gh(*args: str) -> str:
    proc = subprocess.run(["gh", *args], capture_output=True)
    if proc.returncode != 0:
        raise SystemExit(f"gh {' '.join(args)} failed:\n{proc.stderr.decode('utf-8', 'replace')}")
    return proc.stdout.decode("utf-8", "replace")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", help="owner/name (default: the repository of the current folder)")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    repo = args.repo or json.loads(gh("repo", "view", "--json", "nameWithOwner"))["nameWithOwner"]

    milestones = sorted(json.loads(gh("api", f"repos/{repo}/milestones?state=open&per_page=100")), key=lambda m: m["number"])
    current = next((m for m in milestones if m["open_issues"] > 0), None)
    if current is None:
        print("No open milestone has open issues. Nothing to do.")
        return 0
    open_numbers = {i["number"] for i in json.loads(gh("issue", "list", "-R", repo, "--state", "open", "--limit", "1000",
                                                       "--json", "number"))}
    issues = json.loads(gh("issue", "list", "-R", repo, "--state", "open", "--milestone", current["title"], "--limit", "500",
                           "--json", "number,title,labels,body"))
    ready, skipped = [], []
    for it in issues:
        labels = [lb["name"] for lb in it["labels"]]
        prio = next((int(lb.split(":")[1]) for lb in labels if lb.startswith("priority:")), 9)
        section = re.split(r"(?m)^## Depends on\s*$", it["body"] or "", maxsplit=1)
        deps = {int(n) for n in re.findall(r"#(\d+)", section[1].split("\n## ")[0])} if len(section) > 1 else set()
        waiting = sorted(deps & open_numbers)
        row = (prio, it["number"], it["title"], labels)
        if "status: blocked" in labels:
            skipped.append((row, "status: blocked"))
        elif waiting:
            skipped.append((row, "waits for " + ", ".join(f"#{n}" for n in waiting)))
        else:
            ready.append(row)
    ready.sort()
    print(f"Current wave: {current['title']} ({current['open_issues']} open, {current['closed_issues']} closed)")
    if not ready:
        print("No issue of this wave can be started now:")
    for prio, number, title, labels in (ready if args.all else ready[:1]):
        note = "  [needs maintainer]" if "status: needs maintainer" in labels else ""
        print(f"{'Next' if not args.all else 'Ready'}: #{number} {title}  (priority {prio}){note}")
    for (prio, number, title, _labels), why in sorted(skipped):
        print(f"Skipped: #{number} {title}  ({why})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
