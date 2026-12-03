**English** · [Português](README.pt-BR.md)

# A small Unix shell

`conch` is a shell: it reads a command line, starts the programs that it names, connects them with pipes and files,
waits for them and reports how they ended. It is small enough to be read in one sitting, and what it does with
processes and descriptors can be watched as it happens. A line either does the same as in `sh` or is refused with a
message, with the few differences that are listed below.

| | |
|---|---|
| Area | [Operating systems](../README.md) |
| Language and tools | C (C11 and POSIX), GCC, Make, AddressSanitizer, clang-format; Python for the tests and the demo |
| Runs in | `c-cpp` |

## What it asks

Write a shell in C that runs programs with the system calls of Unix:

- split a command line into commands, arguments and operators;
- run programs with `fork`, `execvp` and `waitpid`, and report the exit status;
- the built-ins `cd` and `exit`;
- redirection of the input and the output with `<`, `>` and `>>`;
- pipelines of any length, with `pipe` and `dup2`;
- Ctrl-C that stops the running command and not the shell.

## Contents

| File | What it holds |
|---|---|
| [run.h](run.h), [run.c](run.c) | `fork`, `execvp`, `pipe`, `dup2` and the redirections: the heart of the shell |
| [jobs.h](jobs.h), [jobs.c](jobs.c) | `waitpid`, the list of jobs, the signals and who has the terminal |
| [builtins.h](builtins.h), [builtins.c](builtins.c) | `cd`, `exit`, `export`, `unset`, `jobs`, `fg`, `bg` and `wait` |
| [parse.h](parse.h), [parse.c](parse.c) | from the text of a line to commands, with the grammar at the top |
| [expand.h](expand.h), [expand.c](expand.c) | quotes and variables |
| [main.c](main.c) | the options, the prompt and the loop that reads lines |
| [shell.h](shell.h), [support.h](support.h), [support.c](support.c) | the state of the shell, memory, messages and `--trace` |
| [samples/](samples/) | a guest list, and a script that `sh` also runs |
| [terminal.py](terminal.py), [demo.py](demo.py) | a person at a terminal, played by Python, and the scripted session of `./run ... demo` |
| [tests/](tests/) | the tests, and the lines that are compared with `sh` |

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run operating-systems/unix-shell test     # build, check the format and run the tests
./run operating-systems/unix-shell run      # open the shell; Ctrl-D leaves
./run operating-systems/unix-shell run --trace -c 'sort samples/guests.txt | uniq'
./run operating-systems/unix-shell demo     # a scripted session, without input
./run operating-systems/unix-shell shell    # bash in the same image, where build/conch runs
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The shell starts in this folder, and what is typed in it
is real: `rm` there removes files of the clone. Inside the container there is nothing else of your machine, and no
network.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc` and `make`; `clang-format` and Python 3.10 or newer for the tests, where `/bin/sh` is `dash` | `make && build/conch`, and `make test` |
| macOS | the Xcode command line tools | `make && build/conch` |
| Windows | WSL, with the Linux requirements | the Linux commands |

The commands were checked on Linux, inside the container, and not on macOS or Windows. `make test` is not expected to
pass on macOS, which has no `/proc` and another `sh`.

### Options

| Command | What it does |
|---|---|
| `conch` | reads lines from standard input; on a terminal, shows a prompt and controls jobs |
| `conch FILE` | reads them from a file |
| `conch -c LINE` | runs the line |
| `--trace` | writes each system call that starts, connects or waits for a process |
| `--no-color` | no colours in the prompt; the `NO_COLOR` variable does the same |
| `--help` | the options, and what a line may have |

### Example

The prompt shows the folder and, when it is not zero, the last exit status.

```text
conch:party$ sort guests.txt | uniq | wc -l
3
conch:party$ hire-a-dj || echo 'Brutus will sing'
conch: 2: hire-a-dj: not found
Brutus will sing
conch:party$ cat missing.txt
cat: missing.txt: No such file or directory
conch:party [1]$ sh -c 'echo waiting for the cake; exec cat'
waiting for the cake
^C
conch:party [130]$ echo still here > out.txt; cat out.txt
still here
```

## What a line may have

```text
program     = { sequence ( ";" | "&" | newline ) }        "&" leaves the sequence in the background
sequence    = pipeline { ( "&&" | "||" ) pipeline }
pipeline    = command { "|" command }
command     = { word | redirection }                      at least one
redirection = [ digit ] ( "<" | ">" | ">>" ) word  |  [ digit ] ( "<&" | ">&" ) digit
```

A word may have `'single'` and `"double"` quotes, backslashes, and the variables `$NAME`, `${NAME}`, `$?`, `$$` and
`$!`; the value of a variable outside double quotes is cut at its blanks. `#` starts a comment. A line goes on in the
next one after a backslash, inside quotes, and after `|`, `&&` and `||`.

**Refused, with the status 2 and before anything of the line runs:** patterns of file names (`*`, `?`, `[...]`),
`~`, `$(...)`, backquotes and arithmetic, `${NAME:-word}` and its relatives, `$1`, `$@` and the other parameters of
scripts, `NAME=value` without `export`, `if`, `for`, `while`, `until`, `case`, `!`, `{ }`, parentheses and
functions, `<<`, `<>`, `>|` and `>&-`. The built-ins that only `sh` has, such as `read`, `set`, `trap` and `exec`,
are refused when they would run. So is a variable outside double quotes whose value has a pattern, because `sh`
would look for files with it.

**Accepted, and not exactly as in `sh`:**

- `echo`, `printf`, `test`, `pwd`, `kill` and `true` are the programs of the system and not built-ins. The `echo` of
  `dash` turns `\n` into a line end and the program does not; `kill` does not know `%1`.
- Every variable is in the environment, and the ones that `sh` keeps for itself, such as `IFS` and `PS1`, cannot be set.
- `cd` follows links: after `cd link`, `$PWD` is the folder that the link points to. `CDPATH` is not used.
- `fg` and `bg` exist only at a terminal, and the list of `jobs` has a format of its own.
- An empty command name, `""`, is `not found`; `dash` says `Permission denied`. Both give 127.

## What each feature does with processes and descriptors

A descriptor is a number that a process uses for something open: 0 is its input, 1 its output and 2 its errors. A child
made by `fork` gets copies of all of them, and `execvp` changes the program and keeps them. Everything below follows
from those two facts. The [concept note](../notes/processes-and-descriptors.md) explains them from the beginning.

| Feature | Steps |
|---|---|
| A program | `fork`; the child calls `execvp`, and the shell `waitpid`, which gives the status and lets the system forget the child |
| The status | `waitpid` says if the child called `exit` or a signal ended it: `$?` is the number of `exit`, or 128 plus that of the signal. When `execvp` fails, the child still exists, and ends with 127 (not found) or 126 (found, and it does not run) |
| `cd` and `exit` | run in the shell. The folder belongs to a process: a child that changed its own folder would leave that of the shell as it was. In a pipeline they run in a child, as in `sh`, and `cd x \| cat` moves nobody |
| `<`, `>` and `>>` | in the child, between `fork` and `execvp`: `open` gives a new descriptor, `dup2` copies it over 0 or 1, and `close` drops the first copy. The program does not know that its output is a file |
| `2>&1` | `dup2(1, 2)`. The redirections go from left to right, so `> file 2>&1` sends both to the file, and `2>&1 > file` only the output |
| A redirection of a built-in | in the shell itself, which copies the descriptors to numbers from 10 up before and puts them back afterwards |
| `a \| b \| c` | for each command but the last, `pipe` makes two ends; the child puts the writing end at 1 and the next child the reading end at 0. The shell closes its own copies as soon as each child has its own |
| `a &` | the same, without `waitpid` right away. Before each prompt, the shell asks for the ones that ended, with `WNOHANG`, and so no zombie stays. At a terminal, the background is another group; in a script, its input is `/dev/null` and Ctrl-C does not end it |
| `a && b &` | a child of the shell goes on as a shell, because somebody has to wait for `a` before `b` |
| Ctrl-C | the terminal sends SIGINT to the group of processes in its foreground. Each job gets a group of its own with `setpgid`, and the terminal with `tcsetpgrp`; the shell takes it back after `waitpid`. At the prompt, the shell catches the signal and shows a new prompt |
| Ctrl-Z, `fg` and `bg` | SIGTSTP stops the group, `waitpid` with `WUNTRACED` tells the shell, and SIGCONT continues it, with the terminal or without it |

`--trace` shows the steps as they happen. Each line starts with who made the call; what different processes write
may mix in another order, and the order of each one is always the same.

```text
$ build/conch --trace -c 'sort < guests.txt | head -n 1 > first.txt'
[shell]     pipe() gives 3 to read and 4 to write
[shell]     fork() starts process 1
[shell]     close(4)
[process 1] close(3)
[process 1] dup2(4, 1), close(4)
[process 1] open("guests.txt", O_RDONLY) gives 3
[process 1] dup2(3, 0), close(3)
[process 1] execvp("sort")
[shell]     fork() starts process 2
[shell]     close(3)
[process 2] dup2(3, 0), close(3)
[process 2] open("first.txt", O_WRONLY | O_CREAT | O_TRUNC) gives 3
[process 2] dup2(3, 1), close(3)
[process 2] execvp("head")
[shell]     waitpid() says that process 1 exited with 0
[shell]     waitpid() says that process 2 exited with 0
```

The two `close(4)` are what lets the pipeline end. A reader gets the end of the file when nobody has the writing end
open, and the shell is somebody: if it kept its copy of descriptor 4, `head` would be fine here, as it leaves after
one line, and `cat` in its place would wait forever.

## Concepts

- **`fork` and `execvp`.** One call copies the process, the other changes the program of a process. Between the two
  there is a moment in which the child still runs the code of the shell, and that is where every redirection
  happens.
- **The list of jobs.** One job for each pipeline, with the state of each process. All waiting goes through
  `waitpid(-1, ...)`, which takes whoever changed, so a job that ends while the shell waits for another is not missed.
- **Two calls for one fact.** The parent and the child both call `setpgid` and `tcsetpgrp`, because nobody knows
  which of them runs first, and the program must not start before its group has the terminal.
- **Signals at the right moment.** SIGINT and SIGCHLD are blocked and arrive only inside `pselect` and `sigsuspend`,
  which open the door and go to sleep in one step. A Ctrl-C between the prompt and the wait would be missed
  otherwise.
- **The input is shared.** The shell reads its lines one character at a time, because the programs that it starts
  read from the same place: `cat` in a script that comes from a pipe gets the lines after its own.

The full explanation is in [processes, descriptors and pipes](../notes/processes-and-descriptors.md).

## Tests

`tests/run-tests.sh`, which `make test` runs after the build, checks:

- the format of the sources, with the `.clang-format` of the repository;
- the parser and the expansion of words on their own, in [tests/unit_tests.c](tests/unit_tests.c), with everything
  that is refused;
- the same lines in `sh` (`dash`, in the image) and in `conch`, each in a new folder with the same files: the
  output, the errors, the exit status and the files left must be the same.
  [tests/same-as-sh.txt](tests/same-as-sh.txt) has the cases, each with a sentence, and each one runs as an
  argument, as a file and from standard input. Then 300 scripts made from the grammar by a generator with fixed
  seeds do the same;
- the classic mistakes, in [tests/test_processes.py](tests/test_processes.py): a pipeline of 200 commands with few
  descriptors, descriptors that stay open in the shell or in a child, zombies, a `fork` that fails, a line of a
  megabyte, a shell started without standard input;
- a session at a pseudoterminal, in [tests/test_terminal.py](tests/test_terminal.py): Ctrl-C, Ctrl-Z and Ctrl-D with a
  program in the foreground, in the background and at the prompt, and who has the terminal after each one;
- the sessions shown in this file and in the concept note;
- the demo, which must play to its end.

All but the demo and the sessions run the programs built with AddressSanitizer and UndefinedBehaviorSanitizer. No
test waits for a fixed time: each one waits for something to happen, and gives up after two minutes.

```sh
./run operating-systems/unix-shell test
```

A failure in the comparison shows the lines and a `diff` between the two shells.

## Limitations

- It is a part of the language of `sh`, listed above, and it is not a login shell or a replacement for `/bin/sh`.
- No history and no editing beyond what the terminal does by itself, which is to erase.
- At a terminal, `> fifo` without a command, or with a built-in, waits inside the shell until somebody opens the
  other side, and Ctrl-C does not end that wait.
- The modes of the terminal of a stopped program, such as an editor, are not kept for `fg`; the program has to set them
  again when it continues.
- A script keeps the statuses of the jobs in the background until it ends or lists them, so one that starts millions
  of them uses more and more memory.
- The numbers of signals and some messages come from the system, and the tests expect those of Linux.

## Beyond the assignment

- `--trace`, which shows each call: `build/conch --trace -c 'sort samples/guests.txt | uniq'`.
- Background jobs with `&`, and `jobs`, `fg`, `bg`, `wait` and Ctrl-Z, with the terminal handed from one group to
  another.
- `&&`, `||`, `;`, comments and lines that go on in the next one.
- Variables of the environment, with `export` and `unset`, and the same cutting at blanks as in `sh`.
- Redirection of any descriptor from 0 to 9, and `2>&1`.
- Scripts, such as [samples/party.sh](samples/party.sh): `cd samples && ../build/conch party.sh`.

## References

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- RITCHIE, D. M.; THOMPSON, K. The UNIX time-sharing system. Communications of the ACM, 17(7), 365–375, 1974.
- THE OPEN GROUP; IEEE. The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024): Shell Command Language,
  and the pages of the system calls.

Where and when each entry was checked is in the
[operating systems references](../../docs/references/operating-systems.md).
