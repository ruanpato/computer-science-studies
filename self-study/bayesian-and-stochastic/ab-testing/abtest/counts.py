"""What was seen of each variant, and the invented cases."""

from dataclasses import dataclass

from beta_binomial.beta import Beta, update

UNIFORM = Beta(1, 1)


@dataclass(frozen=True)
class Counts:
    """`yes` of the `shown` people who saw the variant did what it asks for."""

    yes: int
    shown: int

    def __post_init__(self) -> None:
        if self.shown < 1 or not 0 <= self.yes <= self.shown:
            raise ValueError(
                f"a variant needs 1 or more people and from 0 to all of them saying yes, not {self.yes}/{self.shown}"
            )

    @property
    def rate(self) -> float:
        return self.yes / self.shown

    def posterior(self, prior: Beta = UNIFORM) -> Beta:
        """Beta(a + yes, b + shown - yes)."""
        return update(prior, self.yes, self.shown)

    def __str__(self) -> str:
        return f"{self.yes}/{self.shown}"


def read_counts(text: str) -> Counts:
    """Counts from a text such as 24/200."""
    yes, slash, shown = text.partition("/")
    try:
        if not slash:
            raise ValueError
        numbers = int(yes), int(shown)
    except ValueError:
        raise ValueError(
            f"write the counts as yes/shown, such as 24/200, not {text!r}"
        ) from None
    return Counts(*numbers)


@dataclass(frozen=True)
class Case:
    """A question of Vila Sossego, with its two variants and what was counted."""

    name: str
    question: str
    texts: tuple[str, str]
    counts: tuple[Counts, Counts]


CASES = {
    case.name: case
    for case in (
        Case(
            "ferry",
            "which sign at the pier fills the ferry of Captain Nestor?",
            ("Ferry, 2 coins", "Ferry, 2 coins. The capybara steers"),
            (Counts(24, 200), Counts(36, 200)),
        ),
        Case(
            "soup",
            "which name sells more of the same soup?",
            ("Soup of the day", "Soup of yesterday, improved"),
            (Counts(100, 1000), Counts(103, 1000)),
        ),
        Case(
            "bell",
            "which bell makes the goat Jurema come home?",
            ("the small bell", "the sound of a hat being put down"),
            (Counts(1, 8), Counts(5, 9)),
        ),
        Case(
            "choir",
            "which poster brings people to the choir of the geese?",
            ("Concert tonight", "Concert tonight. Doors lock at eight"),
            (Counts(90, 1000), Counts(54, 1000)),
        ),
    )
}
