"""PageRank: the importance of a page as the share of time that a random surfer spends on it."""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from markov.chain import Chain
from markov.stationary import total_variation

GRAPHS = Path(__file__).resolve().parents[1] / "graphs"


@dataclass(frozen=True)
class Graph:
    """Pages and links. Link number k goes from sources[k] to targets[k], both given as numbers of pages."""

    pages: tuple[str, ...]
    sources: np.ndarray
    targets: np.ndarray

    def __len__(self) -> int:
        return len(self.pages)

    @property
    def out_links(self) -> np.ndarray:
        return np.bincount(self.sources, minlength=len(self))

    @property
    def in_links(self) -> np.ndarray:
        return np.bincount(self.targets, minlength=len(self))

    def index(self, name: str) -> int:
        if name not in self.pages:
            raise ValueError(
                f"the graph has no page {name!r}; it has {', '.join(self.pages)}"
            )
        return self.pages.index(name)


def make_graph(links: Sequence[tuple[str, Sequence[str]]]) -> Graph:
    """A graph from each page and the pages it links to. A repeated link counts once, and a page that is only
    linked to becomes a page without links."""
    number: dict[str, int] = {}
    for page, _ in links:
        if page in number:
            raise ValueError(f"the page {page} appears twice")
        number[page] = len(number)
    for _, targets in links:
        for target in targets:
            number.setdefault(target, len(number))
    if not number:
        raise ValueError("the graph has no pages")
    pairs = [
        (number[page], number[target])
        for page, targets in links
        for target in dict.fromkeys(targets)
    ]
    table = np.array(pairs, dtype=int).reshape(-1, 2)
    return Graph(tuple(number), table[:, 0], table[:, 1])


def graph_names() -> list[str]:
    return sorted(path.stem for path in GRAPHS.glob("*.txt"))


def load_graph(name: str) -> Graph:
    """A graph of the folder graphs/ by its name, or a file with lines such as `home: shop club`."""
    path = GRAPHS / f"{name}.txt" if name in graph_names() else Path(name)
    if not path.is_file():
        raise ValueError(
            f"there is no graph {name!r}; use {', '.join(graph_names())} or a text file"
        )
    links = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        raise ValueError(f"{path} is not a text file in UTF-8") from None
    for place, line in enumerate(lines, 1):
        line = line.split("#")[0].strip()
        if line:
            page, colon, targets = line.partition(":")
            if not colon or len(page.split()) != 1:
                raise ValueError(
                    f"line {place} of {path} must be a page, a colon and the pages it links to"
                )
            links.append((page.strip(), targets.split()))
    return make_graph(links)


@dataclass(frozen=True)
class Ranking:
    scores: np.ndarray
    changes: list[
        float
    ]  # the total variation between each iteration and the one before
    converged: bool


def teleport_to(graph: Graph, pages: Sequence[str] = ()) -> np.ndarray:
    """Where the surfer lands after giving up on the links: any page, or only the given ones."""
    if not pages:
        return np.full(len(graph), 1 / len(graph))
    chosen = np.zeros(len(graph))
    chosen[[graph.index(page) for page in pages]] = 1.0
    return chosen / chosen.sum()


def check_damping(damping: float) -> None:
    if not 0 <= damping <= 1:
        raise ValueError(f"the damping factor must be between 0 and 1, not {damping:g}")


def pagerank(
    graph: Graph,
    damping: float = 0.85,
    teleport: np.ndarray | None = None,
    tolerance: float = 1e-12,
    limit: int = 1000,
) -> Ranking:
    """Power iteration over the links, without writing the matrix down.

    Each page gives its score to the pages it links to, in equal parts, and a page without links gives it to the
    teleport. The damping factor is the share that moves by links; the rest goes to the teleport too. One
    iteration costs one addition per link and per page.
    """
    check_damping(damping)
    jump = teleport_to(graph) if teleport is None else teleport
    out = graph.out_links
    dangling = out == 0
    share = 1 / out[graph.sources]
    scores = jump.copy()
    changes: list[float] = []
    for _ in range(limit):
        following = np.bincount(
            graph.targets, weights=scores[graph.sources] * share, minlength=len(graph)
        )
        following = damping * following
        following += (damping * scores[dangling].sum() + 1 - damping) * jump
        changes.append(total_variation(scores, following))
        scores = following
        if changes[-1] <= tolerance:
            return Ranking(scores, changes, True)
    return Ranking(scores, changes, False)


def surfer(
    graph: Graph, damping: float = 0.85, teleport: np.ndarray | None = None
) -> Chain:
    """The random surfer as a Markov chain with its whole matrix: PageRank is its stationary distribution."""
    check_damping(damping)
    jump = teleport_to(graph) if teleport is None else teleport
    links = np.zeros((len(graph), len(graph)))
    links[graph.sources, graph.targets] = 1.0
    out = links.sum(axis=1)
    links[out > 0] /= out[out > 0, None]
    links[out == 0] = jump
    return Chain(graph.pages, damping * links + (1 - damping) * jump)
