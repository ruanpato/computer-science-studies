"""The terminal of the live search: keys in, screens out, with the standard library of each system."""

import codecs
import os
import re
import shutil
import sys
from collections.abc import Iterator
from contextlib import contextmanager

from headline_search.live import Live

# The codes that terminals send for the keys the live search knows.
CONTROL = {
    "\r": "enter", "\n": "enter", "\t": "tab", "\x7f": "backspace", "\x08": "backspace",
    "\x03": "ctrl-c", "\x04": "ctrl-d", "\x15": "ctrl-u", "\x17": "ctrl-w",
}  # fmt: skip
ARROWS = {"A": "up", "B": "down"}
WINDOWS = {"H": "up", "P": "down"}
UNFINISHED = re.compile(r"\x1b(?:[\[O][0-?]*)?$")
ESCAPE_WAIT = 0.05  # seconds: the rest of the code of an arrow comes right behind its first character


def decode(text: str) -> Iterator[str]:
    """The keys of what a terminal sent: the codes of unknown keys are dropped, and an escape character with
    nothing behind it is the Esc key."""
    at = 0
    while at < len(text):
        char = text[at]
        at += 1
        if char != "\x1b":
            if char in CONTROL:
                yield CONTROL[char]
            elif char.isprintable():
                yield char
        elif at == len(text):
            yield "escape"
        elif text[at] in "[O":
            at += 1
            while at < len(text) and not "@" <= text[at] <= "~":
                at += 1
            if at < len(text):
                if text[at] in ARROWS:
                    yield ARROWS[text[at]]
                at += 1
        else:
            at += 1  # Alt and a character


@contextmanager
def unix_keys() -> Iterator[Iterator[str]]:
    import select
    import termios
    import tty

    descriptor = sys.stdin.fileno()
    before = termios.tcgetattr(descriptor)

    def read() -> Iterator[str]:
        decoder = codecs.getincrementaldecoder("utf-8")("ignore")
        while data := os.read(descriptor, 1024):
            text = decoder.decode(data)
            while UNFINISHED.search(text):
                if not select.select([descriptor], [], [], ESCAPE_WAIT)[0]:
                    break
                more = os.read(descriptor, 1024)
                if not more:
                    break
                text += decoder.decode(more)
            yield from decode(text)

    try:
        tty.setraw(descriptor)
        yield read()
    finally:
        termios.tcsetattr(descriptor, termios.TCSADRAIN, before)


@contextmanager
def windows_keys() -> Iterator[Iterator[str]]:
    import msvcrt

    def read() -> Iterator[str]:
        while True:
            char = msvcrt.getwch()
            # The first half of a special key. "à" has the same code, and nothing comes behind it.
            if char == "\0" or (char == "\xe0" and msvcrt.kbhit()):
                name = WINDOWS.get(msvcrt.getwch())
                if name:
                    yield name
            else:
                yield from decode(char)

    os.system("")  # turns on the escape codes in the old console of Windows
    yield read()


def draw(live: Live) -> None:
    """Write the whole screen again, each line over the one that was there."""
    width, height = shutil.get_terminal_size()
    lines = live.screen(width, height)
    text = "\x1b[H" + "\r\n".join(line + "\x1b[K" for line in lines)
    sys.stdout.write(f"{text}\x1b[J\x1b[1;{live.cursor(width)}H")
    sys.stdout.flush()


def play(live: Live) -> None:
    """Answer the keys of the terminal until one of them ends the session. The search uses the second screen of
    the terminal, without wrapping long lines, and leaves the first one as it was."""
    keys = windows_keys if os.name == "nt" else unix_keys
    with keys() as typed:
        sys.stdout.write("\x1b[?1049h\x1b[?7l")
        try:
            draw(live)
            for key in typed:
                if not live.key(key):
                    break
                draw(live)
        finally:
            sys.stdout.write("\x1b[?7h\x1b[?1049l")
            sys.stdout.flush()
