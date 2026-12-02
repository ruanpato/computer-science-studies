"""Runs transactions at the same time, one step of one of them at a time, with strict two-phase locking.

The caller gives the order of the steps. A transaction that has to wait for a lock keeps its next
steps for later, and goes through them as soon as it has the lock. A lock is kept until the end of
the transaction, so nobody sees a change that may still be undone.
"""

from collections.abc import Callable
from dataclasses import dataclass, field

from transactions.engine import Engine, EngineError
from transactions.locks import LockManager, Mode, Request, find_cycle
from transactions.records import Value
from transactions.schedule import Operation, Schedule

# Computes the value to write from what the transaction has read.
Compute = Callable[[dict[str, Value]], Value]


@dataclass(frozen=True)
class Step:
    """kind is b for begin, r, w, c or a."""

    kind: str
    transaction: str
    key: str = ""
    compute: Compute = lambda seen: None
    text: str = ""  # how it was written, to show it


@dataclass(frozen=True)
class Event:
    """Something that happened, for who shows or tests it."""

    kind: str  # done, waits, later, deadlock, victim or dropped
    transaction: str
    step: Step | None = None
    value: Value = None
    others: tuple[str, ...] = ()  # who it waits for, or the cycle of a deadlock


@dataclass
class Runner:
    """What a transaction that began is doing."""

    number: int  # the order in which they began: the larger, the younger
    seen: dict[str, Value] = field(default_factory=dict)
    waiting: Step | None = None
    later: list[Step] = field(default_factory=list)


class Scheduler:
    def __init__(
        self, engine: Engine, locking: bool = True, watch: Callable[[Event], None] = lambda e: None
    ) -> None:
        self.engine = engine
        self.locking = locking
        self.watch = watch
        self.locks = LockManager()
        self.runners: dict[str, Runner] = {}
        self.victims: set[str] = set()  # whose next steps are dropped
        self.history: Schedule = []  # what was really done, in order
        self.begun = 0

    def run(self, step: Step) -> None:
        """Does a step, or leaves it for when its transaction has the lock."""
        name = step.transaction
        if step.kind == "b":
            self.victims.discard(name)
            self.engine.begin(name)
            self.begun += 1
            self.runners[name] = Runner(self.begun)
            self.watch(Event("done", name, step))
            return
        if name in self.victims:
            self.watch(Event("dropped", name, step))
            return
        if name not in self.runners:
            raise EngineError(f"{name} did not begin, or already ended")
        if self.runners[name].waiting is not None and step.kind != "a":
            self.runners[name].later.append(step)
            self.watch(Event("later", name, step))
            return
        self._try(step)

    def _try(self, step: Step) -> None:
        runner = self.runners[step.transaction]
        if self.locking and step.key:
            mode = Mode.SHARED if step.kind == "r" else Mode.EXCLUSIVE
            if not self.locks.acquire(step.transaction, step.key, mode):
                runner.waiting = step
                blockers = tuple(self.locks.waits_for()[step.transaction])
                self.watch(Event("waits", step.transaction, step, others=blockers))
                self._break_deadlocks()
                return
        self._do(step)

    def _do(self, step: Step) -> None:
        name, value = step.transaction, None
        runner = self.runners[name]
        if step.kind == "r":
            value = runner.seen[step.key] = self.engine.read(name, step.key)
        elif step.kind == "w":
            value = runner.seen[step.key] = step.compute(runner.seen)
            self.engine.write(name, step.key, value)
        elif step.kind == "c":
            self.engine.commit(name)
        else:
            self.engine.abort(name)
        self.history.append(Operation(step.kind, name, step.key))
        event = Event("done", name, step, value)
        if step.kind in "ca":
            self._end(event)
        else:
            self.watch(event)

    def _end(self, event: Event) -> None:
        """Gives up the locks of a transaction that ended, and lets the others go on."""
        del self.runners[event.transaction]
        served = self.locks.release_all(event.transaction)
        self.watch(event)
        self._go_on(served)

    def _go_on(self, served: list[Request]) -> None:
        for request in served:
            runner = self.runners[request.transaction]
            step, runner.waiting = runner.waiting, None
            assert step is not None  # it was waiting for this lock
            self._do(step)
            while request.transaction in self.runners and runner.waiting is None and runner.later:
                self._try(runner.later.pop(0))

    def _break_deadlocks(self) -> None:
        """Aborts the youngest transaction of each cycle: it has lost the least work."""
        while (cycle := find_cycle(self.locks.waits_for())) is not None:
            victim = max(cycle, key=lambda name: self.runners[name].number)
            self.watch(Event("deadlock", victim, others=tuple(cycle)))
            self.victims.add(victim)
            self.engine.abort(victim)
            self.history.append(Operation("a", victim))
            self._end(Event("victim", victim))
