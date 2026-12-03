"""conch at a terminal: the prompt, Ctrl-C, Ctrl-Z, and who has the terminal.

No test sleeps. A command of a test prints a word when it is ready, and the test waits for the word before it presses a
key.
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

from pantry import CONCH, SOUP, children, clean_environment, fill, wait_until

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from terminal import END, INTERRUPT, STOP, Terminal  # noqa: E402

__unittest = True

READY = "sh -c 'echo ready; exec cat'"  # waits for input once it has said that it is ready


class AtTheTerminal(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        fill(Path(folder.name))
        self.folder = folder.name
        self.terminal = self.open()
        self.assertEqual(self.terminal.read_prompt(), ("", 0))

    def open(self, *options: str, **environment: str) -> Terminal:
        terminal = Terminal([CONCH, *options], self.folder, clean_environment(NO_COLOR="1") | environment)
        self.addCleanup(terminal.__exit__)
        return terminal

    def test_the_prompt(self) -> None:
        """The prompt has the folder, and the last status when it is not zero."""
        self.terminal.press("cd kitchen\n")
        self.terminal.read_until(r"^conch:kitchen\$ $")
        self.terminal.press("false\n")
        self.terminal.read_until(r"^conch:kitchen \[1\]\$ $")
        self.terminal.press("true\n")
        self.terminal.read_until(r"^conch:kitchen\$ $")

    def test_the_colours(self) -> None:
        """The prompt has colours, and NO_COLOR and --no-color turn them off."""
        prompts = {}
        for name, terminal in {
            "colours": self.open(NO_COLOR=""),
            "variable": self.open(NO_COLOR="1"),
            "option": self.open("--no-color", NO_COLOR=""),
        }.items():
            prompts[name] = "\033" in terminal.read_until(r"conch:[^$]*\$ $")[0]
        self.assertEqual(prompts, {"colours": True, "variable": False, "option": False})

    def test_interrupt_ends_the_command_and_not_the_shell(self) -> None:
        """Ctrl-C ends the running command, the rest of its line does not run, and the shell goes on."""
        self.terminal.press(f"{READY}; echo not this\n")
        self.terminal.read_until("ready\r\n")
        self.assertNotEqual(self.terminal.foreground(), self.terminal.process.pid)
        self.terminal.press(INTERRUPT)
        output, status = self.terminal.read_prompt()
        self.assertNotIn("not this", output)
        self.assertEqual(status, 130)
        self.assertEqual(self.terminal.run("cat soup.txt"), (SOUP, 0))

    def test_interrupt_reaches_the_whole_pipeline(self) -> None:
        """Ctrl-C ends every command of a pipeline, and the shell collects them all."""
        self.terminal.press(f"cat | {READY} | cat\n")
        self.terminal.read_until("ready\r\n")
        self.terminal.press(INTERRUPT)
        self.assertEqual(self.terminal.read_prompt()[1], 130)
        self.assertEqual(children(self.terminal.process.pid), {})

    def test_interrupt_at_the_prompt(self) -> None:
        """Ctrl-C while typing throws the line away and shows a new prompt, also in the middle of a quote."""
        self.terminal.press("echo half a li")
        self.terminal.press(INTERRUPT)
        self.assertEqual(self.terminal.read_prompt(), ("\n", 130))
        self.terminal.press("echo 'two\n")
        self.terminal.read_until("> $")
        self.terminal.press(INTERRUPT)
        self.assertEqual(self.terminal.read_prompt(), ("\n", 130))
        self.assertEqual(self.terminal.run("echo whole"), ("whole\n", 0))

    def test_interrupt_spares_the_background(self) -> None:
        """Ctrl-C does not reach what is in the background, which is in another group."""
        self.terminal.run("mkfifo gate")
        self.terminal.run("cat gate &")
        self.terminal.press(f"{READY}\n")
        self.terminal.read_until("ready\r\n")
        self.terminal.press(INTERRUPT)
        self.terminal.read_prompt()
        self.assertEqual(self.terminal.run("jobs"), ("[1] + Running      cat gate\n", 0))
        self.assertEqual(self.terminal.run("echo open > gate; wait")[0], "open\n[1] + Done         cat gate\n")

    def test_a_command_that_handles_the_interrupt(self) -> None:
        """A program may do something else with Ctrl-C, and then the line goes on with its status."""
        self.terminal.press(
            "sh -c 'trap \"echo no, thanks; exit 5\" INT; echo ready; while read x; do :; done'; echo $?\n"
        )
        self.terminal.read_until("ready\r\n")
        self.terminal.press(INTERRUPT)
        self.assertEqual(self.terminal.read_prompt(), ("no, thanks\n5\n", 0))

    def test_interrupt_ends_a_wait(self) -> None:
        """Ctrl-C during wait gives the prompt back, and the job goes on in the background."""
        self.terminal.run("mkfifo gate")
        self.terminal.run("cat gate &")
        # What cd prints comes from the shell itself, so after it there is no other command to interrupt.
        self.terminal.press("cd .; cd -; wait; echo not this\n")
        self.terminal.read_until(f"{os.path.realpath(self.folder)}\r\n")
        self.terminal.press(INTERRUPT)
        self.assertEqual(self.terminal.read_prompt(), ("\n", 130))
        self.assertEqual(self.terminal.run("jobs"), ("[1] + Running      cat gate\n", 0))

    def test_stop_and_foreground(self) -> None:
        """Ctrl-Z stops the command, jobs shows it, and fg brings it back with the terminal."""
        self.terminal.press(f"{READY}\n")
        self.terminal.read_until("ready\r\n")
        group = self.terminal.foreground()
        self.terminal.press(STOP)
        self.assertEqual(self.terminal.read_prompt(), (f"\n[1] + Stopped      {READY}\n", 148))
        self.assertEqual(children(self.terminal.process.pid), {group: "T"})
        self.assertEqual(self.terminal.run("jobs"), (f"[1] + Stopped      {READY}\n", 0))
        self.terminal.press("fg\n")
        self.terminal.read_until("exec cat'\r\n")
        self.terminal.press("still here\n")
        self.terminal.read_until("^still here\r\n")
        self.assertEqual(self.terminal.foreground(), group)
        self.terminal.press(END)
        self.assertEqual(self.terminal.read_prompt(), ("", 0))
        self.assertEqual(self.terminal.run("jobs"), ("", 0))

    def test_continue_in_the_background(self) -> None:
        """bg continues a stopped command without the terminal, and the shell says when it is done."""
        self.terminal.run("mkfifo gate")
        self.terminal.press("sh -c 'echo ready; exec cat gate'\n")
        self.terminal.read_until("ready\r\n")
        self.terminal.press(STOP)
        self.terminal.read_prompt()
        output, status = self.terminal.run("bg %1")
        self.assertRegex(output, r"^\[1\] \d+\n$")
        self.assertEqual(status, 0)
        self.assertEqual(
            self.terminal.run("echo open > gate; wait %1")[0].replace("open\n", ""),
            "[1] + Done         sh -c 'echo ready; exec cat gate'\n",
        )

    def test_the_background_cannot_read_the_terminal(self) -> None:
        """A program in the background that reads the keyboard is stopped by the system until fg."""
        news = self.terminal.run("cat > typed &")[0]
        wait_until(lambda: list(children(self.terminal.process.pid).values()) == ["T"])
        # A cat that was fast to read is in the news of the first prompt, and a slow one in those of the second.
        news += self.terminal.run("")[0]
        self.assertRegex(news, r"^\[1\] \d+\n\[1\] \+ Stopped      cat > typed\n$")
        self.terminal.press("fg\n")
        self.terminal.read_until("cat > typed\r\n")
        self.terminal.press("my own line\n" + END)
        self.assertEqual(self.terminal.read_prompt(), ("", 0))
        self.assertEqual(self.terminal.run("cat typed"), ("my own line\n", 0))

    def test_a_sequence_comes_to_the_foreground(self) -> None:
        """A whole sequence of && goes to the background, and comes back with the terminal."""
        self.terminal.run("mkfifo gate")
        self.terminal.run(f"cat gate && {READY} &")
        # The sequence may write before or after the next prompt, so this does not wait for a prompt.
        self.terminal.press("echo open > gate\n")
        self.terminal.read_until("ready\r\n")
        self.terminal.press("fg\n")
        # fg prints the line and then gives the terminal. Before the line, the echo may still have it.
        self.terminal.read_until("exec cat'\r\n")
        wait_until(lambda: self.terminal.foreground() != self.terminal.process.pid)
        self.terminal.press(INTERRUPT)
        self.assertEqual(self.terminal.read_prompt()[1], 130)
        self.assertEqual(children(self.terminal.process.pid), {})

    def test_the_first_command_of_a_pipeline_may_end_early(self) -> None:
        """The group of a pipeline holds while the first command, which leads it, is already over."""
        for _ in range(20):
            self.assertEqual(self.terminal.run("true | cat | cat soup.txt"), (SOUP, 0))

    def test_the_terminal_goes_back_to_the_shell(self) -> None:
        """After each command, and after one that failed to start, the shell has the terminal."""
        for line in ("true", "missing-command", "cat soup.txt | false", "cat < missing.txt", "cd kitchen | cat"):
            self.terminal.run(line)
            self.assertEqual(self.terminal.foreground(), self.terminal.process.pid, line)

    def test_a_killed_program_does_not_spoil_the_terminal(self) -> None:
        """The modes that a killed program left go back to what they were, and those of stty stay."""
        self.terminal.press("sh -c 'stty -icanon; echo ready; exec cat'\n")
        self.terminal.read_until("ready\r\n")
        self.terminal.press(INTERRUPT)
        self.terminal.read_prompt()
        self.assertRegex(self.terminal.run("stty -a")[0], r"[ ;]icanon")
        self.terminal.run("stty -ixon")
        self.terminal.press(f"{READY}\n")
        self.terminal.read_until("ready\r\n")
        self.terminal.press(INTERRUPT)
        self.terminal.read_prompt()
        self.assertRegex(self.terminal.run("stty -a")[0], r"-ixon")

    def test_a_line_in_parts(self) -> None:
        """An open quote, or a "|" at the end, asks for the rest with another prompt."""
        self.terminal.press("echo 'one\n")
        self.terminal.read_until("> $")
        self.assertEqual(self.terminal.run("two' |\n cat"), ("> one\ntwo\n", 0))

    def test_an_error_does_not_end_the_shell(self) -> None:
        """At a terminal, what would end a script only gives the status 2."""
        self.assertEqual(self.terminal.run("| cat"), ('conch: 1: Syntax error: "|" unexpected\n', 2))
        for line in ("ls *", "exit soon", "export 1x=2", "read x", "cat <"):
            self.assertEqual(self.terminal.run(line)[1], 2, line)

    def test_leaving(self) -> None:
        """Ctrl-D and exit leave with the last status."""
        self.terminal.run("sh -c 'exit 7'")
        self.terminal.press(END)
        self.assertEqual(self.terminal.leave(), 7)
        other = self.open()
        other.read_prompt()
        other.press("exit 3\n")
        self.assertEqual(other.leave(), 3)

    def test_leaving_with_stopped_jobs(self) -> None:
        """The shell asks for a second try before it abandons a stopped job."""
        self.terminal.press(f"{READY}\n")
        self.terminal.read_until("ready\r\n")
        self.terminal.press(STOP)
        self.terminal.read_prompt()
        self.assertIn("There are stopped jobs", self.terminal.run("exit 0")[0])
        self.terminal.run("jobs")
        self.terminal.press(END)
        self.assertIn("There are stopped jobs", self.terminal.read_prompt()[0])
        self.terminal.press(END)
        self.terminal.leave()

    def test_inside_another_shell(self) -> None:
        """Started by a script, conch takes the terminal and gives it back when it leaves."""
        terminal = Terminal(
            ["/bin/sh", "-c", f"{CONCH}; cat soup.txt; read line; echo got $line"],
            self.folder,
            clean_environment(NO_COLOR="1"),
        )
        self.addCleanup(terminal.__exit__)
        terminal.read_prompt()
        self.assertNotEqual(terminal.foreground(), terminal.process.pid)
        terminal.press(END)
        terminal.read_until("salt\r\n")
        self.assertEqual(terminal.foreground(), os.getpgid(terminal.process.pid))
        terminal.press("the terminal\n")
        terminal.read_until("got the terminal")


if __name__ == "__main__":
    unittest.main()
