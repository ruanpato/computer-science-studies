#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Checks the identity, dates, messages, shape of the history and tags of this repository.

For every commit reachable from the given ref it checks:

  * author and committer are the identity of the repository;
  * the history is linear, with one root and no merge;
  * dates are in order; in the coursework (up to the tag coursework-complete) author and committer dates are
    equal and no later than 2022; after it, no commit is dated before that tag or in the future;
  * the subject follows Conventional Commits, in English, and no line credits a tool or another author;
  * tags are annotated, have the expected names and sit on the right commits;
  * file names work on Windows, macOS and Linux.

Usage:
    tools/check_commits.py                          # the whole history
    tools/check_commits.py --since-originals        # only the commits after the coursework (daily use)
    tools/check_commits.py --message-file FILE      # one commit message, as the commit-msg hook does

Exits with 1 when there is an error. It only reads.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

NAME = "Ruan Pato"
EMAIL = "19377913+ruanpato@users.noreply.github.com"
ORIGINALS_TAG = "coursework-complete"
ORIGINALS_CUTOFF_YEAR = 2022
SUBJECT = re.compile(r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore)(\([a-z0-9][a-z0-9-]*\))?: [a-z0-9`\"'(\[].*[^.\s]$")
TAG_NAMES = re.compile(r"^(coursework-(20\d\d|complete)|wave-\d+)$")
PORTUGUESE = re.compile(r"(?i)\b(adiciona|adicionar|corrige|corrigir|atualiza|atualizar|ajusta|ajustar|cria|criar|implementa"
                        r"|implementar|remover|trabalhos?|exerc[íi]cios?|arquivos?|tamb[ée]m|n[ãa]o)\b|[ãõçáéíóúâêô]")
ATTRIBUTION = re.compile(r"(?im)^(co-authored-by|signed-off-by|generated (with|by)|reviewed-by)\b")


def git(repo, *args) -> str:
    proc = subprocess.run(["git", "-C", repo, "-c", "core.quotepath=off", *args], capture_output=True)
    if proc.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed:\n{proc.stderr.decode('utf-8', 'replace')}")
    return proc.stdout.decode("utf-8", "replace")


def check_message(subject: str, body: str, errors: list, warnings: list, prefix: str = "", portuguese_is_error=False,
                  max_length: int = 72):
    if not SUBJECT.match(subject):
        errors.append(f"{prefix}the subject does not follow Conventional Commits (type(scope): subject, "
                      f"lower case, no final period): {subject}")
    elif len(subject) > max_length:
        warnings.append(f"{prefix}the subject has {len(subject)} characters (at most {max_length})")
    if PORTUGUESE.search(subject.split(": ", 1)[-1]):
        (errors if portuguese_is_error else warnings).append(f"{prefix}the subject looks Portuguese: {subject}")
    if ATTRIBUTION.search(body):
        errors.append(f"{prefix}the message has an attribution line (Co-authored-by, Signed-off-by, Generated with)")


def check_message_file(path: Path) -> int:
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if not ln.startswith("#")]
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        print("ERROR: the commit message is empty")
        return 1
    errors, warnings = [], []
    check_message(lines[0].rstrip(), "\n".join(lines[1:]), errors, warnings, portuguese_is_error=True)
    for w in warnings:
        print("WARNING:", w)
    for e in errors:
        print("ERROR:", e)
    return 1 if errors else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--ref", default="HEAD")
    ap.add_argument("--since-originals", action="store_true", help=f"check only the commits after {ORIGINALS_TAG}")
    ap.add_argument("--message-file", type=Path, help="check one commit message and nothing else")
    args = ap.parse_args()
    if args.message_file:
        return check_message_file(args.message_file)
    repo = args.repo
    errors, warnings = [], []

    fmt = "%H%x1f%P%x1f%an%x1f%ae%x1f%cn%x1f%ce%x1f%at%x1f%ct%x1f%ai%x1f%G?%x1f%s%x1f%b%x1e"
    commits = []
    for rec in git(repo, "log", "--topo-order", "--reverse", f"--format={fmt}", args.ref).split("\x1e"):
        rec = rec.strip("\n")
        if rec:
            h, p, an, ae, cn, ce, at, ct, ai, sig, s, b = rec.split("\x1f")
            commits.append(dict(sha=h, parents=p.split(), an=an, ae=ae, cn=cn, ce=ce, at=int(at), ct=int(ct), ai=ai,
                                sig=sig, subject=s, body=b))
    if not commits:
        raise SystemExit("no commit")

    tags = {}
    for line in git(repo, "for-each-ref", "refs/tags",
                    "--format=%(refname:short)%09%(objecttype)%09%(*objectname)%09%(objectname)%09"
                    "%(taggername) %(taggeremail)%09%(taggerdate:unix)").splitlines():
        name, typ, peeled, obj, tagger, tdate = (line.split("\t") + [""] * 6)[:6]
        tags[name] = dict(type=typ, commit=peeled or obj, tagger=tagger.strip(), date=int(tdate) if tdate else None)

    index = {c["sha"]: i for i, c in enumerate(commits)}
    if ORIGINALS_TAG in tags and tags[ORIGINALS_TAG]["commit"] in index:
        split = index[tags[ORIGINALS_TAG]["commit"]]       # index of the last coursework commit
    else:
        warnings.append(f"no tag {ORIGINALS_TAG}: every commit was checked as coursework")
        split = len(commits) - 1
    baseline = tags.get(ORIGINALS_TAG, {}).get("date")
    now = dt.datetime.now(dt.timezone.utc).timestamp()

    roots = [c for c in commits if not c["parents"]]
    merges = [c for c in commits if len(c["parents"]) > 1]
    if len(roots) != 1:
        errors.append(f"the history has {len(roots)} roots (expected: 1)")
    if merges:
        errors.append(f"{len(merges)} merge commit(s); the history must be linear: "
                      + ", ".join(m["sha"][:7] for m in merges[:5]))

    last = 0
    start = split + 1 if args.since_originals else 0
    for i, c in enumerate(commits):
        if i < start:
            last = max(last, c["at"])
            continue
        short = c["sha"][:7]
        if (c["an"], c["ae"]) != (NAME, EMAIL):
            errors.append(f"{short}: author is {c['an']} <{c['ae']}>")
        if (c["cn"], c["ce"]) != (NAME, EMAIL):
            errors.append(f"{short}: committer is {c['cn']} <{c['ce']}>")
        if c["at"] < last:
            errors.append(f"{short}: dated before the previous commit ({c['ai']})")
        last = max(last, c["at"])
        year = int(c["ai"][:4])
        if i <= split:
            if c["at"] != c["ct"]:
                errors.append(f"{short}: in the coursework, the committer date must equal the author date")
            if year > ORIGINALS_CUTOFF_YEAR:
                errors.append(f"{short}: a commit of {year} before the tag {ORIGINALS_TAG}")
            if c["body"].strip():
                warnings.append(f"{short}: a coursework commit with a message body")
        else:
            if baseline and c["at"] < baseline - 86400:
                errors.append(f"{short}: a new commit with an old date ({c['ai']})")
            if c["at"] > now + 600 or c["ct"] > now + 600:
                errors.append(f"{short}: dated in the future ({c['ai']})")
            if abs(c["ct"] - c["at"]) > 14 * 86400:
                warnings.append(f"{short}: author and committer dates more than 14 days apart")
        # New subjects keep to 72 characters; the coursework subjects stay as they are, up to 100.
        check_message(c["subject"], c["body"], errors, warnings, prefix=f"{short}: ", max_length=100 if i <= split else 72)

    last_of_year = {}
    for c in commits[:split + 1]:
        last_of_year[int(c["ai"][:4])] = c["sha"]
    for name, t in sorted(tags.items()):
        if not TAG_NAMES.match(name):
            errors.append(f"unexpected tag name: {name}")
        if t["type"] != "tag":
            errors.append(f"tag {name} is not annotated")
        elif NAME not in t["tagger"] or EMAIL not in t["tagger"]:
            errors.append(f"tag {name} was made by {t['tagger']}")
        if t["commit"] not in index:
            errors.append(f"tag {name} points to a commit outside {args.ref}")
        m = re.match(r"coursework-(20\d\d)$", name)
        if m and last_of_year.get(int(m.group(1))) != t["commit"]:
            errors.append(f"tag {name} is not on the last commit of {m.group(1)}")
        if name.startswith("wave-") and t["commit"] in index and index[t["commit"]] <= split:
            errors.append(f"tag {name} comes before the end of the coursework")
    for year in last_of_year:
        if f"coursework-{year}" not in tags:
            warnings.append(f"tag coursework-{year} is missing")

    paths = [p for p in git(repo, "ls-tree", "-r", "--name-only", "-z", args.ref).split("\0") if p]
    lower = defaultdict(list)
    for p in paths:
        lower[p.lower()].append(p)
        if re.search(r'[<>:"|?*\\]', p) or any(part.endswith((" ", ".")) for part in p.split("/")):
            errors.append(f"a file name that Windows does not accept: {p}")
        if len(p) > 180:
            warnings.append(f"a path of {len(p)} characters: {p}")
    for group in lower.values():
        if len(group) > 1:
            errors.append(f"paths that differ only in case: {group}")

    years = Counter(int(c["ai"][:4]) for c in commits)
    signed = sum(c["sig"] not in ("N", "") for c in commits)
    print(f"repository: {repo}")
    print(f"commits: {len(commits)} (coursework: {split + 1}; after it: {len(commits) - split - 1}) | "
          f"roots: {len(roots)} | merges: {len(merges)} | signed: {signed}")
    print("per year: " + ", ".join(f"{y}: {n}" for y, n in sorted(years.items())))
    print(f"first: {commits[0]['ai']}  last: {commits[-1]['ai']}")
    print("tags: " + (", ".join(sorted(tags)) or "none"))
    print(f"files: {len(paths)}")
    for w in warnings:
        print("WARNING:", w)
    for e in errors:
        print("ERROR:", e)
    print(f"\nresult: {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
