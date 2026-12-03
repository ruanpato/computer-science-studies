"""A scripted session at a terminal, in a temporary folder. It plays by itself, says what each step shows, and
stops with an error when the shell does something else.
"""

import os
import re
import sys
import tempfile
from pathlib import Path

from terminal import END, INTERRUPT, PROMPT, STOP, Terminal

CONCH = str(Path(__file__).resolve().parent / "build" / "conch")
COLOURS = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
GUESTS = "Olga the octopus\nBrutus the snail\nAda the armadillo\nBrutus the snail\n"


class Demo:
    def __init__(self, terminal: Terminal) -> None:
        self.terminal = terminal
        self.steps = 0
        self.prompt = terminal.read_until(PROMPT)[0]

    def step(self, what: str) -> None:
        self.steps += 1
        title = f"{self.steps}. {what}"
        print(f"\n\033[1m{title}\033[0m" if COLOURS else f"\n== {title}")

    def type(self, line: str, *expected: str, key: str = "", ready: str = "") -> None:
        """Types a line, and then a key once the screen shows that the program is ready. Checks what was printed."""
        shown = {INTERRUPT: "^C", STOP: "^Z", END: "^D", "": ""}[key]
        print(f"{self.prompt}{line}")
        self.terminal.press(line + "\n")
        output = ""
        if key:
            output = self.terminal.read_until(f"(?s).*{ready}\r\n")[0]
            print(output.replace("\r\n", "\n") + shown, end="")
            self.terminal.press(key)
        rest = self.terminal.read_until(f"(?s)(.*?)({PROMPT})")
        output = (output + rest[1]).replace("\r\n", "\n")
        print(rest[1].replace("\r\n", "\n"), end="")
        self.prompt = rest[2]
        for pattern in expected:
            if re.search(pattern, output) is None:
                sys.exit(f"\nerror: the step should print {pattern!r}")


def play(demo: Demo) -> None:
    demo.step("The shell starts a program with fork() and execvp(), and waits for it with waitpid().")
    demo.type("cat guests.txt", "Ada the armadillo")
    demo.step("A pipeline: each program writes into the next one. Who comes to the party, without repetitions?")
    demo.type("sort guests.txt | uniq | tee list.txt | wc -l", r"^3\n")
    demo.step("The same, with every system call. The shell closes its ends of the pipe, or wc would wait forever.")
    demo.type(
        "build/conch --trace -c 'sort guests.txt | wc -l > count.txt'", r"pipe\(\) gives 3 to read", r"dup2\(4, 1\)"
    )
    demo.step("Files in the place of the screen: > starts the file again, and >> adds to its end.")
    demo.type("echo 'Please bring:' > invitation.txt; echo a spoon >> invitation.txt; cat invitation.txt", "spoon")
    demo.step("2> takes the errors, and 2>&1 sends them after the output, through the pipe.")
    demo.type("cat dj.txt 2> problems.txt; cat dj.txt 2>&1 | tr a-z A-Z", "NO SUCH FILE")
    demo.step("A program that does not exist gives 127, and the prompt says so. || runs after a failure.")
    demo.type("hire-a-dj", "not found")
    demo.type("hire-a-dj || echo 'Brutus will sing'", "Brutus will sing")
    demo.step("cd has to be in the shell: in a pipeline it runs in a child, and only the child moves.")
    demo.type("mkdir garden; cd garden | cat; ls", "guests.txt")
    demo.type("cd garden")
    demo.type("cd -")
    demo.step("The quotes decide what is one argument, and $? is the last status.")
    demo.type(
        "export SNACK='fried  ants'; printf '<%s> ' $SNACK \"$SNACK\" '$SNACK'; echo; false; echo $?",
        r"<fried> <ants> <fried  ants> <\$SNACK> \n1\n",
    )
    demo.step("Ctrl-C ends the program that has the terminal, and not the shell. The status is 128 + 2, of SIGINT.")
    demo.type("sh -c 'echo waiting for Godot; exec cat'", key=INTERRUPT, ready="Godot")
    demo.step("Ctrl-Z stops it, bg lets it go on without the terminal, and jobs shows it.")
    demo.type("mkfifo doorbell", "")
    demo.type("sh -c 'echo listening to the door; exec cat doorbell'", r"Stopped", key=STOP, ready="door")
    demo.type("bg; jobs", "Running")
    demo.step("With another program in the background, & gives the prompt back at once. wait collects both.")
    demo.type("sort guests.txt > sorted.txt &", r"\[2\] \d+")
    demo.type("echo 'ding dong' > doorbell; wait", "ding dong", r"\[1\] . Done")
    demo.step("What the shell does not have is refused before anything runs, and never read as something else.")
    demo.type("rm *.txt", "not supported: patterns")
    demo.step("Ctrl-D, the end of the input, leaves the shell.")
    print(demo.prompt + "^D")
    demo.terminal.press(END)
    if demo.terminal.leave() != 2:
        sys.exit("error: the shell should leave with the last status, which is 2")


def main() -> None:
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name) / "party"
        (folder / "build").mkdir(parents=True)
        (folder / "build" / "conch").symlink_to(CONCH)
        (folder / "guests.txt").write_text(GUESTS)
        environment = {"PATH": os.environ["PATH"], "HOME": str(folder), "LC_ALL": "C"}
        with Terminal([CONCH] + ([] if COLOURS else ["--no-color"]), str(folder), environment) as terminal:
            play(Demo(terminal))
    print("\nThe demo is over; build/conch --help lists what a line may have.")


if __name__ == "__main__":
    main()
