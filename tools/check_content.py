#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Checks a Git repository for content that does not belong in a public repository.

It looks, in the files and optionally in the whole history, for:

  * personal data: e-mail addresses, phone numbers, CPF, enrolment numbers, home-folder paths;
  * secrets: private keys, tokens, credential files;
  * images, scans and other binaries;
  * vendored third-party folders and copyright notices of others.

Each finding is BLOCK (the commit must not go out) or REVIEW (a person decides).

Rules files (TOML) add checks: [[deny]] entries add patterns, [[allow]] entries accept findings that were
reviewed, and a [handouts] table compares every file with a folder of reference material. Two rules files
are read when they exist: tools/check_content.toml, with the findings reviewed for this repository, and
checks.local.toml at the root, which Git ignores and whose include = [...] list may name more files. The
local file holds what is specific to one machine or one person.

Usage:
    tools/check_content.py                      # the files of HEAD
    tools/check_content.py --staged             # what is staged for the next commit
    tools/check_content.py --history            # every version of every file, commit messages and tags
    tools/check_content.py --staged --rules more-rules.toml

Exits with 1 when there is a BLOCK finding (or a REVIEW finding, with --strict). It only reads.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

BLOCK, REVIEW = "BLOCK", "REVIEW"
DOC = re.compile(r"(?i)(^|/)(readme|leiame|agents|contributing|license|notice)[^/]*$|\.(md|txt|rst|adoc|tex|ipynb)$")
LOCAL_RULES = "checks.local.toml"
REVIEWED = "tools/check_content.toml"

# (id, level, scope, pattern); scope: "any" = all text, "doc" = documents and messages, "path" = file names.
RULES: list[tuple[str, str, str, str]] = [
    ("personal.email", BLOCK, "any",
     r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"),
    ("personal.phone", BLOCK, "any",
     r"(?<![\d.])(\+?55[ -]?)?\(?\b[1-9]\d\)?[ -]?9?\d{4}-\d{4}(?!\d)"),
    ("personal.cpf", BLOCK, "any",
     r"(?<!\d)\d{3}\.\d{3}\.\d{3}-\d{2}(?!\d)"),
    ("personal.cnpj", REVIEW, "any",
     r"(?<!\d)\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}(?!\d)"),
    ("personal.enrolment", REVIEW, "any",
     r"(?<!\d)(1[5-9]|2[0-3])\d{8}(?!\d)|(?<!\d)20(1[5-9]|2[0-3])\d{6}(?!\d)"),
    ("personal.path", BLOCK, "any",
     r"(?i)\b[A-Z]:\\Users\\[^\\\s\"']+|/home/(?!user\b|runner\b|vscode\b|dev\b|app\b)[a-z][\w.-]*/|/Users/(?!Shared\b)[A-Za-z][\w.-]*/"),
    ("secret.key", BLOCK, "any",
     r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\bgh[pousr]_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{30,}\b"
     r"|\bsk-[A-Za-z0-9_-]{24,}\b|\bxox[baprs]-[A-Za-z0-9-]{10,}"),
    ("secret.file", BLOCK, "path",
     r"(?i)(^|/)(\.env(\.[^/]*)?|id_(rsa|dsa|ecdsa|ed25519)|credentials\.json|\.npmrc|\.pypirc"
     r"|[^/]*\.(pem|pfx|p12|key|keystore|tfstate|tfvars))$"),
    ("secret.assignment", REVIEW, "any",
     r"(?i)\b(password|passwd|senha|secret|token|api[_-]?key)\b\s*[:=]\s*['\"][^'\"\s]{6,}['\"]"),
    ("third-party.copyright", REVIEW, "any",
     r"(?i)copyright (\(c\)|©)?\s*(19|20)\d\d(?!.*Ruan Pato)|@author(?!.*Ruan)|all rights reserved"),
    ("third-party.folder", BLOCK, "path",
     r"(?i)(^|/)(node_modules|vendor|bower_components|__pycache__|\.venv|venv|dist|build)/"),
]

# Earlier names of the built-in rules. [[allow]] entries of a rules file may still use them.
ALIASES = {
    "personal.email": "pessoal.email", "personal.phone": "pessoal.telefone", "personal.cpf": "pessoal.cpf",
    "personal.cnpj": "pessoal.cnpj", "personal.enrolment": "pessoal.matricula", "personal.path": "pessoal.caminho",
    "secret.key": "segredo.chave", "secret.file": "segredo.arquivo", "secret.assignment": "segredo.atribuicao",
    "third-party.copyright": "terceiros.copyright", "third-party.folder": "terceiros.pasta",
    "third-party.minified": "terceiros.minificado", "third-party.copy-of-handout": "terceiros.copia-de-anexo",
    "third-party.part-of-handout": "terceiros.parte-de-anexo", "handout.statement-copied": "enunciado.copiado",
    "binary.extension": "binario.extensao", "binary.signature": "binario.assinatura",
    "binary.content": "binario.conteudo", "image.extension": "imagem.extensao",
}

BINARY_EXT = {"png", "jpg", "jpeg", "gif", "bmp", "tif", "tiff", "webp", "ico", "heic", "psd", "xcf", "pdf", "doc", "docx",
              "odt", "ppt", "pptx", "xls", "xlsx", "ods", "zip", "rar", "7z", "tar", "gz", "sb2", "sb3", "exe", "o", "obj",
              "out", "class", "jar", "pyc", "bin", "dll", "so", "dylib", "wav", "mp3", "ogg", "mp4", "mov", "swo", "swp"}
IMAGE_TEXT_EXT = {"svg"}
MAGIC = [(b"\x89PNG\r\n\x1a\n", "png"), (b"\xff\xd8\xff", "jpeg"), (b"GIF8", "gif"), (b"%PDF-", "pdf"), (b"PK\x03\x04", "zip"),
         (b"\x00\x00\x01\x00", "ico"), (b"RIFF", "riff"), (b"\x7fELF", "elf"), (b"MZ", "exe"), (b"\xca\xfe\xba\xbe", "class"),
         (b"b0VIM", "vim-swap"), (b"II*\x00", "tiff"), (b"MM\x00*", "tiff")]


def glob_to_regex(glob: str) -> re.Pattern:
    out, i = [], 0
    while i < len(glob):
        if glob.startswith("**/", i):
            out.append("(?:.*/)?"); i += 3
        elif glob.startswith("**", i):
            out.append(".*"); i += 2
        elif glob[i] == "*":
            out.append("[^/]*"); i += 1
        elif glob[i] == "?":
            out.append("[^/]"); i += 1
        else:
            out.append(re.escape(glob[i])); i += 1
    return re.compile("^" + "".join(out) + "$")


class Finding:
    __slots__ = ("rule", "level", "where", "line", "text")

    def __init__(self, rule, level, where, line, text):
        self.rule, self.level, self.where, self.line, self.text = rule, level, where, line, text


class Scanner:
    def __init__(self, repo: str, extra: dict):
        self.repo = repo
        self.rules = [(rid, lvl, scope, re.compile(rx)) for rid, lvl, scope, rx in RULES]
        # Accepted by default: the GitHub no-reply addresses and the domains reserved for examples.
        self.allow = [(re.compile(r"personal\.email"), glob_to_regex("**"),
                       re.compile(r"@users\.noreply\.github\.com|@example\.(com|org|net)|noreply@github\.com"))]
        self.findings: list[Finding] = []
        self.handouts: dict[str, set[str]] = {}
        self.handout_cfg: dict | None = None
        self.statements: list[tuple[str, set[str]]] = []
        for d in extra.get("deny", []):
            lvl = BLOCK if d.get("level", "block") == "block" else REVIEW
            self.rules.append((d["id"], lvl, d.get("where", "any"), re.compile(d["pattern"])))
        for a in extra.get("allow", []):
            self.allow.append((re.compile(a["rule"]), glob_to_regex(a.get("path", "**")),
                               re.compile(a["match"]) if a.get("match") else None))
        if extra.get("handouts"):
            self.handout_cfg = extra["handouts"]
            self._load_handouts()

    # ------------------------------------------------------------------ git
    def git(self, *args, inp=None) -> bytes:
        proc = subprocess.run(["git", "-C", self.repo, "-c", "core.quotepath=off", *args], input=inp, capture_output=True)
        if proc.returncode != 0:
            raise SystemExit(f"git {' '.join(args)} failed:\n{proc.stderr.decode('utf-8', 'replace')}")
        return proc.stdout

    def blob(self, sha: str) -> bytes:
        if getattr(self, "_batch", None) is None:
            self._batch = subprocess.Popen(["git", "-C", self.repo, "cat-file", "--batch"],
                                           stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self._batch.stdin.write(sha.encode() + b"\n")
        self._batch.stdin.flush()
        header = self._batch.stdout.readline().split()
        data = self._batch.stdout.read(int(header[2]))
        self._batch.stdout.read(1)
        return data

    # ------------------------------------------------------------------ reference material
    @staticmethod
    def code_lines(data: bytes) -> set[str] | None:
        if b"\0" in data[:8000]:
            return None
        out = set()
        for line in data.decode("utf-8", "replace").splitlines():
            s = re.sub(r"\s+", "", line)
            if len(s) >= 12 and not s.startswith(("//", "#", "*", "/*", "--")):
                out.add(s)
        return out

    @staticmethod
    def sentences(text: str) -> set[str]:
        text = re.sub(r"[*_`#>\[\]()|]", " ", text)
        out = set()
        for chunk in re.split(r"(?<=[.!?;:])\s+|\n\s*\n|\n\s*[-*\d]+[.)]?\s+", text):
            s = re.sub(r"\W+", " ", chunk.lower()).strip()
            if len(s) >= 60:
                out.add(s)
        return out

    def _load_handouts(self):
        """Reads the reference material named by [handouts]:

        root                    the folder to walk
        only_dir                files are compared only inside folders with this name
        statement_file          files with this name are texts whose sentences must not be copied
        statement_marker        when given, only the part of a statement file after this line is compared
        skip_dirs               folders whose name matches this pattern are not read
        skip_activities         same, for the folders that hold one activity each
        statements_everywhere   compare the statements with every file, not only with documents
        """
        cfg = self.handout_cfg
        root = Path(cfg["root"])
        if not root.is_dir():
            print(f"WARNING: the folder of reference material was not found: {root}", file=sys.stderr)
            return
        skip = [re.compile(cfg[k]) for k in ("skip_dirs", "skip_activities") if cfg.get(k)]
        for cur, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if not any(rx.search(d) for rx in skip)]
            rel = "/".join(Path(cur).relative_to(root).parts)
            if Path(cur).name == cfg.get("only_dir", ""):
                for name in files:
                    p = Path(cur) / name
                    if p.stat().st_size <= 2_000_000 and not re.match(r"(?i)(license|copying)", name):
                        lines = self.code_lines(p.read_bytes())
                        if lines and len(lines) >= 8:
                            self.handouts[f"{rel}/{name}"] = lines
            if cfg.get("statement_file") and cfg["statement_file"] in files:
                text = (Path(cur) / cfg["statement_file"]).read_text(encoding="utf-8", errors="replace")
                if cfg.get("statement_marker"):
                    text = text.split(cfg["statement_marker"], 1)[-1]
                sents = self.sentences(text)
                if sents:
                    self.statements.append((rel, sents))

    # ------------------------------------------------------------------ checks
    def add(self, rule, level, where, line, text):
        names = (rule, ALIASES.get(rule, rule))
        for rule_rx, path_rx, match_rx in self.allow:
            if any(rule_rx.fullmatch(n) for n in names) and path_rx.match(where.split(" @ ")[0]) \
                    and (match_rx is None or match_rx.search(text)):
                return
        self.findings.append(Finding(rule, level, where, line, text.strip()[:160]))

    def check_path(self, path: str, where: str):
        for rid, lvl, scope, rx in self.rules:
            if scope == "path" and rx.search(path):
                self.add(rid, lvl, where, 0, path)
        ext = path.rsplit(".", 1)[-1].lower() if "." in path.rsplit("/", 1)[-1] else ""
        if ext in BINARY_EXT:
            self.add("binary.extension", BLOCK, where, 0, f".{ext}")
        if ext in IMAGE_TEXT_EXT:
            self.add("image.extension", BLOCK, where, 0, f".{ext}")

    def check_blob(self, path: str, data: bytes, where: str):
        for magic, kind in MAGIC:
            if data.startswith(magic):
                self.add("binary.signature", BLOCK, where, 0, kind)
                return
        if b"\0" in data[:8000]:
            self.add("binary.content", BLOCK, where, 0, "binary file")
            return
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            text = data.decode("latin-1")
        self.check_text(text, where, is_doc=bool(DOC.search(path)))
        if max((len(ln) for ln in text.split("\n")), default=0) > 5000 and not path.endswith((".lock", ".json", ".csv")):
            self.add("third-party.minified", REVIEW, where, 0, "a line longer than 5000 characters")
        if self.handouts and not re.search(r"(?i)(^|/)(license|copying)[^/]*$", path):
            lines = self.code_lines(data)
            if lines and len(lines) >= 8:
                for name, hl in self.handouts.items():
                    common = len(lines & hl)
                    if common < 8:
                        continue
                    both, contained = min(common / len(lines), common / len(hl)), common / min(len(lines), len(hl))
                    if both >= 0.95:
                        self.add("third-party.copy-of-handout", BLOCK, where, 0, f"{both:.0%} the same as {name}")
                    elif contained >= 0.45 and common >= 10:
                        self.add("third-party.part-of-handout", REVIEW, where, 0, f"{common} lines in common with {name}")
        if self.statements and (DOC.search(path) or self.handout_cfg.get("statements_everywhere")):
            sents = self.sentences(text)
            for name, st in self.statements:
                common = len(sents & st)
                if common >= 2 or (common == 1 and len(st) <= 3):
                    self.add("handout.statement-copied", BLOCK, where, 0, f"{common} sentence(s) the same as in {name}")

    def check_text(self, text: str, where: str, is_doc: bool):
        for n, line in enumerate(text.split("\n"), 1):
            if len(line) > 2000:
                line = line[:2000]
            for rid, lvl, scope, rx in self.rules:
                if scope == "path" or (scope == "doc" and not is_doc):
                    continue
                m = rx.search(line)
                if m:
                    self.add(rid, lvl, where, n, line[max(0, m.start() - 60):m.end() + 60])

    # ------------------------------------------------------------------ sources
    def scan_tree(self, rev: str = "HEAD"):
        for ent in self.git("ls-tree", "-r", "-z", rev).split(b"\0"):
            if not ent:
                continue
            meta, path = ent.split(b"\t", 1)
            sha, path = meta.split()[2].decode(), path.decode("utf-8")
            self.check_path(path, path)
            self.check_blob(path, self.blob(sha), path)

    def scan_staged(self):
        names = self.git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR").decode("utf-8").split("\0")
        for path in filter(None, names):
            self.check_path(path, path)
            self.check_blob(path, self.git("show", f":{path}"), path)

    def scan_history(self):
        paths = defaultdict(set)
        for line in self.git("rev-list", "--objects", "--all").decode("utf-8", "replace").splitlines():
            sha, _, path = line.partition(" ")
            if path:
                paths[sha].add(path)
        info = self.git("cat-file", "--batch-check", inp=("\n".join(paths) + "\n").encode()).decode().splitlines()
        for line in info:
            sha, typ, _size = line.split()
            if typ != "blob":
                continue
            data = self.blob(sha)
            for path in sorted(paths[sha]):
                where = f"{path} @ {sha[:10]}"
                self.check_path(path, where)
                self.check_blob(path, data, where)
        fmt = "%H%x1f%an <%ae>%x1f%cn <%ce>%x1f%B%x1e"
        for rec in self.git("log", "--all", f"--format={fmt}").decode("utf-8", "replace").split("\x1e"):
            rec = rec.strip("\n")
            if rec:
                sha, _author, _committer, msg = rec.split("\x1f")
                self.check_text(msg, f"message of commit {sha[:10]}", is_doc=True)
        for ref in self.git("for-each-ref", "--format=%(refname)%1f%(contents)%1e").decode("utf-8", "replace").split("\x1e"):
            ref = ref.strip("\n")
            if ref:
                name, _, contents = ref.partition("\x1f")
                self.check_text(name, f"reference {name}", is_doc=True)
                if name.startswith("refs/tags/"):
                    self.check_text(contents, f"message of tag {name[10:]}", is_doc=True)


def load_rules(paths: list[Path]) -> dict:
    """Merges rules files: lists are joined, tables are replaced. include = [...] names more files."""
    extra: dict = {}
    seen: set[Path] = set()

    def load(path: Path):
        path = path.expanduser().resolve()
        if path in seen:
            return
        seen.add(path)
        with open(path, "rb") as fh:
            data = tomllib.load(fh)
        for inc in data.pop("include", []):
            load((path.parent / inc) if not Path(inc).is_absolute() else Path(inc))
        for key, value in data.items():
            if isinstance(value, list):
                extra.setdefault(key, []).extend(value)
            else:
                extra[key] = value

    for p in paths:
        load(p)
    return extra


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--tree", action="store_true", help="check the files of HEAD (the default)")
    ap.add_argument("--staged", action="store_true", help="check only what is staged for the next commit")
    ap.add_argument("--history", action="store_true", help="check every version of every file, commit messages and tags")
    ap.add_argument("--rules", type=Path, action="append", default=[], help="a rules file (TOML); may be repeated")
    ap.add_argument("--no-local-rules", action="store_true", help=f"do not read {LOCAL_RULES}")
    ap.add_argument("--strict", action="store_true", help="REVIEW findings also fail")
    ap.add_argument("--report", type=Path, help="write every finding to a Markdown file")
    ap.add_argument("--max", type=int, default=12, help="examples shown per rule (default: 12)")
    args = ap.parse_args()
    if not (args.tree or args.staged or args.history):
        args.tree = True
    rule_files = list(args.rules)
    top = subprocess.run(["git", "-C", args.repo, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    root = Path(top.stdout.strip()) if top.returncode == 0 else None
    if root and (root / LOCAL_RULES).is_file() and not args.no_local_rules:
        rule_files.insert(0, root / LOCAL_RULES)
    if root and (root / REVIEWED).is_file():
        rule_files.insert(0, root / REVIEWED)
    sc = Scanner(args.repo, load_rules(rule_files))
    if args.history:
        sc.scan_history()
    if args.tree:
        sc.scan_tree()
    if args.staged:
        sc.scan_staged()

    seen, uniq = set(), []
    for f in sc.findings:
        key = (f.rule, f.where, f.line, f.text)
        if key not in seen:
            seen.add(key)
            uniq.append(f)
    by_rule = defaultdict(list)
    for f in uniq:
        by_rule[(f.level, f.rule)].append(f)
    counts = Counter(f.level for f in uniq)
    sources = f" | rules files: {len(rule_files)}" if rule_files else ""
    if sc.handout_cfg:
        sources += f" | reference files compared: {len(sc.handouts)}, statements compared: {len(sc.statements)}"
    print(f"checked {Path(args.repo).resolve()}: {counts.get(BLOCK, 0)} BLOCK, {counts.get(REVIEW, 0)} REVIEW{sources}")
    for (level, rule), items in sorted(by_rule.items()):
        print(f"\n[{level}] {rule}: {len(items)}")
        for f in items[:args.max]:
            loc = f.where + (f":{f.line}" if f.line else "")
            print(f"   {loc}  |  {f.text}")
        if len(items) > args.max:
            print(f"   ... and {len(items) - args.max} more")
    if args.report:
        lines = ["# Content check", "", f"- BLOCK: {counts.get(BLOCK, 0)}", f"- REVIEW: {counts.get(REVIEW, 0)}", ""]
        for (level, rule), items in sorted(by_rule.items()):
            lines += [f"## [{level}] {rule} ({len(items)})", ""]
            lines += [f"- `{f.where}{':' + str(f.line) if f.line else ''}`: {f.text}" for f in items]
            lines.append("")
        args.report.write_text("\n".join(lines), encoding="utf-8")
        print(f"\nevery finding is in {args.report}")
    return 1 if counts.get(BLOCK) or (args.strict and counts.get(REVIEW)) else 0


if __name__ == "__main__":
    sys.exit(main())
