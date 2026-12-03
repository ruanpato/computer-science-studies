"""The mistakes that a shell makes with processes and descriptors, and what conch does on its own."""

import os
import re
import resource
import signal
import subprocess
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path

from pantry import CONCH, PATIENCE, SOUP, children, clean_environment, fill, run, wait_until

__unittest = True


class Conversation:
    """conch with its lines coming from a pipe, so that a test knows when each one has run."""

    def __init__(self, folder: str, prepare: Callable[[], None] | None = None, *options: str) -> None:
        self.process = subprocess.Popen(
            [CONCH, *options],
            cwd=folder,
            env=clean_environment(),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            start_new_session=True,
            preexec_fn=prepare,
        )

    def __enter__(self) -> "Conversation":
        return self

    def __exit__(self, *_: object) -> None:
        self.process.kill()
        self.process.communicate()

    def say(self, line: str) -> str:
        """Runs a line and returns what it printed: everything up to the mark that the next command prints."""
        assert self.process.stdin is not None and self.process.stdout is not None
        self.process.stdin.write(f"{line}\necho '--mark--'\n")
        output = ""
        for printed in self.process.stdout:
            if printed == "--mark--\n":
                return output
            output += printed
        raise AssertionError(f"the shell ended at {line!r}, after printing {output!r}")

    def leave(self) -> int:
        self.process.communicate(timeout=PATIENCE)
        return self.process.returncode


class Processes(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        fill(Path(self.folder))

    def test_every_reader_sees_the_end(self) -> None:
        """A long pipeline ends: a copy of a writing end left open would keep the next command waiting forever."""
        result = run(CONCH, "cat soup.txt | " + "cat | " * 200 + "cat\n")
        self.assertEqual((result.status, result.output), (0, SOUP))

    def test_a_pipeline_needs_few_descriptors(self) -> None:
        """200 commands in a pipeline run with a limit of 24 descriptors, because each pipe is closed on the way."""

        def limit() -> None:
            resource.setrlimit(resource.RLIMIT_NOFILE, (24, 24))

        with Conversation(self.folder, limit) as shell:
            self.assertEqual(shell.say("cat soup.txt" + " | cat" * 199), SOUP)

    def test_the_shell_keeps_no_descriptor(self) -> None:
        """After pipelines, redirections and failures, the shell has the descriptors that it started with."""
        with Conversation(self.folder) as shell:
            shell.say("true")  # from here on it is surely the shell, and not yet the child of Python
            descriptors = Path(f"/proc/{shell.process.pid}/fd")
            before = sorted(os.listdir(descriptors))
            shell.say("cat soup.txt | sort | wc -l > out")
            shell.say("cd kitchen 2> errors 3> three; cd .. > a > b")
            shell.say("cat < missing.txt | cat; cd nowhere; missing-command | cat")
            shell.say("cd . < missing.txt; cd . > out < missing.txt; > nothing")
            shell.say("cat soup.txt | sort & wait; true && false & wait")
            self.assertEqual(sorted(os.listdir(descriptors)), before)

    def test_the_child_of_a_built_in_keeps_no_pipe(self) -> None:
        """A built-in in a pipeline runs in a child that has closed what is not its own, and the reader ends."""
        with Conversation(self.folder) as shell:
            self.assertEqual(shell.say("cd kitchen | cat | cat; cat soup.txt"), SOUP)

    def test_no_zombie_stays(self) -> None:
        """A process in the background that ended is collected before the next line, and leaves no zombie."""
        with Conversation(self.folder) as shell:
            shell.say("true & false & sh -c 'exit 3' &")
            # The three have ended when they are zombies, or gone.
            wait_until(lambda: all(state == "Z" for state in children(shell.process.pid).values()))
            shell.say("true")
            # The echo that printed the mark may still be ending, and a zombie would stay.
            wait_until(lambda: children(shell.process.pid) == {})

    def test_the_whole_pipeline_is_waited_for(self) -> None:
        """The next command finds what the first one of the pipeline wrote, and not only the last."""
        result = run(CONCH, "sh -c 'seq 300000 > numbers' | true; tail -n 1 numbers\n")
        self.assertEqual(result.output, "300000\n")

    def test_programs_read_what_comes_after_their_line(self) -> None:
        """The standard input belongs to the shell and to its programs: cat gets the lines after its own."""
        result = run(CONCH, "echo first\ncat\necho this is not a command\n", "input")
        self.assertEqual(result.output, "first\necho this is not a command\n")
        with Conversation(self.folder) as shell:
            assert shell.process.stdin is not None and shell.process.stdout is not None
            shell.process.stdin.write("sh -c 'read line; echo got $line'\nthe next line\n")
            self.assertEqual(shell.process.stdout.readline(), "got the next line\n")

    def test_the_background_does_not_read_the_lines(self) -> None:
        """A program in the background gets an empty input, and the next lines are still for the shell."""
        result = run(CONCH, "cat & wait $!\necho second line\n", "input")
        self.assertEqual(result.output, "second line\n")

    def test_fork_fails(self) -> None:
        """When the system gives no more processes, the shell says so, gives 2 and goes on."""
        if os.getuid() == 0:
            self.skipTest("the limit of processes is not for root")

        def limit() -> None:
            resource.setrlimit(resource.RLIMIT_NPROC, (1, 1))

        script = Path(self.folder, "script")
        script.write_text("cat soup.txt | cat\nexit\n")
        result = subprocess.run(
            [CONCH, "script"],
            cwd=self.folder,
            env=clean_environment(ASAN_OPTIONS="detect_leaks=0"),  # it needs a process too
            capture_output=True,
            text=True,
            timeout=PATIENCE,
            preexec_fn=limit,
        )
        self.assertEqual(result.stderr, "script: 1: cannot start a process: Resource temporarily unavailable\n")
        self.assertEqual(result.returncode, 2)

    def test_a_shell_without_the_three_descriptors(self) -> None:
        """Started with no standard input, the shell does not mistake a pipe for it."""

        def close_input() -> None:
            os.close(0)

        result = subprocess.run(
            [CONCH, "-c", "cat soup.txt | cat | cat"],
            cwd=self.folder,
            env=clean_environment(),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            text=True,
            timeout=PATIENCE,
            preexec_fn=close_input,
        )
        self.assertEqual((result.returncode, result.stdout), (0, SOUP))

    def test_started_with_the_signal_of_children_ignored(self) -> None:
        """Whoever starts the shell may ignore SIGCHLD, and the statuses still arrive."""

        def ignore() -> None:
            signal.signal(signal.SIGCHLD, signal.SIG_IGN)

        with Conversation(self.folder, ignore) as shell:
            self.assertEqual(shell.say("sh -c 'exit 3'; echo $?"), "3\n")

    def test_a_process_in_the_background_outlives_an_interrupt(self) -> None:
        """Without a terminal, an interrupt of the group ends the shell and spares what is in the background."""
        with Conversation(self.folder) as shell:
            assert shell.process.stdout is not None
            # The one in the background says when it is ready, and waits for the end of the pipe that it reads.
            shell.say("mkfifo gate ready")
            shell.say("sh -c 'echo > ready; cat gate; echo survived' &")
            shell.say("cat ready")
            os.killpg(shell.process.pid, signal.SIGINT)
            self.assertEqual(shell.process.wait(timeout=PATIENCE), -signal.SIGINT)
            gate = -1

            def reader_is_there() -> bool:
                nonlocal gate
                try:
                    gate = os.open(Path(self.folder, "gate"), os.O_WRONLY | os.O_NONBLOCK)
                except OSError:  # ENXIO: nobody has the other side of the gate
                    return False
                return True

            wait_until(reader_is_there)
            os.write(gate, b"open\n")
            os.close(gate)
            self.assertEqual(shell.process.stdout.read(), "open\nsurvived\n")

    def test_long_lines(self) -> None:
        """A line of a megabyte, with 100,000 words, is read and runs."""
        words = " ".join(f"word{number:05}" for number in range(100_000))
        result = run(CONCH, f"printf '%s\\n' {words} | tail -n 1\necho {'x' * 100_000} | wc -c\n", "file")
        self.assertEqual((result.status, result.output), (0, "word99999\n100001\n"))

    def test_bytes_that_are_not_text(self) -> None:
        """A null in the middle of a line is skipped, as sh does, and other bytes go through."""
        with Conversation(self.folder) as shell:
            self.assertEqual(shell.say("ec\0ho so\0up café"), "soup café\n")


class OnItsOwn(unittest.TestCase):
    """What sh does in another way, or does not have."""

    def check(self, lines: str, status: int, output: str, errors: str, *options: str) -> None:
        with tempfile.TemporaryDirectory() as folder:
            fill(Path(folder))
            result = subprocess.run(
                [CONCH, *options, "-c", lines],
                cwd=folder,
                env=clean_environment(),
                capture_output=True,
                text=True,
                timeout=PATIENCE,
            )
        self.assertEqual((result.returncode, result.stdout, result.stderr), (status, output, errors))

    def test_refusals_run_nothing(self) -> None:
        """A line with something that the shell does not have is refused as a whole, with the status 2."""
        refusal = "conch: 1: not supported: patterns of file names; quote * ? and [ to use them as they are\n"
        self.check("echo before; echo *.txt", 2, "", refusal)

    def test_a_pattern_in_a_variable(self) -> None:
        """sh would look for files with the value of a variable, so this shell refuses it outside quotes."""
        refusal = "conch: 1: not supported: patterns of file names in a variable; write it inside double quotes\n"
        self.check("export P='*'; echo $P; echo $? \"$P\"", 0, "2 *\n", refusal)

    def test_built_ins_of_sh(self) -> None:
        """A built-in that only sh has is named as such, and ends the script."""
        self.check("read line; echo after", 2, "", "conch: 1: read: not supported: this built-in of sh\n")
        self.check("umask 0; echo after", 2, "", "conch: 1: umask: not supported: this built-in of sh\n")
        self.check("export IFS=:", 2, "", "conch: 1: export: not supported: the variable IFS\n")
        self.check("cd -P kitchen; echo $?", 0, "2\n", "conch: 1: cd: not supported: the option -P\n")
        self.check("fg; echo $?", 0, "2\n", "conch: 1: fg: there is no job control without a terminal\n")

    def test_an_empty_name(self) -> None:
        """An empty command name is not found, and sh says that it has no permission."""
        self.check('""; echo $?', 0, "127\n", "conch: 1: : not found\n")

    def test_jobs(self) -> None:
        """jobs lists what is in the background as it was typed."""
        lines = "sh -c 'cat > mark' < soup.txt | cat & wait; sleep 1000 & jobs; kill $!; wait $!; echo $?"
        self.check(
            lines,
            0,
            "[1]   Done         sh -c 'cat > mark' < soup.txt | cat\n[2] + Running      sleep 1000\n143\n",
            "Terminated\n",
        )

    def test_the_command_line(self) -> None:
        """The options of the shell itself: the help, a line of its own and what is wrong."""

        def conch(*arguments: str) -> tuple[int, str, str]:
            result = subprocess.run([CONCH, *arguments], capture_output=True, text=True, stdin=subprocess.DEVNULL)
            return result.returncode, result.stdout, result.stderr

        status, output, errors = conch("--help")
        self.assertEqual((status, errors), (0, ""))
        for word in ("--trace", "--no-color", "-c LINE", "cd, exit, export, unset, jobs, fg, bg, wait", "2>&1"):
            self.assertIn(word, output)
        self.assertEqual(conch(), (0, "", ""))
        self.assertEqual(conch("--soup"), (2, "", "conch: unknown option: --soup\nTry: conch --help\n"))
        self.assertEqual(conch("-c"), (2, "", "conch: there is no line after -c\nTry: conch --help\n"))
        self.assertEqual(conch("missing.sh"), (2, "", "conch: cannot open missing.sh\nTry: conch --help\n"))
        self.assertEqual(conch("-c", "true", "x"), (2, "", "conch: too many arguments, from x\nTry: conch --help\n"))

    def test_trace(self) -> None:
        """--trace shows the calls of each process in order: the pipe, the copies and the ends that are closed."""
        with tempfile.TemporaryDirectory() as folder:
            fill(Path(folder))
            result = subprocess.run(
                [CONCH, "--trace", "-c", "sort < soup.txt | head -n 1 > out 2>&1"],
                cwd=folder,
                env=clean_environment(),
                capture_output=True,
                text=True,
                timeout=PATIENCE,
            )
        # The lines of different processes mix in any order, so each process is looked at on its own.
        steps: dict[str, list[str]] = {}
        for line in result.stderr.splitlines():
            found = re.fullmatch(r"\[(.*?)\] +(.*)", line)
            assert found is not None, line
            steps.setdefault(found[1], []).append(found[2])
        ends = ["waitpid() says that process 1 exited with 0", "waitpid() says that process 2 exited with 0"]
        self.assertEqual(sorted(steps["shell"][-2:]), ends)
        steps["shell"] = steps["shell"][:-2]
        self.assertEqual(
            steps,
            {
                "shell": [
                    "pipe() gives 3 to read and 4 to write",
                    "fork() starts process 1",
                    "close(4)",
                    "fork() starts process 2",
                    "close(3)",
                ],
                "process 1": [
                    "close(3)",
                    "dup2(4, 1), close(4)",
                    'open("soup.txt", O_RDONLY) gives 3',
                    "dup2(3, 0), close(3)",
                    'execvp("sort")',
                ],
                "process 2": [
                    "dup2(3, 0), close(3)",
                    'open("out", O_WRONLY | O_CREAT | O_TRUNC) gives 3',
                    "dup2(3, 1), close(3)",
                    "dup2(1, 2)",
                    'execvp("head")',
                ],
            },
        )


if __name__ == "__main__":
    unittest.main()
