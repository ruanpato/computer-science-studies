"""A person at a terminal, for the demo and the tests: conch runs in a pseudoterminal, and Python types.

A pseudoterminal is a pair of descriptors. The shell has one end, which behaves as a keyboard and a screen: typing the
character of Ctrl-C there sends a signal to the processes in the foreground, as on a real terminal. Python has the
other end, where it writes what the fingers would type and reads what the screen would show.
"""

import fcntl
import os
import re
import select
import signal
import subprocess
import termios
import time

INTERRUPT, STOP, END = "\x03", "\x1a", "\x04"  # Ctrl-C, Ctrl-Z and Ctrl-D
COLOUR = r"(?:\x1b\[\d+m)?"
PROMPT = rf"{COLOUR}conch:[^ \r\n\x1b]+{COLOUR}(?: {COLOUR}\[(\d+)\]{COLOUR})?\$ $"


class Terminal:
    def __init__(self, command: list[str], folder: str, environment: dict[str, str], patience: float = 120) -> None:
        """Starts the command with the terminal. With echo off, only what the programs write is on the screen."""
        self.patience = patience
        self.keyboard, screen = os.openpty()
        modes = termios.tcgetattr(screen)
        modes[3] &= ~termios.ECHO
        termios.tcsetattr(screen, termios.TCSANOW, modes)
        self.screen = ""  # what was printed and not looked at yet

        def take_terminal() -> None:
            fcntl.ioctl(0, termios.TIOCSCTTY, 0)

        self.process = subprocess.Popen(
            command,
            cwd=folder,
            env=environment,
            stdin=screen,
            stdout=screen,
            stderr=screen,
            start_new_session=True,
            preexec_fn=take_terminal,
        )
        os.close(screen)

    def __enter__(self) -> "Terminal":
        return self

    def __exit__(self, *_: object) -> None:
        # The groups of the jobs are in the session of the shell; closing the terminal sends them SIGHUP.
        self.process.kill()
        self.process.wait()
        os.close(self.keyboard)

    def press(self, keys: str) -> None:
        os.write(self.keyboard, keys.encode())

    def read_until(self, pattern: str) -> re.Match[str]:
        """Reads the screen until the pattern shows up, and takes what was printed up to its end."""
        deadline = time.monotonic() + self.patience
        while (found := re.search(pattern, self.screen)) is None:
            left = deadline - time.monotonic()
            if left <= 0 or not select.select([self.keyboard], [], [], left)[0]:
                raise AssertionError(f"waited {self.patience} s for {pattern!r}; the screen has {self.screen!r}")
            try:
                self.screen += os.read(self.keyboard, 65536).decode(errors="replace")
            except OSError:  # nobody has the other end any more
                raise AssertionError(f"the shell left before {pattern!r}; the screen has {self.screen!r}") from None
        self.screen = self.screen[found.end() :]
        return found

    def read_prompt(self) -> tuple[str, int]:
        """What was printed before the next prompt, and the status that the prompt shows."""
        found = self.read_until(r"(?s)(.*?)" + PROMPT)
        return found[1].replace("\r\n", "\n"), int(found[2] or 0)

    def run(self, line: str) -> tuple[str, int]:
        """Types a line and waits for the next prompt."""
        self.press(line + "\n")
        return self.read_prompt()

    def foreground(self) -> int:
        """The group of processes that has the terminal, and gets the signals of its keys."""
        return os.tcgetpgrp(self.keyboard)

    def leave(self) -> int:
        """Waits for the shell to end. Returns its status."""
        try:
            return self.process.wait(timeout=self.patience)
        except subprocess.TimeoutExpired:
            os.kill(self.process.pid, signal.SIGKILL)
            raise AssertionError("the shell did not leave") from None
