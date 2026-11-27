"""Builds the technique index of the problem solutions from index.toml.

    python3 build_index.py           write the generated part of README.md and README.pt-BR.md
    python3 build_index.py --check   fail if a solution file is not tagged, if a tagged file does not
                                     exist, if a README is not up to date or if a link in it is broken

The generated part of each README lies between the two marker comments in it.
"""

import os
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
START = "<!-- build_index.py writes from here -->"
END = "<!-- build_index.py writes up to here -->"
READMES = {"en": HERE / "README.md", "pt": HERE / "README.pt-BR.md"}
LANGUAGES = {".c": "C", ".cpp": "C++", ".pas": "Pascal", ".py": "Python"}
WORDS = {
    "en": {
        "stub": "stub",
        "does-not-compile": "does not compile",
        "solutions": "Solutions",
        "unfinished": "Stubs and drafts",
        "lists": "Stubs and drafts by list",
        "lists_intro": "Files of the lists whose code names no technique, under the topic of their list.",
        "list": "List",
        "topic": "Topic of the list",
        "files": "Files",
        "languages": "Languages",
        "no_topic": "not given",
        "judge": "Judge",
        "problem": "Problem",
        "technique": "Technique",
        "of_list": "list topic: {}",
    },
    "pt": {
        "stub": "esboço",
        "does-not-compile": "não compila",
        "solutions": "Soluções",
        "unfinished": "Esboços e rascunhos",
        "lists": "Esboços e rascunhos por lista",
        "lists_intro": "Arquivos das listas cujo código não indica uma técnica, sob o tema da sua lista.",
        "list": "Lista",
        "topic": "Tema da lista",
        "files": "Arquivos",
        "languages": "Linguagens",
        "no_topic": "não informado",
        "judge": "Juiz",
        "problem": "Problema",
        "technique": "Técnica",
        "of_list": "tema da lista: {}",
    },
}


@dataclass(frozen=True)
class Solution:
    path: PurePosixPath  # relative to the root of the repository

    @property
    def judge(self) -> str:
        name = self.path.name
        if name.startswith("uva_"):
            return "UVa"
        return "URI"

    @property
    def number(self) -> int:
        match = re.match(r"(?:uri_|uva_)?(\d+)", self.path.name)
        assert match, self.path
        return int(match.group(1))

    @property
    def label(self) -> str:
        if self.path.parent.name.startswith(("lesson-", "list-")):
            return f"{self.path.parent.name}/{self.path.name}"
        return self.language

    @property
    def language(self) -> str:
        return LANGUAGES[self.path.suffix]


def load() -> dict:
    with open(HERE / "index.toml", "rb") as file:
        return tomllib.load(file)


def resolve(index: dict, name: str) -> PurePosixPath:
    folder, _, file = name.partition(":")
    return PurePosixPath(index["folders"][folder]) / file


def solution_files(index: dict) -> set[PurePosixPath]:
    """Every solution file of the indexed folders, found on disk."""
    found = set()
    for key, folder in index["folders"].items():
        base = ROOT / folder
        pattern = "*/*" if key == "apt" else "*"
        for path in base.glob(pattern):
            if path.suffix in LANGUAGES and path.parent.name != "tests":
                found.add(PurePosixPath(path.relative_to(ROOT).as_posix()))
    return found


def link(path: PurePosixPath) -> str:
    return Path(os.path.relpath(ROOT / path, HERE)).as_posix()


def file_link(index: dict, solution: Solution, words: dict) -> str:
    state = ""
    for name in ("stub", "does-not-compile"):
        if str(solution.path) in {str(resolve(index, f)) for f in index["state"][name]}:
            state = f" ({words[name]})"
    return f"[{solution.label}]({link(solution.path)}){state}"


def by_problem(solutions: list[Solution]) -> dict[tuple[str, int], list[Solution]]:
    groups: dict[tuple[str, int], list[Solution]] = {}
    for solution in sorted(solutions, key=lambda s: (s.judge, s.number, str(s.path))):
        groups.setdefault((solution.judge, solution.number), []).append(solution)
    return groups


def unfinished(index: dict) -> set[str]:
    return {
        str(resolve(index, f))
        for name in ("stub", "does-not-compile")
        for f in index["state"][name]
    }


def generate(index: dict, language: str) -> str:
    words = WORDS[language]
    pending = unfinished(index)
    lines: list[str] = []
    technique_of: dict[str, str] = {}
    for technique in index["technique"]:
        name = technique[language]
        solutions = [Solution(resolve(index, f)) for f in technique["files"]]
        for solution in solutions:
            technique_of[str(solution.path)] = name
        lines += [f"### {name}", "", technique[f"when_{language}"], ""]
        for title, chosen in (
            (words["solutions"], [s for s in solutions if str(s.path) not in pending]),
            (words["unfinished"], [s for s in solutions if str(s.path) in pending]),
        ):
            if not chosen:
                continue
            lines += [f"{title}:", ""]
            for (judge, number), group in by_problem(chosen).items():
                files = ", ".join(file_link(index, s, words) for s in group)
                lines.append(f"- {judge} {number}: {files}")
            lines.append("")

    lines += [f"### {words['lists']}", "", words["lists_intro"], ""]
    lines += [
        f"| {words['list']} | {words['topic']} | {words['files']} |",
        "|---|---|---|",
    ]
    listed: dict[str, str] = {}
    for entry in index["list"]:
        folder = resolve(index, entry["folder"])
        topic = entry[language] or words["no_topic"]
        files = sorted(
            (
                Solution(PurePosixPath(p))
                for p in pending
                if PurePosixPath(p).parent == folder and p not in technique_of
            ),
            key=lambda s: (s.judge, s.number, str(s.path)),
        )
        for solution in files:
            listed[str(solution.path)] = words["of_list"].format(topic)
        names = ", ".join(f"[{s.judge} {s.number}]({link(s.path)})" for s in files)
        lines.append(f"| [{folder.name}]({link(folder)}) | {topic} | {names} |")
    lines.append("")

    everything = [Solution(PurePosixPath(p)) for p in list(technique_of) + list(listed)]
    lines += [
        "### " + {"en": "Index by problem", "pt": "Índice por problema"}[language],
        "",
    ]
    columns = ("judge", "problem", "technique", "languages", "files")
    lines.append("| " + " | ".join(words[column] for column in columns) + " |")
    lines.append("|---|---|---|---|---|")
    for (judge, number), group in by_problem(everything).items():
        kinds = []
        for solution in group:
            kind = technique_of.get(str(solution.path)) or listed[str(solution.path)]
            if kind not in kinds:
                kinds.append(kind)
        languages = ", ".join(dict.fromkeys(s.language for s in group))
        files = ", ".join(file_link(index, s, words) for s in group)
        lines.append(
            f"| {judge} | {number} | {'; '.join(kinds)} | {languages} | {files} |"
        )
    return "\n".join(lines) + "\n"


def problems(index: dict) -> list[str]:
    """What is wrong with the tags, as messages; empty when they are right."""
    messages = []
    on_disk = solution_files(index)
    tagged: list[str] = [
        f for technique in index["technique"] for f in technique["files"]
    ]
    states = [f for name in ("stub", "does-not-compile") for f in index["state"][name]]
    for name in tagged + states:
        if resolve(index, name) not in on_disk:
            messages.append(f"{name}: no such solution file")
    for name in {n for n in tagged if tagged.count(n) > 1}:
        messages.append(f"{name}: in more than one technique")
    list_folders = {resolve(index, entry["folder"]) for entry in index["list"]}
    covered = {resolve(index, n) for n in tagged}
    covered |= {
        resolve(index, n) for n in states if resolve(index, n).parent in list_folders
    }
    for path in sorted(on_disk - covered):
        messages.append(f"{path}: not in the index")
    return messages


def replace_generated(text: str, generated: str) -> str:
    start, end = text.index(START) + len(START), text.index(END)
    return text[:start] + "\n" + generated + text[end:]


def broken_links(readme: Path) -> list[str]:
    messages = []
    for target in re.findall(r"\]\(([^)]+)\)", readme.read_text(encoding="utf-8")):
        if re.match(r"[a-z]+:", target):
            continue
        path = target.split("#")[0]
        if path and not (readme.parent / path).exists():
            messages.append(f"{readme.name}: broken link {target}")
    return messages


def main() -> int:
    index = load()
    messages = problems(index)
    check = "--check" in sys.argv[1:]
    for language, readme in READMES.items():
        text = readme.read_text(encoding="utf-8")
        updated = replace_generated(text, generate(index, language))
        if check and updated != text:
            messages.append(
                f"{readme.name}: not up to date; run python3 build_index.py"
            )
        elif not check and updated != text:
            readme.write_text(updated, encoding="utf-8", newline="\n")
        messages += broken_links(readme)
    for message in messages:
        print(message)
    if messages:
        return 1
    count = len(solution_files(index))
    print(
        f"{count} files indexed, every link resolves and both READMEs are up to date."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
