"""A fitted tree as indented text, as a Graphviz DOT file and as a Mermaid diagram."""

from collections.abc import Iterator, Sequence

from trees.tree import LEAF, DecisionTree

# One light fill per class, repeated after the eighth.
FILLS = (
    "#cde2fb",
    "#fbd9c9",
    "#c5eedd",
    "#f6e6b4",
    "#e3d7f7",
    "#d9dde3",
    "#f9d0e1",
    "#d6ecb9",
)


def number(value: float) -> str:
    return f"{value:.4g}"


def _answer(tree: DecisionTree, node: int, class_names: Sequence[str]) -> str:
    return class_names[int(tree.counts_[node].argmax())]


def _question(tree: DecisionTree, node: int, feature_names: Sequence[str]) -> str:
    return f"{feature_names[tree.feature_[node]]} <= {number(tree.threshold_[node])}?"


def _counts(tree: DecisionTree, node: int) -> str:
    return ", ".join(f"{int(c)}" for c in tree.counts_[node])


def _edges(tree: DecisionTree) -> Iterator[tuple[int, int, str]]:
    for node in range(tree.n_nodes):
        if tree.feature_[node] != LEAF:
            yield node, int(tree.left_[node]), "yes"
            yield node, int(tree.right_[node]), "no"


def text_lines(
    tree: DecisionTree, feature_names: Sequence[str], class_names: Sequence[str]
) -> list[str]:
    """One line per node: the question or the answer, the counts of the classes in their order and the impurity."""
    lines = [f"[samples of {', of '.join(class_names)}] {tree.criterion} of the node"]

    def draw(node: int, lead: str, below: str) -> None:
        leaf = tree.feature_[node] == LEAF
        what = (
            _answer(tree, node, class_names)
            if leaf
            else _question(tree, node, feature_names)
        )
        lines.append(
            f"{lead}{what}  [{_counts(tree, node)}] {tree.impurity_[node]:.3f}"
        )
        if not leaf:
            draw(tree.left_[node], below + "|-- yes: ", below + "|   ")
            draw(tree.right_[node], below + "`-- no: ", below + "    ")

    draw(0, "", "")
    return lines


def dot_lines(
    tree: DecisionTree, feature_names: Sequence[str], class_names: Sequence[str]
) -> list[str]:
    """A DOT graph, for `dot -Tsvg tree.dot -o tree.svg`. A leaf has the colour of its class."""

    def safe(text: str) -> str:
        return text.replace("\\", "\\\\").replace('"', '\\"')

    lines = [
        "digraph tree {",
        '    node [shape=box, style="filled,rounded", fillcolor="#ffffff", fontname="sans-serif"];',
        '    edge [fontname="sans-serif"];',
    ]
    for node in range(tree.n_nodes):
        detail = (
            f"{tree.criterion} {tree.impurity_[node]:.3f}\\n[{_counts(tree, node)}]"
        )
        if tree.feature_[node] == LEAF:
            answer = safe(_answer(tree, node, class_names))
            fill = FILLS[int(tree.counts_[node].argmax()) % len(FILLS)]
            lines.append(
                f'    n{node} [label="{answer}\\n{detail}", fillcolor="{fill}"];'
            )
        else:
            question = safe(_question(tree, node, feature_names))
            lines.append(f'    n{node} [label="{question}\\n{detail}"];')
    lines += [f'    n{a} -> n{b} [label="{word}"];' for a, b, word in _edges(tree)]
    return [*lines, "}"]


def mermaid_lines(
    tree: DecisionTree, feature_names: Sequence[str], class_names: Sequence[str]
) -> list[str]:
    """A Mermaid flowchart, which GitHub draws inside a fenced block."""

    def safe(text: str) -> str:
        return text.replace('"', "#quot;").replace("<", "#lt;")

    lines = ["flowchart TB"]
    for node in range(tree.n_nodes):
        counts = _counts(tree, node)
        if tree.feature_[node] == LEAF:
            answer = safe(_answer(tree, node, class_names))
            lines.append(f'    n{node}(["{answer}<br>{counts}"])')
        else:
            question = safe(_question(tree, node, feature_names))
            lines.append(f'    n{node}["{question}<br>{counts}"]')
    lines += [f"    n{a} -->|{word}| n{b}" for a, b, word in _edges(tree)]
    return lines


FORMATS = {"text": text_lines, "dot": dot_lines, "mermaid": mermaid_lines}
