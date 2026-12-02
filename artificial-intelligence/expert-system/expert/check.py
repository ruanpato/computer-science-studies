"""Looks for what is suspicious in a knowledge base that can be read: rules that never fire, circles, repetition."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from expert.language import Fact, KnowledgeBase, Rule


@dataclass(frozen=True)
class Finding:
    """A remark about a line of the base. `serious` ones are about rules that cannot work."""

    line: int
    text: str
    serious: bool


def check(base: KnowledgeBase) -> list[Finding]:
    """Every finding, in the order of the lines."""
    findings = [
        *_dead_rules(base),
        *_repeated_rules(base),
        *_unused_questions(base),
        *_circles(base),
    ]
    return sorted(findings, key=lambda finding: (finding.line, finding.text))


def reachable_facts(base: KnowledgeBase) -> set[Fact]:
    """The facts that could be known if every question could have all its answers at once.

    A rule outside this set can never fire. The opposite is not always true: two conditions may need two
    different answers to the same question further down.
    """
    known = set(base.facts) | {
        Fact(q.attribute, value) for q in base.questions for value in q.values
    }
    waiting = list(base.rules)
    while True:
        ready = [rule for rule in waiting if known.issuperset(rule.conditions)]
        if not ready:
            return known
        waiting = [rule for rule in waiting if rule not in ready]
        known.update(fact for rule in ready for fact in rule.conclusions)


def _dead_rules(base: KnowledgeBase) -> Iterator[Finding]:
    reachable = reachable_facts(base)
    sources = set(base.by_conclusion) | set(base.facts)
    for rule in base.rules:
        missing = [fact for fact in rule.conditions if fact not in reachable]
        if missing:
            fact = missing[0]
            if fact in sources:
                why = f"'{fact}' needs rules that never fire either"
            else:
                why = f"nothing gives, asks or concludes '{fact}'"
            yield Finding(rule.line, f"rule {rule.name} never fires: {why}", serious=True)
        elif clash := _clash(rule, base, sources):
            text = f"rule {rule.name} never fires: one question cannot have the answers {clash}"
            yield Finding(rule.line, text, serious=True)


def _clash(rule: Rule, base: KnowledgeBase, sources: set[Fact]) -> str | None:
    """Two answers to one question that a rule needs at the same time, when only the answers give them."""
    for attribute in dict.fromkeys(fact.attribute for fact in rule.conditions):
        needed = [f for f in rule.conditions if f.attribute == attribute and f not in sources]
        if attribute in base.question_of and len(needed) > 1:
            return f"'{needed[0].value}' and '{needed[1].value}'"
    return None


def _repeated_rules(base: KnowledgeBase) -> Iterator[Finding]:
    for i, rule in enumerate(base.rules):
        if set(rule.conditions) & set(rule.conclusions):
            yield Finding(rule.line, f"rule {rule.name} concludes one of its own conditions", True)
        for other in base.rules[:i]:
            if set(rule.conclusions) != set(other.conclusions):
                continue
            mine, theirs = set(rule.conditions), set(other.conditions)
            if mine == theirs:
                text = f"rule {rule.name} says the same as rule {other.name} on line {other.line}"
            elif mine > theirs:
                text = (
                    f"rule {rule.name} adds nothing: rule {other.name} concludes the same from less"
                )
            elif mine < theirs:
                text = f"rule {rule.name} makes rule {other.name} on line {other.line} unnecessary"
            else:
                continue
            yield Finding(rule.line, text, serious=False)


def _unused_questions(base: KnowledgeBase) -> Iterator[Finding]:
    used = {fact.attribute for rule in base.rules for fact in rule.conditions}
    for question in base.questions:
        if question.attribute not in used and question.attribute != base.goal:
            text = f"no rule uses the answer to the question about '{question.attribute}'"
            yield Finding(question.line, text, serious=False)


def _circles(base: KnowledgeBase) -> Iterator[Finding]:
    """Groups of rules that depend on each other. Both strategies handle them, so they are only a remark."""
    for group in circles(base):
        names = ", ".join(rule.name for rule in group)
        yield Finding(group[0].line, f"these rules depend on each other: {names}", serious=False)


def circles(base: KnowledgeBase) -> list[list[Rule]]:
    """The strongly connected components of the rules with more than one rule, by Tarjan's algorithm."""
    feeds = {
        rule.name: [other for fact in rule.conditions for other in base.by_conclusion.get(fact, ())]
        for rule in base.rules
    }
    number: dict[str, int] = {}
    lowest: dict[str, int] = {}
    stack: list[Rule] = []
    groups: list[list[Rule]] = []

    def visit(rule: Rule) -> None:
        number[rule.name] = lowest[rule.name] = len(number)
        stack.append(rule)
        for other in feeds[rule.name]:
            if other.name not in number:
                visit(other)
                lowest[rule.name] = min(lowest[rule.name], lowest[other.name])
            elif other in stack:
                lowest[rule.name] = min(lowest[rule.name], number[other.name])
        if lowest[rule.name] == number[rule.name]:
            start = stack.index(rule)
            group = sorted(stack[start:], key=lambda r: r.line)
            del stack[start:]
            if len(group) > 1:
                groups.append(group)

    for rule in base.rules:
        if rule.name not in number:
            visit(rule)
    return sorted(groups, key=lambda group: group[0].line)
