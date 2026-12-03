"""What the tests share: a folder with a few files, and a way to run a shell in it and look at all it did."""

import os
import re
import signal
import subprocess
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

CONCH = str(Path(__file__).resolve().parent.parent / "build" / "conch-checked")
SH = "/bin/sh"
# Long enough for a slow machine. No test waits for this time to pass: it is when a test gives up.
PATIENCE = 120

SOUP = "beans\nants\nwater\na pinch of salt\n"


def fill(folder: Path) -> None:
    """Writes the files that the command lines of the tests use."""
    (folder / "soup.txt").write_text(SOUP)
    (folder / "plain.txt").write_text("not a program\n")
    (folder / "kitchen").mkdir()
    (folder / "kitchen" / "spoon.txt").write_text("one spoon, bent\n")
    script = folder / "odd-script"
    script.write_text("#!/no/such/interpreter\n")
    script.chmod(0o755)


def clean_environment(**more: str) -> dict[str, str]:
    return {"PATH": os.environ["PATH"], "HOME": "/", "LC_ALL": "C", **more}


class Result:
    """What a shell printed, its status, and the files that it left in its folder."""

    def __init__(self, status: int, output: str, errors: str, files: dict[str, str]) -> None:
        self.status, self.output, self.errors, self.files = status, output, errors, files

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Result) and vars(self) == vars(other)

    def __str__(self) -> str:
        files = "".join(f"  {name}: {content!r}\n" for name, content in sorted(self.files.items()))
        return f"status {self.status}\noutput:\n{self.output}errors:\n{self.errors}files:\n{files}"


def read_files(folder: Path) -> dict[str, str]:
    return {
        str(path.relative_to(folder)): path.read_text(errors="replace") if path.is_file() else "(folder)"
        for path in folder.rglob("*")
    }


def run(shell: str, lines: str, how: str = "argument", environment: dict[str, str] | None = None) -> Result:
    """Runs the lines in a new folder, given as an "argument" (-c), a "file" or the standard "input".

    The shell starts in a group of its own, and whatever is left of the group at the end is killed.
    """
    with tempfile.TemporaryDirectory() as name:
        # Both shells get a folder with the same name, as it may show up in what they print.
        root = Path(name)
        folder = root / "pantry"
        folder.mkdir()
        fill(folder)
        script = root / "script"
        script.write_text(lines)
        command = {"argument": [shell, "-c", lines], "file": [shell, str(script)], "input": [shell]}[how]
        with open(script if how == "input" else os.devnull) as standard_input:
            process = subprocess.Popen(
                command,
                cwd=folder,
                env=environment if environment is not None else clean_environment(),
                stdin=standard_input,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                start_new_session=True,
            )
            try:
                output, errors = process.communicate(timeout=PATIENCE)
            except subprocess.TimeoutExpired:
                raise AssertionError(f"{shell} is still running after {PATIENCE} s:\n{lines}") from None
            finally:
                kill_group(process.pid)
        files = read_files(folder)
        return Result(
            process.returncode,
            output.decode(errors="replace").replace(name, "ROOT"),
            without_name(errors.decode(errors="replace").replace(name, "ROOT")),
            {file: without_name(content.replace(name, "ROOT")) for file, content in files.items()},
        )


def children(pid: int) -> dict[int, str]:
    """The state of each child of a process, as /proc/PID/stat says: S sleeping, R running, T stopped, Z zombie."""
    states = {}
    for path in Path("/proc").glob("[0-9]*/stat"):
        try:
            fields = path.read_text().rpartition(")")[2].split()
        except (FileNotFoundError, ProcessLookupError):
            continue  # it ended meanwhile
        if int(fields[1]) == pid:
            states[int(path.parent.name)] = fields[0]
    return states


def wait_until(condition: Callable[[], bool]) -> None:
    """Looks again and again, and gives up after the time of PATIENCE."""
    deadline = time.monotonic() + PATIENCE
    while not condition():
        if time.monotonic() > deadline:
            raise AssertionError(f"still waiting after {PATIENCE} s")
        time.sleep(0.005)


def kill_group(group: int) -> None:
    try:
        os.killpg(group, signal.SIGKILL)
    except ProcessLookupError:
        pass


def without_name(text: str) -> str:
    """The text with SHELL in the place of the name that starts the complaints of each shell."""
    return re.sub(r"^(?:/bin/sh|conch|ROOT/script)(?=: \d+: )", "SHELL", text, flags=re.MULTILINE)
