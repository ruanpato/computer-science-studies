"""Forward and backward chaining over the rules of a knowledge base.

Both keep what they learn in a dictionary from each known fact to the reason it is known. A reason points to
facts that were known before, so following the reasons from a conclusion always ends in facts that were given
or answered: that is what explain.py prints as the answer to 'how'.

A fact is either known or not known. There is no negation, and what is not known is not false, so a rule never
stops being applicable and the facts that follow from a case do not depend on the order of the rules. This is
why the two strategies agree on every goal.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field

from expert.language import UNKNOWN, Case, Fact, KnowledgeBase, Question, Rule


@dataclass(frozen=True)
class Reason:
    """Why a fact is known: a rule, or 'given' by the base or the case, or 'answered' to a question."""

    source: Rule | str


Memory = dict[Fact, Reason]


def initial_memory(base: KnowledgeBase, case: Case | None = None, answers: bool = True) -> Memory:
    """The facts known at the start. Without `answers`, those that a question would ask for are left to it."""
    memory: Memory = {fact: Reason("given") for fact in base.facts}
    for fact in case.facts if case else ():
        if fact.attribute not in base.question_of:
            memory.setdefault(fact, Reason("given"))
        elif answers:
            memory.setdefault(fact, Reason("answered"))
    return memory


@dataclass(frozen=True)
class Firing:
    """A rule that fired in a pass of forward chaining, and the facts that were new."""

    number: int
    rule: Rule
    new: tuple[Fact, ...]


@dataclass
class ForwardResult:
    """What forward chaining derived, how, and the work it took."""

    memory: Memory
    firings: list[Firing]
    passes: int
    conditions_checked: int


def forward(
    base: KnowledgeBase, case: Case | None = None, memory: Memory | None = None
) -> ForwardResult:
    """Fires every rule whose conditions are all known, until a pass over the rules fires none.

    It starts from the facts of a case, or goes on from a memory, which it does not change.

    Each rule fires once. The rules are tried in the order of the file, and a fact is known as soon as the rule
    that concludes it fires. Every pass but the last fires a rule, so there are at most len(rules) + 1 passes.
    """
    memory = dict(initial_memory(base, case) if memory is None else memory)
    waiting, firings = list(base.rules), []
    passes = checked = 0
    while True:
        passes += 1
        still_waiting = []
        for rule in waiting:
            applies = True
            for condition in rule.conditions:
                checked += 1
                if condition not in memory:
                    applies = False
                    break
            if not applies:
                still_waiting.append(rule)
                continue
            new = tuple(fact for fact in rule.conclusions if fact not in memory)
            memory.update((fact, Reason(rule)) for fact in new)
            firings.append(Firing(passes, rule, new))
        if len(still_waiting) == len(waiting):
            return ForwardResult(memory, firings, passes, checked)
        waiting = still_waiting


@dataclass(frozen=True)
class Frame:
    """One level of the reasoning of backward chaining: a goal, and the condition of a rule being tried for it."""

    goal: Fact
    rule: Rule
    condition: int


# Answers a question with one of its values, or None for 'unknown'. It receives the reasoning that led to the
# question, from the goal of the consultation to the rule that needs the answer.
Ask = Callable[[Question, Sequence[Frame]], str | None]


@dataclass(frozen=True)
class Event:
    """One step of backward chaining, for the trace."""

    depth: int
    kind: str  # goal, known, rule, proved, failed, loop, seen, asked, again
    text: str


@dataclass
class Backward:
    """Backward chaining: proves goals, and asks for what no rule can establish.

    To prove a goal it tries the rules that conclude it, in order, and proves the conditions of each in turn,
    with the same procedure. When no rule works it asks the question about the attribute, if there is one, once.

    Rules may depend on each other in a circle. A goal that comes up while it is already being proved fails at
    that point, because a proof that needs its own conclusion proves nothing. Failures found after such a cut may
    be wrong: they may have been waiting for the goal that was cut. So they count only for the current pass over
    the goal, and the goal is tried again until a pass cuts nothing or learns nothing new. At that point every
    failure is final. There are at most as many passes as facts in the base, plus one.
    """

    base: KnowledgeBase
    ask: Ask = lambda question, reasoning: None
    memory: Memory = field(default_factory=dict)
    asked: dict[str, str | None] = field(default_factory=dict)  # the questions asked, in order
    events: list[Event] = field(default_factory=list)
    rules_tried: int = 0

    def __post_init__(self) -> None:
        self.memory = {**initial_memory(self.base), **self.memory}
        self._failed: set[Fact] = set()  # for good
        self._failed_now: set[Fact] = set()  # in this pass
        self._proving: list[Fact] = []
        self._reasoning: list[Frame] = []
        self._looped = False

    def prove(self, goal: Fact) -> bool:
        """Whether a goal follows from the base and the answers."""
        while True:
            known = len(self.memory)
            self._failed_now, self._looped = set(), False
            if self._search(goal):
                return True
            if not self._looped or len(self.memory) == known:
                self._failed |= self._failed_now
                return False
            self._note("again", f"a circle was cut and new facts were learned: {goal} again")

    def find(self, attribute: str, every: bool = False) -> list[Fact]:
        """The first value of an attribute that can be established, or all of them."""
        found = []
        for goal in self.base.candidates(attribute):
            if self.prove(goal):
                found.append(goal)
                if not every:
                    break
        return found

    def _note(self, kind: str, text: str) -> None:
        self.events.append(Event(len(self._proving), kind, text))

    def _search(self, goal: Fact) -> bool:
        if goal in self.memory:
            self._note("known", f"{goal}: known")
            return True
        if goal in self._proving:
            self._looped = True
            self._note("loop", f"{goal}: already being proved, so this way is a circle")
            return False
        if goal in self._failed or goal in self._failed_now:
            self._note("seen", f"{goal}: already tried without success")
            return False
        self._note("goal", f"{goal}?")
        self._proving.append(goal)
        # The answer to a question asked while trying the rules may have made the goal known.
        proved = self._by_rules(goal) or goal in self.memory or self._by_question(goal)
        self._proving.pop()
        if proved:
            self._note("proved", f"{goal}: yes")
        else:
            self._failed_now.add(goal)
            self._note("failed", f"{goal}: not established")
        return proved

    def _by_rules(self, goal: Fact) -> bool:
        for rule in self.base.by_conclusion.get(goal, ()):
            self.rules_tried += 1
            self._note("rule", f"rule {rule.name}")
            if all(self._condition(goal, rule, i) for i in range(len(rule.conditions))):
                for fact in rule.conclusions:
                    self.memory.setdefault(fact, Reason(rule))
                return True
        return False

    def _condition(self, goal: Fact, rule: Rule, index: int) -> bool:
        self._reasoning.append(Frame(goal, rule, index))
        proved = self._search(rule.conditions[index])
        self._reasoning.pop()
        return proved

    def _by_question(self, goal: Fact) -> bool:
        question = self.base.question_of.get(goal.attribute)
        if question is None or question.attribute in self.asked:
            return False
        value = self.ask(question, tuple(self._reasoning))
        self.asked[question.attribute] = value
        self._note("asked", f"{question.text} {'unknown' if value is None else value}")
        if value is not None:
            self.memory.setdefault(Fact(question.attribute, value), Reason("answered"))
        return goal in self.memory


def backward(base: KnowledgeBase, case: Case) -> Backward:
    """Backward chaining whose questions are answered by a case."""
    return Backward(
        base,
        ask=lambda question, reasoning: case.answer(question.attribute),
        memory=initial_memory(base, case, answers=False),
    )


def unmet(case: Case, result: ForwardResult) -> list[Fact]:
    """The expectations of a case that forward chaining did not meet."""
    known = {fact.attribute for fact in result.memory}
    return [
        fact
        for fact in case.expected
        if (fact.attribute in known if fact.value == UNKNOWN else fact not in result.memory)
    ]


def goals_of(base: KnowledgeBase) -> Iterable[Fact]:
    """Every fact that the base mentions or that a question can answer, once."""
    answers = (Fact(q.attribute, value) for q in base.questions for value in q.values)
    return dict.fromkeys((*base.mentioned(), *answers))
