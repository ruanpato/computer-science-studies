"""Answers about the reasoning: how a fact became known, why a question is asked, why a goal was not reached."""

from __future__ import annotations

from collections.abc import Sequence

from expert.inference import Frame, Memory
from expert.language import Fact, KnowledgeBase, Rule

INDENT = "  "


def how(fact: Fact, memory: Memory) -> list[str]:
    """The reasoning behind a known fact, down to what was given or answered.

    A fact that was already explained above is only mentioned.
    """
    if fact not in memory:
        return [f"{fact}: not known"]
    lines: list[str] = []
    explained: set[Fact] = set()

    def explain(fact: Fact, depth: int) -> None:
        source = memory[fact].source
        pad = INDENT * depth
        if isinstance(source, str):
            lines.append(f"{pad}{fact}: {source}")
        elif fact in explained:
            lines.append(f"{pad}{fact}: explained above, by rule {source.name}")
        else:
            explained.add(fact)
            lines.append(f"{pad}{fact}: by rule {source.name}, because")
            if source.because:
                lines.append(f"{pad}{INDENT}({source.because})")
            for condition in source.conditions:
                explain(condition, depth + 1)

    explain(fact, 0)
    return lines


def rules_behind(fact: Fact, memory: Memory) -> list[Rule]:
    """The rules used to reach a known fact, each once, the last ones to fire first."""
    found: dict[str, Rule] = {}
    pending = [fact]
    while pending:
        source = memory[pending.pop(0)].source
        if isinstance(source, Rule) and source.name not in found:
            found[source.name] = source
            pending.extend(source.conditions)
    return list(found.values())


def why(reasoning: Sequence[Frame], level: int = 0) -> list[str]:
    """What an answer is needed for. Level 0 is the rule being tried; each further level, the rule above it."""
    if not reasoning:
        return ["No rule needs it: the question is about the goal itself."]
    if level >= len(reasoning):
        return [f"That is the goal: to find out whether {reasoning[0].goal}."]
    frame = reasoning[-1 - level]
    lines = [f"To find out whether {frame.goal}, I am trying rule {frame.rule.name}:"]
    for i, condition in enumerate(frame.rule.conditions):
        if i < frame.condition:
            note = "known already"
        elif i > frame.condition:
            note = "to be checked later"
        else:
            note = "what I am asking about" if level == 0 else "what I am trying to establish"
        lines.append(f"{INDENT}{'if' if i == 0 else 'and'} {condition} ({note})")
    conclusions = " and ".join(map(str, frame.rule.conclusions))
    lines.append(f"{INDENT}then {conclusions}")
    if frame.rule.because:
        lines.append(f"{INDENT}({frame.rule.because})")
    return lines


def why_not(fact: Fact, base: KnowledgeBase, memory: Memory) -> list[str]:
    """What keeps a goal from being established: the conditions of its rules that are not known."""
    if fact in memory:
        return [f"{fact} is known; ask how."]
    lines: list[str] = []
    seen: set[Fact] = set()

    def explain(fact: Fact, depth: int) -> None:
        pad = INDENT * depth
        rules = base.by_conclusion.get(fact, ())
        if not rules:
            lines.append(f"{pad}{fact}: {_missing(fact, base, memory)}")
            return
        if fact in seen:
            lines.append(f"{pad}{fact}: see above")
            return
        seen.add(fact)
        number = "one rule concludes" if len(rules) == 1 else f"{len(rules)} rules conclude"
        lines.append(f"{pad}{fact}: not established; {number} it")
        for rule in rules:
            known = sum(condition in memory for condition in rule.conditions)
            lines.append(
                f"{pad}{INDENT}rule {rule.name}: {known} of {len(rule.conditions)} conditions known"
            )
            for condition in rule.conditions:
                if condition not in memory:
                    explain(condition, depth + 2)

    explain(fact, 0)
    return lines


def _missing(fact: Fact, base: KnowledgeBase, memory: Memory) -> str:
    """Why a fact that no rule concludes is not known."""
    if fact.attribute not in base.question_of:
        return "no rule concludes it and no question asks for it"
    others = [known.value for known in memory if known.attribute == fact.attribute]
    if others:
        return f"the answer was {', '.join(others)}"
    return "not answered, or answered with unknown"
