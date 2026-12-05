"""The documents of the case study against project.toml: every figure, in both languages."""

import re
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
NOTES = WORK.parent / "notes"
sys.path.insert(0, str(WORK))

import figures

LANGUAGES = ("en", "pt")
SUFFIX = {"en": ".md", "pt": ".pt-BR.md"}


def read(folder: Path, name: str, language: str) -> str:
    return (folder / (name + SUFFIX[language])).read_text(encoding="utf-8")


def flat(text: str) -> str:
    """The text with every run of spaces and line breaks as one space, so that a sentence can be looked for."""
    return re.sub(r"\s+", " ", text)


def number(value: float, language: str, spec: str = "g") -> str:
    """A number as the documents write it: a decimal comma in Portuguese and a minus sign that is not a hyphen."""
    text = format(value, spec).replace("-", "−")
    return text.replace(".", ",") if language == "pt" else text


def row(*cells: str) -> str:
    return "| " + " | ".join(cells) + " |"


def charts(text: str) -> list[list[list[float]]]:
    """The series, bars and lines, of each Mermaid xychart of a document."""
    blocks = re.findall(r"```mermaid\nxychart-beta\n(.*?)```", text, re.DOTALL)
    series = r"^\s*(?:bar|line) \[(.*?)\]$"
    return [[[float(v) for v in s.split(",")] for s in re.findall(series, block, re.MULTILINE)] for block in blocks]


def sections(text: str) -> list[str]:
    """The sections of a document, split at the headings outside code blocks."""
    parts, fenced = [""], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if not fenced and re.match(r"#+ ", line):
            parts.append("")
        parts[-1] += line + "\n"
    return parts


def numbers(text: str) -> Counter[str]:
    """The numbers of a passage, without those inside links, with the decimal comma read as a point."""
    text = re.sub(r"\]\([^)]*\)", "]", text).replace("{,}", ".")
    return Counter(re.findall(r"\d+(?:\.\d+)?", re.sub(r"(?<=\d),(?=\d)", ".", text)))


class DocumentTest(unittest.TestCase):
    def setUp(self) -> None:
        self.data = figures.load()
        self.estimates = figures.estimates_of(self.data)
        self.burndown = figures.burndown_of(self.data)

    def check_passages(self, text: str, language: str, passages: list[str]) -> None:
        text = flat(text)
        for passage in passages:
            with self.subTest(language=language, passage=passage):
                self.assertTrue(passage in text, f"not found in the {language} text: {passage}")


class EstimatesTest(DocumentTest):
    def rows(self, language: str, ratio: str) -> list[str]:
        estimates = self.estimates
        tasks = [
            (task[language], str(task["estimated"]), str(task["total"]), number(error, language, "+d"), r)
            for task, error, r in zip(self.data["estimates"], estimates.errors, estimates.ratios, strict=True)
        ]
        name = {"en": "Sum", "pt": "Soma"}[language]
        totals = (sum(estimates.estimated), sum(estimates.total), number(estimates.signed_error, language, "+d"))
        lines = [row(*cells, number(r, language, ratio)) for *cells, r in tasks]
        return [*lines, row(*(f"**{cell}**" for cell in (name, *totals, number(estimates.ratio, language, ratio))))]

    def test_tables(self) -> None:
        """The table of the case study, in per cent, and the one of the note, with two decimals, follow from the data."""
        for language in LANGUAGES:
            self.check_passages(read(WORK, "case-study", language), language, self.rows(language, ".0%"))
            self.check_passages(read(NOTES, "scrum", language), language, self.rows(language, ".2f"))

    def test_chart(self) -> None:
        """The bars are the rounded ratios, and the line is an exact estimate."""
        percentages = [round(100 * ratio) for ratio in self.estimates.ratios]
        for language in LANGUAGES:
            chart = charts(read(WORK, "case-study", language))[0]
            self.assertEqual(chart, [percentages, [100] * len(percentages)], language)

    def test_claims_of_the_case_study(self) -> None:
        """What the text concludes from the five tasks is true of the data."""
        estimates = self.estimates
        signed, absolute, estimated = estimates.signed_error, estimates.absolute_error, sum(estimates.estimated)
        share = round(100 * estimated / 60 / self.burndown.actual[0])
        self.assertEqual(len([r for r in estimates.ratios if r > 1.85]), 3)
        self.assertEqual(len([r for r in estimates.ratios if 0.45 < r < 0.55]), 2)
        self.assertGreater(absolute, 2 * signed)
        largest = max(range(len(estimates.errors)), key=lambda i: estimates.errors[i])
        model = self.data["estimates"][largest]
        passages = {
            "en": [
                f"went {signed} minutes over the estimate",
                f"the error is {absolute} minutes: more than twice as much",
                f"the {estimated} minutes are about {share}% of the sprint",
                f"The {model['en']} was estimated at {model['estimated']} minutes and took {model['total']}.",
            ],
            "pt": [
                f"passaram {signed} minutos do estimado",
                f"o erro é de {absolute} minutos: mais que o dobro",
                f"os {estimated} minutos são cerca de {share}% da sprint",
                f"O {model['pt']} foi estimado em {model['estimated']} minutos e levou {model['total']}.",
            ],
        }
        for language in LANGUAGES:
            self.check_passages(read(WORK, "case-study", language), language, passages[language])

    def test_claims_of_the_note(self) -> None:
        """The errors of the note and the correction factor come from the data."""
        factor = round(self.estimates.ratio, 2)
        routes = [task for task in self.data["estimates"] if task["en"].endswith("routes")]
        (estimate,) = {task["estimated"] for task in routes}
        first, second = (task["total"] for task in routes)
        for language in LANGUAGES:
            corrected = number(round(factor * estimate, 1), language)
            passages = {
                "en": [f"routes {corrected} minutes instead of {estimate}, when they took {first} and {second}"],
                "pt": [f"rotas {corrected} minutos em vez de {estimate}, quando elas levaram {first} e {second}"],
            }[language]
            errors = [f"$E = {self.estimates.signed_error}$", f"$A = {self.estimates.absolute_error}$"]
            multiplier = {"en": "every new estimate by ", "pt": "toda estimativa nova por "}[language]
            multiplier += number(factor, language)
            self.check_passages(read(NOTES, "scrum", language), language, [*errors, multiplier, *passages])


class BurndownTest(DocumentTest):
    def test_table_and_chart(self) -> None:
        """The table has every reading, and the chart has those that both lines have."""
        shared = len(self.burndown.actual)
        for language in LANGUAGES:
            text = read(WORK, "case-study", language)
            ideal, actual = (
                [number(v, language) for v in line] for line in (self.burndown.ideal, self.burndown.actual)
            )
            missing = {"en": "not recorded", "pt": "sem registro"}[language]
            names = {"en": ("Ideal", "Actual"), "pt": ("Ideal", "Real")}[language]
            self.check_passages(text, language, [row(names[0], *ideal), row(names[1], *actual, missing)])
            self.assertEqual(charts(text)[1], [self.burndown.ideal[:shared], self.burndown.actual], language)

    def test_claims(self) -> None:
        """The flat stretch, the fall at once and the parts of sprint 2 are those of the data."""
        start, _, third, fourth = self.burndown.actual
        share = format(self.burndown.last_share, ".0%")
        ideal, sprint2 = self.burndown.ideal[3], self.data["sprint2"]
        first, second = sprint2["second_point"]
        for language in LANGUAGES:
            slow, flat_from, flat_to, fall = (
                number(v, language) for v in (start - third, start, third, third - fourth)
            )
            passages = {
                "en": [
                    f"the work that remains falls by {slow}, from {flat_from} to {flat_to}.",
                    f"it falls by {fall} at once: {share} of the whole recorded fall.",
                    f"At the fourth reading {fourth} still remain, and the ideal line is at {ideal}.",
                    f"it starts at {sprint2['start']}, and the second point has two values, about {first} and about {second}",
                ],
                "pt": [
                    f"o trabalho que falta cai {slow}, de {flat_from} para {flat_to}.",
                    f"cai {fall} de uma vez: {share} de toda a queda registrada.",
                    f"Na quarta leitura ainda faltam {fourth}, e a linha ideal está em {ideal}.",
                    f"começa em {sprint2['start']}, e no segundo ponto há dois valores, cerca de {first} e cerca de {second}",
                ],
            }
            self.check_passages(read(WORK, "case-study", language), language, passages[language])


class StoriesTest(DocumentTest):
    def test_backlog(self) -> None:
        """The backlog table lists the stories of the data, in order, and nothing else."""
        words = {"en": {True: "yes", False: "no"}, "pt": {True: "sim", False: "não"}}
        for language in LANGUAGES:
            expected = [
                row(story["id"], story[language], words[language][story["scenarios"]]) for story in self.data["stories"]
            ]
            text = read(WORK, "case-study", language)
            self.assertEqual([line for line in text.splitlines() if re.match(r"\| S\d", line)], expected, language)

    def test_priorities(self) -> None:
        """The text names the stories of high priority, and says that the priority of the others is not recorded."""
        self.assertEqual({story["priority"] for story in self.data["stories"]}, {"high", "not recorded"})
        first, second = (story["id"] for story in self.data["stories"] if story["priority"] == "high")
        passages = {
            "en": f"Stories {first} and {second} had high priority; the priority of the others is not in the data",
            "pt": f"As histórias {first} e {second} tinham prioridade alta; a prioridade das outras não está nos dados",
        }
        for language in LANGUAGES:
            self.check_passages(read(WORK, "case-study", language), language, [passages[language]])

    def test_codes(self) -> None:
        """The codes go from S01 to S10, and every code that a document cites is the code of a story."""
        codes = [story["id"] for story in self.data["stories"]]
        self.assertEqual(codes, [f"S{index:02}" for index in range(1, 11)])
        for language in LANGUAGES:
            cited = set(re.findall(r"\bS\d+\b", read(WORK, "case-study", language) + read(NOTES, "scrum", language)))
            self.assertEqual(cited, set(codes), language)

    def test_limitations(self) -> None:
        """The README says how many stories have no recorded priority."""
        unknown = sum(story["priority"] == "not recorded" for story in self.data["stories"])
        self.assertEqual((unknown, len(self.data["stories"])), (8, 10))
        self.check_passages(read(WORK, "README", "en"), "en", ["the priority of eight of the ten stories"])
        self.check_passages(read(WORK, "README", "pt"), "pt", ["a prioridade de oito das dez histórias"])


class ReviewQueueTest(unittest.TestCase):
    """The invented example of the note: six tasks of 4 hours, and one has its code finished at the end of each day."""

    TASKS, HOURS = 6, 4

    def remaining(self, reviews: list[int]) -> list[int]:
        """The hours that remain at the end of each day, when the code that waits is reviewed on the days given."""
        done = [max((day for day in reviews if day <= today), default=0) for today in range(self.TASKS + 1)]
        return [self.HOURS * (self.TASKS - count) for count in done]

    def mean_wait(self, reviews: list[int]) -> float:
        return sum(min(day for day in reviews if day >= task) - task for task in range(1, self.TASKS + 1)) / self.TASKS

    def test_example(self) -> None:
        """The two lines, the queue and the mean wait are the ones computed, and Little's law gives the mean queue."""
        days = list(range(1, self.TASKS + 1))
        daily, late = self.remaining(days), self.remaining([self.TASKS])
        waiting = [*range(self.TASKS), 0]
        wait = self.mean_wait([self.TASKS])
        self.assertEqual(sum(waiting) / self.TASKS, wait)  # one task arrives per day, so L = W
        names = {
            "en": (
                "Remains, with a review every day",
                "Remains, with the review at the end",
                "Wait for review, in the second team",
            ),
            "pt": ("Falta, com revisão todo dia", "Falta, com revisão no fim", "Esperam revisão, na segunda equipe"),
        }
        for language in LANGUAGES:
            text = read(NOTES, "scrum", language)
            for name, values in zip(names[language], (daily, late, waiting), strict=True):
                self.assertIn(row(name, *map(str, values)), text, language)
            self.assertEqual(charts(text), [[daily, late]], language)
            self.assertIn("$W = 15 / 6 = " + number(wait, language).replace(",", "{,}") + "$", text, language)
            self.assertIn("$L = " + number(wait, language).replace(",", "{,}") + "$", text, language)

    def test_exercise(self) -> None:
        """With reviews on days 3 and 6, the mean wait falls from 2.5 days to 1."""
        self.assertEqual((self.mean_wait([6]), self.mean_wait([3, 6])), (2.5, 1))


class LanguagesTest(unittest.TestCase):
    def test_same_sections_and_numbers(self) -> None:
        """The English and the Portuguese versions have the same sections, with the same numbers in each one."""
        for folder, name in ((WORK, "README"), (WORK, "case-study"), (NOTES, "scrum")):
            english, portuguese = (sections(read(folder, name, language)) for language in LANGUAGES)
            self.assertEqual(len(english), len(portuguese), name)
            for one, other in zip(english, portuguese, strict=True):
                with self.subTest(document=name, section=one.partition("\n")[0]):
                    self.assertEqual(numbers(one), numbers(other))
                    self.assertEqual(one.count("\n|"), other.count("\n|"), "rows of the tables")

    def test_credits(self) -> None:
        """Both READMEs credit the same people, in the same order."""
        english, portuguese = (
            [line for line in sections(read(WORK, "README", language))[-2].splitlines() if line.startswith("- ")]
            for language in LANGUAGES
        )
        self.assertEqual(len(english), 4)
        self.assertEqual(english, portuguese)


class RunTest(unittest.TestCase):
    def test_readme_shows_the_output(self) -> None:
        """From end to end: what figures.py prints is the example of the README, in both languages."""
        command = [sys.executable, str(WORK / "figures.py")]
        output = subprocess.run(command, capture_output=True, check=True, text=True).stdout
        for language in LANGUAGES:
            self.assertIn("scrum-case-study run\n" + output + "```", read(WORK, "README", language), language)


if __name__ == "__main__":
    unittest.main()
