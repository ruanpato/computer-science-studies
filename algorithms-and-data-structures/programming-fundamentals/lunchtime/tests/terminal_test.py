"""Plays the real program in a pseudoterminal, with keys and signals, and reads the screen that it draws.

No test sleeps: each one waits for a text to be on the screen, or for the program to end, and fails after a long
time limit. Usage: terminal_test.py <program>
"""

import codecs
import fcntl
import os
import pty
import re
import select
import signal
import struct
import subprocess
import sys
import termios
import time

TIME_LIMIT = 120  # seconds for a text to show up; it only matters when something is wrong
ESCAPE = re.compile(r"\x1b(?:\[([?>]?)([\d;]*)([@-~])|\(([0B])|([78=>cM]))")
COLOUR = re.compile(rb"\x1b\[[\d;]*(?:3[0-7]|9[0-7]|38;5;\d+)(?:;[\d;]*)?m")


class Screen:
    """The part of a terminal of the xterm family that ncurses uses here. Anything else is an error."""

    def __init__(self, rows: int, columns: int) -> None:
        self.rows, self.columns = rows, columns
        self.row = self.column = 0
        self.top, self.bottom = 0, rows - 1
        self.cells = [[" "] * columns for _ in range(rows)]
        self.modes: set[str] = set()
        self.pending = ""
        self.decoder = codecs.getincrementaldecoder("utf-8")()

    def resize(self, rows: int, columns: int) -> None:
        """Keeps what fits. The program may still write for the old size before it knows about the new one."""
        self.cells = [(line + [" "] * columns)[:columns] for line in self.cells[:rows]]
        self.cells += [[" "] * columns for _ in range(rows - len(self.cells))]
        self.rows, self.columns = rows, columns
        self.top, self.bottom = 0, rows - 1
        self.move(self.row, self.column)

    def move(self, row: int, column: int) -> None:
        self.row = min(max(row, 0), self.rows - 1)
        self.column = min(max(column, 0), self.columns - 1)

    def feed(self, data: bytes) -> None:
        text = self.pending + self.decoder.decode(data)
        position = 0
        while position < len(text):
            if text[position] != "\x1b":
                self.put(text[position])
                position += 1
                continue
            match = ESCAPE.match(text, position)
            if match is None:
                if len(text) - position > 32:
                    raise AssertionError(f"unknown sequence {text[position : position + 32]!r}")
                break  # the rest of the sequence has not arrived
            self.escape(match)
            position = match.end()
        self.pending = text[position:]

    def put(self, character: str) -> None:
        if character == "\r":
            self.column = 0
        elif character == "\n":
            self.down()
        elif character == "\b":
            self.column = max(self.column - 1, 0)
        elif character >= " ":
            if self.column == self.columns:
                self.column = 0
                self.down()
            self.cells[self.row][self.column] = character
            self.column += 1
        elif character not in "\x07\x0f":
            raise AssertionError(f"unknown control character {character!r}")

    def down(self) -> None:
        if self.row == self.bottom:
            self.scroll(1)
        else:
            self.row += 1

    def scroll(self, count: int) -> None:
        """Moves the lines of the scrolling region up, or down when the count is negative."""
        for _ in range(abs(count)):
            source, target = (self.top, self.bottom) if count > 0 else (self.bottom, self.top)
            del self.cells[source]
            self.cells.insert(target, [" "] * self.columns)

    def blank(self, row: int, start: int, end: int) -> None:
        self.cells[row][start:end] = [" "] * (end - start)

    def escape(self, match: re.Match[str]) -> None:
        private, parameters, final, _, single = match.groups()
        if single == "M":
            if self.row == self.top:
                self.scroll(-1)
            else:
                self.row -= 1
        if final is None or final in "mt" or private == ">":
            return  # colours, keypads and the like
        numbers = [int(number) if number else 0 for number in parameters.split(";")]
        first = max(numbers[0], 1)
        if private == "?":
            for number in numbers:
                (self.modes.add if final == "h" else self.modes.discard)(str(number))
            return
        self.move(self.row, self.column)
        if final == "H":
            self.move(first - 1, numbers[1] - 1 if len(numbers) > 1 else 0)
        elif final == "G":
            self.move(self.row, first - 1)
        elif final == "d":
            self.move(first - 1, self.column)
        elif final in "AB":
            self.move(self.row + (first if final == "B" else -first), self.column)
        elif final in "CD":
            self.move(self.row, self.column + (first if final == "C" else -first))
        elif final == "J":
            if numbers[0] == 0:
                self.blank(self.row, self.column, self.columns)
            for row in range(self.row + 1 if numbers[0] == 0 else 0, self.rows):
                self.blank(row, 0, self.columns)
        elif final == "K":
            start = 0 if numbers[0] else self.column
            self.blank(self.row, start, self.column + 1 if numbers[0] == 1 else self.columns)
        elif final == "X":
            self.blank(self.row, self.column, min(self.column + first, self.columns))
        elif final == "b":
            for _ in range(first):
                self.put(self.cells[self.row][self.column - 1])
        elif final == "@":
            line = self.cells[self.row]
            line[self.column : self.column] = [" "] * first
            del line[self.columns :]
        elif final == "P":
            line = self.cells[self.row]
            del line[self.column : self.column + first]
            line.extend([" "] * (self.columns - len(line)))
        elif final == "r":
            last = numbers[1] if len(numbers) > 1 else self.rows
            self.top, self.bottom = min(first, self.rows) - 1, min(last, self.rows) - 1
            self.move(0, 0)
        elif final in "ST":
            self.scroll(first if final == "S" else -first)
        elif final in "LM":
            top, self.top = self.top, self.row
            self.scroll(-first if final == "L" else first)
            self.top = top
        elif final not in "lh":
            raise AssertionError(f"unknown sequence {match.group()!r}")

    def text(self) -> str:
        return "\n".join("".join(line).rstrip() for line in self.cells)


class Game:
    """The program inside a pseudoterminal."""

    def __init__(self, *options: str, rows: int = 24, columns: int = 80, **environment: str) -> None:
        self.keyboard, self.inside = pty.openpty()
        self.set_size(rows, columns)
        self.settings = termios.tcgetattr(self.inside)
        self.screen = Screen(rows, columns)
        self.output = b""
        variables = {"PATH": os.environ["PATH"], "TERM": "xterm-256color", "LC_ALL": "C.UTF-8"}
        # ncurses keeps some memory until the end, on purpose.
        variables |= {"ASAN_OPTIONS": "detect_leaks=0"} | environment
        self.process = subprocess.Popen(
            [PROGRAM, *options],
            stdin=self.inside,
            stdout=self.inside,
            stderr=self.inside,
            env=variables,
            start_new_session=True,
            preexec_fn=lambda: fcntl.ioctl(0, termios.TIOCSCTTY, 0),
        )

    def set_size(self, rows: int, columns: int) -> None:
        fcntl.ioctl(self.inside, termios.TIOCSWINSZ, struct.pack("HHHH", rows, columns, 0, 0))

    def resize(self, rows: int, columns: int) -> None:
        """What a window does when somebody pulls its corner. The kernel sends the SIGWINCH."""
        self.screen.resize(rows, columns)
        self.set_size(rows, columns)

    def press(self, keys: str) -> None:
        os.write(self.keyboard, keys.encode())

    def read_waiting(self, seconds: float = 0) -> None:
        if select.select([self.keyboard], [], [], seconds)[0]:
            data = os.read(self.keyboard, 65536)
            self.output += data
            self.screen.feed(data)

    def wait_for(self, text: str) -> None:
        deadline = time.monotonic() + TIME_LIMIT
        while text not in self.screen.text():
            if time.monotonic() > deadline or self.process.poll() is not None:
                raise AssertionError(f"{text!r} did not show up. The screen:\n{self.screen.text()}")
            self.read_waiting(0.2)

    def press_until_drawn(self, keys: str, text: str) -> None:
        """Presses the keys again and again until the text was drawn, even if it is not on the screen any more."""
        start, deadline = len(self.output), time.monotonic() + TIME_LIMIT
        while text.encode() not in self.output[start:]:
            assert time.monotonic() < deadline, f"{text!r} was not drawn"
            self.press(keys)
            self.read_waiting(0.2)

    def wait_for_end(self) -> int:
        deadline = time.monotonic() + TIME_LIMIT
        while self.process.poll() is None:
            if time.monotonic() > deadline:
                self.process.kill()
                raise AssertionError(f"the program did not end. The screen:\n{self.screen.text()}")
            self.read_waiting(0.2)
        while select.select([self.keyboard], [], [], 0)[0]:
            self.read_waiting()
        return self.process.returncode

    def check_terminal(self) -> None:
        """The keys are echoed again, the cursor is back and the screen from before the game too."""
        assert termios.tcgetattr(self.inside) == self.settings, "the terminal kept the settings of the game"
        assert "1049" not in self.screen.modes, "the terminal stayed in the screen of the game"
        assert "25" in self.screen.modes, "the cursor stayed hidden"

    def close(self) -> None:
        if self.process.poll() is None:
            self.process.kill()
            self.process.wait()
        os.close(self.keyboard)
        os.close(self.inside)


def skip_opening(game: Game) -> None:
    game.wait_for("Q: sair")  # also in the choice, if the opening ended by itself
    game.press(" ")


def start_match(game: Game) -> None:
    skip_opening(game)
    game.wait_for("De que lado da fila")
    game.press("1")
    game.wait_for("Sua vida")


def test_a_whole_match(game: Game) -> None:
    """Somebody who does not move misses lunch, in real time, and Enter and Q lead out of the game."""
    start_match(game)
    game.wait_for("PERDEU O ALMOÇO")
    game.wait_for("Tempo: 0:05   Vida: 0   Acertos: 0")
    game.press("\r")
    game.wait_for("De que lado da fila")
    game.press("q")
    assert game.wait_for_end() == 0
    game.check_terminal()


def test_keys(game: Game) -> None:
    """One touch of the arrow walks until the wall, E shoots, P pauses and another key continues."""
    skip_opening(game)
    game.wait_for("► 1. EXATAS")
    game.press("\x1bOC")  # the right arrow
    game.wait_for("► 2. HUMANAS")
    game.press("\r")
    game.wait_for("Sua vida")
    game.press_until_drawn("\x1bOAe", "≡")  # the countdown does not listen to the keys
    game.press("p")
    game.wait_for("PAUSA")
    game.press(" ")
    deadline = time.monotonic() + TIME_LIMIT
    while " O " not in game.screen.text().splitlines()[1][20:61]:
        assert time.monotonic() < deadline, "the player did not reach the upper wall"
        game.read_waiting(0.2)
    game.press("qq")
    assert game.wait_for_end() == 0
    game.check_terminal()


def test_control_c(game: Game) -> None:
    """Ctrl-C in the middle of a match ends the program by the signal, with the terminal as it was."""
    start_match(game)
    game.press("\x03")
    assert game.wait_for_end() == -signal.SIGINT
    game.check_terminal()


def test_signals(game: Game) -> None:
    """A request to end, and not only from the keyboard, also leaves the terminal as it was."""
    start_match(game)
    game.process.send_signal(signal.SIGTERM)
    assert game.wait_for_end() == -signal.SIGTERM
    game.check_terminal()


def test_small_window(game: Game) -> None:
    """A small window says the size that the game needs, and the game goes on when the window grows."""
    game.wait_for("Janela pequena: 60x20")
    game.wait_for("Aumente para 80x24")
    game.resize(30, 100)
    skip_opening(game)
    game.wait_for("De que lado da fila")
    game.press("v")
    game.wait_for("Acertou!")  # the pilot is playing
    game.resize(10, 40)
    game.wait_for("Janela pequena: 40x10")
    game.resize(24, 80)
    game.wait_for("PAUSA")  # the match stopped behind the warning
    game.resize(10, 40)
    game.wait_for("ou Q para sair.")
    game.press("q")
    assert game.wait_for_end() == 0
    game.check_terminal()


def test_colours(game: Game) -> None:
    """With colours, there are colour sequences."""
    start_match(game)
    game.press("\x03")
    game.wait_for_end()
    assert COLOUR.search(game.output), "there are no colours"


def test_no_colours(game: Game) -> None:
    """With NO_COLOR or --no-color there is no colour sequence."""
    start_match(game)
    game.press("\x03")
    game.wait_for_end()
    assert not COLOUR.search(game.output), "there are colours"


def test_ascii(game: Game) -> None:
    """In a locale without UTF-8, every byte that the game writes is ASCII."""
    skip_opening(game)
    game.wait_for("> 1. EXATAS")
    game.press("2")
    game.wait_for("Alunos de bone")
    game.press("\x03")
    game.wait_for_end()
    assert game.output.isascii(), "there are bytes that are not ASCII"


def test_wrong_terminal(game: Game) -> None:
    """A terminal that cannot be drawn on ends with 2 and with what to do next."""
    assert game.wait_for_end() == 2
    assert b"TERM=xterm-256color" in game.output and b"--demo" in game.output
    assert termios.tcgetattr(game.inside) == game.settings


def test_closed_window(game: Game) -> None:
    """When the window goes away, the program does not stay behind."""
    start_match(game)
    os.close(game.keyboard)
    try:
        assert game.process.wait(TIME_LIMIT) == -signal.SIGHUP
    finally:
        game.keyboard = os.open(os.devnull, os.O_RDONLY)  # for close()


def check_pipe() -> None:
    """Without a terminal, the program ends with 2 and says what to do."""
    result = subprocess.run([PROGRAM], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=TIME_LIMIT)
    assert result.returncode == 2 and result.stdout == "" and "--demo" in result.stderr


def main() -> int:
    cases = [
        (test_a_whole_match, Game),
        (test_keys, Game),
        (test_control_c, Game),
        (test_signals, Game),
        (test_small_window, lambda: Game(rows=20, columns=60)),
        (test_closed_window, Game),
        (test_colours, Game),
        (test_no_colours, lambda: Game(NO_COLOR="1")),
        (test_no_colours, lambda: Game("--no-color")),
        (test_ascii, lambda: Game(LC_ALL="C")),
        (test_ascii, lambda: Game("--ascii")),
        (test_wrong_terminal, lambda: Game(TERM="dumb")),
        (test_wrong_terminal, lambda: Game(TERM="toaster")),
        (test_wrong_terminal, lambda: Game(TERM="")),
    ]
    failed = 0
    for test, open_game in cases:
        game = open_game()
        try:
            test(game)
        except AssertionError as error:
            failed += 1
            print(f"FAILED  {test.__name__}: {test.__doc__}\n{error}")
        finally:
            game.close()
    try:
        check_pipe()
    except AssertionError:
        failed += 1
        print(f"FAILED  check_pipe: {check_pipe.__doc__}")
    print(f"terminal: {len(cases) + 1 - failed} runs passed, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    PROGRAM = os.path.abspath(sys.argv[1])
    sys.exit(main())
