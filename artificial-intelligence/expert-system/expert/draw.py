"""Drawings of the rules and of one line of reasoning, as Mermaid or Graphviz text."""

from __future__ import annotations

from collections.abc import Iterable

from expert.explain import rules_behind
from expert.inference import Memory
from expert.language import Fact, KnowledgeBase, Rule

FORMATS = ("mermaid", "dot")


def draw_base(base: KnowledgeBase, form: str) -> str:
    """Every rule, with arrows from its conditions to the rule and from the rule to its conclusions."""
    askable = {Fact(q.attribute, value) for q in base.questions for value in q.values}
    return _draw(base.rules, askable | set(base.facts), form)


def draw_reasoning(fact: Fact, memory: Memory, form: str) -> str:
    """The rules used to reach a known fact."""
    rules = rules_behind(fact, memory)
    start = {known for known, reason in memory.items() if isinstance(reason.source, str)}
    return _draw(rules, start, form, only=fact, memory=memory)


def _draw(
    rules: Iterable[Rule],
    start: set[Fact],
    form: str,
    only: Fact | None = None,
    memory: Memory | None = None,
) -> str:
    facts: dict[Fact, str] = {}
    nodes, edges = [], []

    def node(fact: Fact) -> str:
        if fact not in facts:
            facts[fact] = f"f{len(facts) + 1}"
            nodes.append((facts[fact], str(fact), "start" if fact in start else "fact"))
        return facts[fact]

    if only is not None:
        node(only)
    for i, rule in enumerate(rules, start=1):
        name = f"r{i}"
        nodes.append((name, rule.name, "rule"))
        edges += [(node(fact), name) for fact in rule.conditions]
        for fact in rule.conclusions:
            if memory is None or memory[fact].source == rule:
                edges.append((name, node(fact)))
    return (_mermaid if form == "mermaid" else _dot)(nodes, edges)


def _mermaid(nodes: list[tuple[str, str, str]], edges: list[tuple[str, str]]) -> str:
    shapes = {"start": '(["{}"])', "fact": '["{}"]', "rule": '{{{{"{}"}}}}'}
    lines = ["flowchart LR"]
    lines += [f"    {name}{shapes[kind].format(text)}" for name, text, kind in nodes]
    lines += [f"    {a} --> {b}" for a, b in edges]
    return "\n".join(lines)


def _dot(nodes: list[tuple[str, str, str]], edges: list[tuple[str, str]]) -> str:
    shapes = {"start": "ellipse", "fact": "box", "rule": "hexagon"}
    lines = ["digraph reasoning {", "    rankdir=LR;"]
    lines += [f'    {name} [label="{text}", shape={shapes[kind]}];' for name, text, kind in nodes]
    lines += [f"    {a} -> {b};" for a, b in edges]
    return "\n".join([*lines, "}"])
