"""The search that answers while the query is typed, without a terminal: keys go in one by one, and the screen
comes out as lines of text. keyboard.py connects it to a terminal, and the tests and the demo to a list of keys.

A key is a character, or the name of a special one, such as "backspace" or "up".
"""

from ptindex.query import EmptyQuery
from ptindex.terminal import Style

from headline_search.engine import Answer, Engine

PROMPT = "search> "
KEYS = "up, down: choose  tab: why  enter: end the word  ctrl-u: clear  ctrl-c: leave"
WIDE = 60  # columns: under it, a result is only its place and its headline
QUIT = frozenset({"ctrl-c", "ctrl-d", "escape"})


class Live:
    def __init__(self, engine: Engine, style: Style) -> None:
        self.engine, self.style = engine, style
        self.text = ""
        self.typing = True
        self.chosen = 0
        self.why = False
        self.answer: Answer | None = None

    def key(self, key: str) -> bool:
        """Take a key; False when it ends the session."""
        if key in QUIT:
            return False
        before = (self.text, self.typing)
        if key == "backspace":
            self.text, self.typing = self.text[:-1], True
        elif key == "ctrl-w":
            kept = self.text.rstrip().rpartition(" ")
            self.text, self.typing = kept[0] + kept[1], True
        elif key == "ctrl-u":
            self.text, self.typing = "", True
        elif key == "enter":
            self.typing = False
        elif key == "tab":
            self.why = not self.why
        elif key == "up":
            self.chosen = max(0, self.chosen - 1)
        elif key == "down":
            self.chosen += 1
        elif len(key) == 1 and key.isprintable():
            self.text, self.typing = self.text + key, True
        if (self.text, self.typing) != before:
            self.chosen = 0
            self.search()
        last = len(self.answer.results) - 1 if self.answer else 0
        self.chosen = max(0, min(self.chosen, last))
        return True

    def search(self) -> None:
        try:
            self.answer = self.engine.search(self.text, 50, self.typing)
        except EmptyQuery:
            self.answer = None

    def status(self) -> str:
        if not self.text.strip():
            return f"{len(self.engine.index):,} headlines; type to search"
        if not self.answer:
            return "no word to search yet: the ones typed so far are not indexed"
        count = self.answer.count
        line = f"{count:,} headline{'' if count == 1 else 's'}"
        if self.answer.completions:
            words = list(dict.fromkeys(self.answer.completions))
            more = f" and {len(words) - 4} more" if len(words) > 4 else ""
            line += f"; the last word so far: {', '.join(words[:4])}{more}"
        return line

    def cursor(self, width: int) -> int:
        """The column of the cursor, from 1, in the first line."""
        return min(len(PROMPT) + len(self.text), width - 1) + 1

    def screen(self, width: int = 100, height: int = 24) -> list[str]:
        """At most height lines of at most width columns, colours aside."""
        room = width - len(PROMPT) - 1
        query = self.text if len(self.text) <= room else self.text[-room:]
        lines = [
            self.style.bold(PROMPT) + query,
            self.style.dim(self.status()[:width]),
            "",
        ]
        if self.answer:
            results = self.results(width)
            space = max(1, height - 5)
            # The chosen result stays in sight: the lines before it go away first.
            start = next(
                (i for i, (place, _) in enumerate(results) if place == self.chosen), 0
            )
            end = len(results)
            for i, (place, _) in enumerate(results):
                if place > self.chosen:
                    end = i
                    break
            first = min(start, max(0, end - space))
            lines += [line for _, line in results[first : first + space]]
        if height >= 5:
            lines += [""] * (height - 1 - len(lines)) + [self.style.dim(KEYS[:width])]
        return lines[:height]

    def results(self, width: int) -> list[tuple[int, str]]:
        """The lines of the results, each with the place of the result it is about."""
        assert self.answer
        terms = self.answer.terms
        lines = []
        for place, result in enumerate(self.answer.results):
            headline = self.engine.headlines[result.doc]
            arrow = ">" if place == self.chosen else " "
            front = f"{arrow}{place + 1:>3}. "
            back = f"  +{len(result.similar)} similar" if result.similar else ""
            if width >= WIDE:
                front += f"{result.score:6.3f}  {headline.date}  "
            else:
                back = ""
            space = width - len(front) - len(back)
            shown = self.engine.marked(result.doc, terms, self.style, space)
            lines.append((place, front + shown + self.style.cyan(back)))
            if place == self.chosen and self.why:
                details = [
                    f"{part.term}: in {part.df} headlines, idf {part.idf:.2f}, "
                    f"{part.tf} time{'' if part.tf == 1 else 's'} here: {part.score:.3f}"
                    for part in self.engine.explain(self.answer.groups, result.doc)
                ]
                details.append(f"{headline.site}, {headline.key}")
                lines += [
                    (place, self.style.dim((" " * 14 + text)[:width]))
                    for text in details
                ]
                for doc in result.similar if width >= WIDE else ():
                    similar = self.engine.marked(doc, terms, self.style, width - 24)
                    lines.append((place, f"{'similar:':>22}  {similar}"))
        return lines
