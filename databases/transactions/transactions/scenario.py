"""Scenarios: text files that say, line by line, what happens to the database.

# any text                 shown as it is
set A=100 B='a text'       values that are on the disk from the start
buffer 2                   how many blocks fit in memory
locks off                  no two-phase locking
break write-ahead          do without a rule: write-ahead, force-at-commit or sync-at-checkpoint
T1 begin                   T1 and any other name that starts with T and goes on with digits
T1 read A
T1 write A = A - 10        a value, or an operation (+, -, *) on values; a key is what T1 saw in it
T1 delete A
T1 commit                  or T1 abort
flush log
write back A               the block of A goes to the disk now
checkpoint                 or, with other lines in between, checkpoint start and checkpoint end
crash                      and of what was on its way keep nothing, or: crash keeping log,
                           crash keeping half a record, crash keeping blocks
recover
show log                   or data, locks, history
expect A=90 B='a text'     stop with an error when the values are others
"""

import re
from collections.abc import Callable, Collection

from transactions.disk import Disk
from transactions.engine import RULES, Engine, EngineError
from transactions.records import Entry, Value, encode, read_entries
from transactions.recovery import Report, recover
from transactions.schedule import Schedule, precedence_graph, serial_order
from transactions.scheduler import Event, Scheduler, Step
from transactions.view import Painter, show_data, show_locks, show_log, show_record, show_value

VALUE = r"-?\d+|'[^']*'"
TERM = rf"{VALUE}|[A-Za-z_]\w*"
ASSIGNMENT = rf"([A-Za-z_]\w*)\s*=\s*({VALUE}|nothing)"


class ScenarioError(Exception):
    """A line that is not understood, or an expectation that is not met."""


def parse_value(text: str) -> Value:
    if text == "nothing":
        return None
    return text[1:-1] if text.startswith("'") else int(text)


def parse_assignments(text: str) -> dict[str, Value]:
    if not re.fullmatch(rf"(?:{ASSIGNMENT}\s*)+", text):
        raise ScenarioError(f"expected values such as A=100 B='a text', and found {text!r}")
    return {key: parse_value(value) for key, value in re.findall(ASSIGNMENT, text)}


def parse_expression(text: str) -> Callable[[dict[str, Value]], Value]:
    match = re.fullmatch(rf"({TERM})(?:\s*([-+*])\s*({TERM}))?", text)
    if match is None:
        raise ScenarioError(f"expected a value, or something like A - 10, and found {text!r}")
    first, operator, second = match.groups()

    def term(word: str, seen: dict[str, Value]) -> Value:
        if re.fullmatch(VALUE, word):
            return parse_value(word)
        if word not in seen:
            raise ScenarioError(f"the transaction did not read {word} before using it")
        return seen[word]

    def compute(seen: dict[str, Value]) -> Value:
        left = term(first, seen)
        if operator is None:
            return left
        right = term(second, seen)
        if not isinstance(left, int) or not isinstance(right, int):
            raise ScenarioError(f"{text} needs two numbers")
        return {"+": left + right, "-": left - right, "*": left * right}[operator]

    return compute


def parse_step(line: str) -> Step | None:
    """The step of a transaction in a line, or None when the line is something else."""
    match = re.fullmatch(r"(T\d+)\s+(\w+)\s*(.*)", line)
    if match is None:
        return None
    name, verb, rest = match.groups()
    if verb in ("begin", "commit", "abort") and not rest:
        return Step(verb[0], name, text=line)
    if verb in ("read", "delete") and re.fullmatch(r"[A-Za-z_]\w*", rest):
        return Step("r" if verb == "read" else "w", name, rest, text=line)
    if verb == "write" and (found := re.fullmatch(r"([A-Za-z_]\w*)\s*=\s*(.+)", rest)):
        return Step("w", name, found[1], parse_expression(found[2]), line)
    raise ScenarioError(
        f"a transaction can begin, read A, write A = 1, delete A, commit or abort: {line!r}"
    )


class Session:
    """A database that goes through the lines of a scenario, and says what happens."""

    def __init__(
        self,
        say: Callable[[str], None] = lambda text: None,
        paint: Painter | None = None,
        broken_rules: Collection[str] = (),
        observe: Callable[[Event], None] = lambda event: None,
    ) -> None:
        self.say = say
        self.observe = observe
        self.paint = paint or Painter(False)
        self.broken_rules = set(broken_rules)
        self.buffer_size = 4
        self.locking = True
        self.disk = Disk()
        self.engine: Engine | None = None  # None after a crash
        self.keys: list[str] = []
        self.answered: list[str] = []  # the commits that returned
        self.operations: list[str] = []  # what was done to the disk and not shown yet
        self.log_shown = 0  # the records before this position were shown
        self.report: Report | None = None
        self._open(Engine(self.disk, self.buffer_size, self.broken_rules))

    def _open(self, engine: Engine) -> None:
        self.disk = engine.disk
        self.disk.before = self._note_operation
        self.engine = engine
        self.scheduler = Scheduler(engine, self.locking, self._show_event)

    def _note_operation(self, operation: str) -> None:
        if operation != "append a record":
            self.operations.append(operation)

    def execute(self, line: str) -> None:
        line = line.strip()
        if not line:
            return
        if line.startswith("#"):
            self.say(self.paint(line.lstrip("# "), "bold"))
            return
        self.operations = []
        self.log_shown = self.disk.log_size
        step = parse_step(line)
        if step is not None:
            self._remember(step.key)
            self._running().run(step)
        else:
            self._command(line)
        if self.engine is not None and not line.startswith(("recover", "show", "expect")):
            self._show_effects()

    def _running(self) -> Scheduler:
        if self.engine is None:
            raise ScenarioError("the database crashed. It needs to recover first.")
        return self.scheduler

    def _remember(self, *keys: str) -> None:
        self.keys.extend(key for key in keys if key and key not in self.keys)

    # Commands

    def _command(self, line: str) -> None:
        commands: list[tuple[str, Callable[..., None]]] = [
            (r"set\s+(.+)", self._set),
            (r"buffer\s+(\d+)", self._buffer),
            (r"locks\s+(on|off)", self._locks),
            (r"break\s+([\w-]+)", self._break),
            (r"flush\s+log", self._flush),
            (r"write\s+back\s+(\w+)", self._write_back),
            (r"checkpoint(?:\s+(start|end))?", self._checkpoint),
            (r"crash(?:\s+keeping\s+(log|half a record|blocks))?", self._crash),
            (r"recover", self._recover),
            (r"show\s+(log|data|locks|history)", self._show),
            (r"expect\s+(.+)", self._expect),
        ]
        for pattern, command in commands:
            match = re.fullmatch(pattern, line)
            if match:
                if command in (self._flush, self._write_back, self._checkpoint):
                    self.say(line)
                command(*match.groups())
                return
        raise ScenarioError(f"this line is not understood: {line!r}")

    def _set(self, text: str) -> None:
        if self.disk.log_size > 0 or self._running().runners:
            raise ScenarioError("set goes before the first transaction")
        values = parse_assignments(text)
        self._remember(*values)
        engine = Engine(self.disk, self.buffer_size)
        for key, value in values.items():
            engine.change(key, value)
            engine.write_back(key)
        self.disk.sync_blocks()
        self._restart("set")
        self.operations = []
        self.say("on the disk: " + ", ".join(f"{k} = {show_value(v)}" for k, v in values.items()))

    def _restart(
        self, what: str, buffer_size: int = 0, locking: bool | None = None, rule: str = ""
    ) -> None:
        """Opens the database again with something different. Nothing changes after an error."""
        if self._running().runners or self.disk.log_size > 0:
            raise ScenarioError(f"{what} goes before the first transaction")
        size = buffer_size or self.buffer_size
        rules = self.broken_rules | ({rule} if rule else set())
        engine = Engine(self.disk, size, rules)
        self.buffer_size, self.broken_rules = size, rules
        self.locking = self.locking if locking is None else locking
        self._open(engine)

    def _buffer(self, size: str) -> None:
        if int(size) == 0:
            raise ScenarioError("the memory needs room for at least one block")
        self._restart("buffer", buffer_size=int(size))
        self.say(f"the memory has room for {size} blocks")

    def _locks(self, word: str) -> None:
        self._restart("locks", locking=word == "on")
        self.say(f"two-phase locking is {word}")

    def _break(self, rule: str) -> None:
        if rule not in RULES:
            raise ScenarioError(f"the rules are {', '.join(RULES)}, and not {rule}")
        self._restart("break", rule=rule)
        self.say(self.paint(f"the engine does not follow the rule {rule}", "red"))

    def _flush(self) -> None:
        self._running().engine.disk.flush_log()

    def _write_back(self, key: str) -> None:
        self._running().engine.write_back(key)
        if not self.operations:
            self.say(f"    {key} has no change to write")

    def _checkpoint(self, part: str | None) -> None:
        engine = self._running().engine
        if part != "end":
            engine.start_checkpoint()
        if part != "start":
            engine.end_checkpoint()

    def _crash(self, kept: str | None = None) -> None:
        self._running()
        size = len(self.disk.moving_log)
        lost = [
            entry for entry in read_entries(self.disk.log, 0) if entry.end > len(self.disk.safe_log)
        ]
        log_bytes = 0
        if kept == "log":
            log_bytes = size
        elif kept == "half a record" and lost:
            log_bytes = size - len(encode(lost[-1].record)) // 2
        blocks = list(self.disk.moving_blocks) if kept == "blocks" else []
        self.disk = self.disk.crash(log_bytes, blocks)
        self.engine = None
        self.say(
            self.paint("CRASH", "red")
            + f": the memory is gone, and so are {size - log_bytes} bytes of the log"
            + (f"; blocks that arrived: {', '.join(blocks)}" if blocks else "")
        )

    def _recover(self) -> None:
        if self.engine is not None:
            raise ScenarioError("there was no crash to recover from")
        lines: list[str] = []

        def watch(phase: str, entry: Entry) -> None:
            lines.append(f"  {phase}  {entry.position:>5}  {show_record(entry.record)}")

        engine, report = recover(self.disk, self.buffer_size, self.broken_rules, watch)
        self.report = report
        self.say(
            f"recovery: read {len(report.entries)} records, from position {report.read_from}"
            + (f", and cut {report.cut_bytes} bytes of a broken one" if report.cut_bytes else "")
        )
        self.say(f"  committed: {', '.join(report.winners) or 'nobody'}")
        self.say(f"  unfinished: {', '.join(report.losers) or 'nobody'}")
        for text in lines:
            self.say(self.paint(text, "cyan" if text.startswith("  redo") else "yellow"))
        self.say(
            f"  changes repeated: {report.repeated}, undone: {report.undone}. A checkpoint ends it."
        )
        self._open(engine)

    def _show(self, what: str) -> None:
        engine = self._running().engine
        if what == "log":
            text = show_log(engine, self.paint)
        elif what == "data":
            text = show_data(engine, sorted(self.keys), self.paint)
        elif what == "locks":
            text = "locks: " + show_locks(self.scheduler.locks)
        else:
            text = show_history(self.scheduler.history)
        for part in text.split("\n"):
            self.say("  " + part)

    def values(self) -> dict[str, Value]:
        """What is in each key now, without a transaction."""
        engine = self._running().engine
        return {key: engine.peek(key) for key in sorted(self.keys)}

    def _expect(self, text: str) -> None:
        expected = parse_assignments(text)
        self._remember(*expected)
        found = self.values()
        for key, value in expected.items():
            if found[key] != value:
                raise ScenarioError(
                    f"expected {key} = {show_value(value)}, and it is {show_value(found[key])}"
                )
        self.say(self.paint("as expected: ", "green") + text)

    # What each step did

    def _show_event(self, event: Event) -> None:
        name, step = event.transaction, event.step
        self.observe(event)
        if event.kind == "done" and step is not None:
            if step.kind == "c":
                self.answered.append(name)
            value = f"  -> {show_value(event.value)}" if step.key else ""
            self.say(f"{step.text}{value}")
            self._show_effects()
        elif event.kind == "waits" and step is not None:
            others = " and ".join(event.others)
            self.say(self.paint(f"{step.text}  ... waits for {others}", "yellow"))
        elif event.kind == "later" and step is not None:
            self.say(self.paint(f"{step.text}  ... later, {name} is waiting", "grey"))
        elif event.kind == "dropped" and step is not None:
            self.say(self.paint(f"{step.text}  ... dropped, {name} was aborted", "grey"))
        elif event.kind == "deadlock":
            circle = " -> ".join((*event.others, event.others[0]))
            self.say(self.paint(f"DEADLOCK: {circle}. The youngest, {name}, is aborted.", "red"))
        elif event.kind == "victim":
            self.say(f"{name} abort")
            self._show_effects()

    def _show_effects(self) -> None:
        """Shows what the last step added to the log and did to the disk."""
        for entry in read_entries(self.disk.log, self.log_shown):
            text = f"    log {entry.position:>5}  {show_record(entry.record)}"
            self.say(self.paint(text, "cyan"))
        if self.operations:
            self.say(self.paint(f"    disk: {', '.join(self.operations)}", "grey"))
        self.log_shown = self.disk.log_size
        self.operations = []


def show_history(history: Schedule, title: str = "what was done") -> str:
    """The schedule that happened, and the serial order that it is like."""
    if not history:
        return "nothing was done yet"
    lines = [f"{title}: " + " ".join(map(str, history))]
    graph = precedence_graph(history)
    edges = [f"{first} -> {second}" for first, others in graph.items() for second in others]
    lines.append("conflicts: " + (", ".join(edges) or "none"))
    order = serial_order(history)
    lines.append(
        "not conflict-serialisable: no serial order has these conflicts"
        if order is None
        else "conflict-serialisable, as if one after the other: " + ", ".join(order)
    )
    return "\n".join(lines)


def run_scenario(
    lines: Collection[str],
    say: Callable[[str], None] = lambda text: None,
    paint: Painter | None = None,
) -> Session:
    """Runs a whole scenario. An error says in which line it was."""
    session = Session(say, paint)
    for number, line in enumerate(lines, 1):
        try:
            session.execute(line)
        except (ScenarioError, EngineError) as error:
            raise ScenarioError(f"line {number}: {error}") from error
    return session
