**English** · [Português](processes-and-descriptors.pt-BR.md)

# Processes, descriptors and pipes

Unix starts a program in two steps, one that copies a process and one that changes its program, and a process talks to
everything outside it through small numbers called descriptors. With these two ideas and half a dozen system calls, a
shell connects programs that know nothing about each other. This note explains the calls one by one, and follows a whole
command line, descriptor by descriptor.

**Before reading:** C functions and pointers, and having used a terminal.
**In this repository:** the [small Unix shell](../unix-shell/README.md), whose `--trace` option shows every step of
this note. The [socket servers](../../computer-networks/sockets/README.md) use the same `fork` to serve several
clients at a time.

## Processes: copy, change, wait

A **process** is a program that is running: its memory, the place where it is in the code, its folder, its
descriptors. The system gives it a number, the *pid*, and remembers who its parent is. Three calls do most of the
work.

- **`fork()`** makes a copy of the process that calls it. From there on there are two processes at the same line of the
  same program, with separate copies of the same memory. The only difference is the value that `fork` returned: 0 in
  the child, and the pid of the child in the parent.
- **`execvp(name, arguments)`** throws away the program of the process and loads another one in its place. The process
  is the same, with the same pid, folder and descriptors. The call returns only when it fails, as there is nobody left
  to return to.
- **`waitpid(pid, &status, 0)`** waits until a child ends, and gives its status.

```c
pid_t pid = fork();
if (pid == 0) {                       // the child
    execvp(arguments[0], arguments);
    perror(arguments[0]);             // only if execvp() failed
    _exit(127);
}
waitpid(pid, &status, 0);             // the parent
```

```mermaid
sequenceDiagram
    participant S as shell
    participant C as child
    S->>C: fork(): a copy of the shell
    Note over C: still the code of the shell
    C->>C: execvp("sort"): now it is sort
    S->>S: waitpid(): sleeps
    C-->>S: exit(0): the status
    Note over S: $? is 0
```

Why two calls, when other systems have one that does everything? Because of the moment between them. The child is
already another process, and still runs the code of the shell: it can open files, change its descriptors, its folder
and its group, with ordinary calls, and the shell is not touched. Then `execvp` keeps all of it for the new program.

### The status, and the child that ended and stays

A process ends when it calls `exit` or when a signal ends it. `waitpid` tells which of the two, and the shell turns
it into one number, `$?`:

| What happened | `$?` |
|---|---|
| the program called `exit(n)` | $n$, from 0 to 255; 0 is a success |
| signal $s$ ended it | $128 + s$: 130 for Ctrl-C, whose signal is 2 |
| `execvp` did not find the program | 127 |
| `execvp` found it, and it cannot run | 126 |

A child that ended still takes a line in the table of processes, with its status, until its parent asks for it. Such
a process is a **zombie**: it uses no memory and no processor, and it cannot be killed, because it is already dead.
A parent that never calls `waitpid` fills the table. If the parent ends first, process 1 adopts the children and
waits for them.

### Why `cd` cannot be a program

The folder belongs to the process. A program called `cd` would run in a child, change the folder of the child, and
end; the shell would be where it was. So the shell calls `chdir` by itself. The same goes for whatever changes the
shell: `exit`, the variables, the list of jobs. These are the **built-ins**.

## Descriptors: three tables

A **descriptor** is an index in a table that each process has. `open` takes the smallest free index and returns it. By
agreement, 0 is the input of a program, 1 is its output and 2 is for its errors.

The table of a process points to the **open files** of the system, where the position of the next read or write is, and
these point to the files themselves:

```mermaid
flowchart LR
    subgraph P["process: descriptors"]
        D0["0"]
        D1["1"]
        D2["2"]
    end
    subgraph O["system: open files"]
        T["terminal"]
        F["list.txt, position 34"]
    end
    subgraph D["files"]
        FT["/dev/pts/0"]
        FF["list.txt"]
    end
    D0 --> T
    D1 --> F
    D2 --> T
    T --> FT
    F --> FF
```

- `fork` copies the first table. Parent and child then point to the *same* open files, and share the position: when one
  of them reads, the other goes on from where it stopped.
- `execvp` keeps the first table, except for the descriptors marked with `FD_CLOEXEC`, which it closes.
- **`dup2(a, b)`** makes index $b$ point to where $a$ points, after closing what $b$ was. Both then point to the
  same open file.
- `close(a)` frees the index $a$. The open file itself goes away when no index of any process points to it.

### Redirection

For `uniq > list.txt`, the child does three things between `fork` and `execvp`:

| Step | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| after `fork` | terminal | terminal | terminal | |
| `open("list.txt", O_WRONLY \| O_CREAT \| O_TRUNC, 0666)` gives 3 | terminal | terminal | terminal | list.txt |
| `dup2(3, 1)` | terminal | list.txt | terminal | list.txt |
| `close(3)` | terminal | list.txt | terminal | |

`uniq` writes to 1, as it always does, and never learns that 1 is a file. `>>` is the same with `O_APPEND` in the
place of `O_TRUNC`, and every write then goes to the end of the file; `<` opens for reading, and copies to 0.

The order matters when there are several. `> all.txt 2>&1` first points 1 to the file, and then `dup2(1, 2)` points
2 to where 1 points: the file. `2>&1 > all.txt` copies first, when 1 is still the terminal, and the errors stay
there.

## Pipes

**`pipe(ends)`** makes a queue of bytes inside the system, with two descriptors: what is written to `ends[1]` is
read from `ends[0]`. A pipe has no name, so the only way to share one is to make it and then call `fork`.

Three rules make a pipeline work without any of the programs knowing about it:

1. Reading from an empty pipe waits, as long as **some process has the writing end open**.
2. Reading from an empty pipe whose writing end nobody has open returns 0, the end of the file.
3. Writing to a full pipe waits for somebody to read, and writing to a pipe whose reading end nobody has open ends
   the writer, with the signal SIGPIPE.

Rule 3 is why `yes | head -n 2` ends, although `yes` writes forever. Rule 1 is behind the most common mistake with
pipes, below.

### Worked example

`sort < guests.txt | uniq > list.txt`, as the shell does it. Each row is the table of a process after the step; T is the
terminal, R and W are the two ends of the pipe.

| Who | Step | 0 | 1 | 3 | 4 |
|---|---|---|---|---|---|
| shell | `pipe()` gives 3 and 4 | T | T | R | W |
| child 1 | born from `fork` | T | T | R | W |
| shell | `close(4)`: only child 1 writes | T | T | R | |
| child 1 | `close(3)`: it will not read | T | T | | W |
| child 1 | `dup2(4, 1)`, `close(4)` | T | W | | |
| child 1 | `open("guests.txt")` gives 3, `dup2(3, 0)`, `close(3)` | guests.txt | W | | |
| child 1 | `execvp("sort")` | guests.txt | W | | |
| child 2 | born from `fork`, after the shell closed 4 | T | T | R | |
| shell | `close(3)` | T | T | | |
| child 2 | `dup2(3, 0)`, `close(3)` | R | T | | |
| child 2 | `open("list.txt")` gives 3, `dup2(3, 1)`, `close(3)` | R | list.txt | | |
| child 2 | `execvp("uniq")` | R | list.txt | | |
| shell | `waitpid` twice | T | T | | |

```mermaid
flowchart LR
    G[guests.txt] -->|0| S[sort]
    S -->|1| P([pipe])
    P -->|0| U[uniq]
    U -->|1| L[list.txt]
```

When `sort` ends, its copy of W goes with it, and it was the last one. `uniq` reads what is left in the pipe, then
gets the end of the file, and ends too.

The shell shows the same steps of the real calls, where each process has its own order and the lines of different
ones mix:

```text
$ build/conch --trace -c 'sort < guests.txt | uniq > list.txt'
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
[process 2] open("list.txt", O_WRONLY | O_CREAT | O_TRUNC) gives 3
[process 2] dup2(3, 1), close(3)
[process 2] execvp("uniq")
[shell]     waitpid() says that process 1 exited with 0
[shell]     waitpid() says that process 2 exited with 0
$ cat list.txt
Ada the armadillo
Brutus the snail
Olga the octopus
```

### In the code

`start_pipeline` in [run.c](../unix-shell/run.c) makes the pipes one at a time. The variable `input` carries the
reading end from one command to the next, so the shell never has more than three ends open, and a pipeline of 200
commands needs as few descriptors as one of three.

## Groups, signals and the terminal

A **signal** is a number that the system delivers to a process. Each process says what to do with each one: the
default action, which often ends it, nothing, or a function of its own, called a handler. `fork` copies these
choices. `execvp` keeps "nothing" and turns the handlers back to the default, as the functions are gone.

Ctrl-C does not talk to a program. The terminal sees the key and sends SIGINT to every process of a **process
group**, the one in its *foreground*. A shell that is in the same group as its programs would end with them. So a
shell with job control:

1. ignores or handles the signals of the keys;
2. puts each pipeline in a group of its own, with `setpgid`, and gives it the terminal, with `tcsetpgrp`;
3. in the child, before `execvp`, puts the signals back to what they were;
4. waits, and takes the terminal back.

| Key | Signal | What it does by default | What the shell does |
|---|---|---|---|
| Ctrl-C | SIGINT (2) | ends the process | shows a new prompt |
| Ctrl-\ | SIGQUIT (3) | ends it, and writes a copy of its memory | ignores it |
| Ctrl-Z | SIGTSTP (20 on Linux) | stops it, until SIGCONT | ignores it, and hears from `waitpid` that the job stopped |
| Ctrl-D | none: an empty read, the end of the file | | leaves |

Whatever is in the background is in another group. It gets no signal from the keys, and if it tries to read the
terminal, the system stops it with SIGTTIN, so that two programs do not fight for what is typed. `fg` gives it the
terminal and sends SIGCONT.

Two races hide here, and both have a classic answer:

- *Who calls `setpgid`, the parent or the child?* If only the child does, the shell may give the terminal to a group
  that does not exist yet. If only the parent does, the program may start before it has the terminal. Both call it,
  and the second call changes nothing.
- *What if Ctrl-C comes right before the shell starts to wait for a line?* The handler runs, and then the shell
  sleeps as if nothing had happened. `pselect` takes a set of signals to let in only while it sleeps, and does both
  in one step.

## Common mistakes

- **A writing end left open.** The last program of the pipeline waits forever, for an end that does not come. Look
  at who still has the end: often it is the shell itself, or a sibling that was born while the shell had it. On
  Linux, `ls -l /proc/PID/fd` shows it.
- **Waiting for the first command before starting the second.** It works while the output fits in the pipe (64 KB on
  Linux, by default) and then both wait for each other. Start them all, and only then wait.
- **`exit` in a child after a failed `execvp`.** The child has a copy of the buffers of `printf` that were not
  written yet, and `exit` writes them again. `_exit` does not.
- **`dup2` without `close`.** The program gets one more descriptor than it knows about, and if it is the end of a
  pipe, see the first item.
- **Forgetting that a child may have ended or stopped in between.** `waitpid(-1, ...)` returns any child, not the
  one expected. Write the news down, whoever it is about.

## Check yourself

1. How many processes does `cat a | sort | uniq > b` start? How many pipes, and how many calls to `close` does the
   shell make?
2. What does `sh -c 'echo out; echo error >&2' 2>&1 > file` leave in the file, and what on the screen? Try it in
   `conch --trace`.
3. Why does `cd samples | cat` not change the folder of the shell?
4. Take `close_end(ends[1])` out of `start_pipeline`, build and run `cat guests.txt | cat`. Who has the writing end?
   Which rule of pipes keeps the second `cat` waiting?
5. What would Ctrl-C do if the shell did not call `setpgid`?

## References

The ISBNs, the DOI and the addresses, and where each entry was checked, are in the
[operating systems references](../../docs/references/operating-systems.md).

- RITCHIE, D. M.; THOMPSON, K. The UNIX time-sharing system. Communications of the ACM, 17(7), 365–375, 1974. For
  `fork`, `execute`, pipes and the shell, described by who made them.
- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010. For processes
  and the communication between them.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010. For processes, and for how Unix
  does it.
- THE OPEN GROUP; IEEE. The Open Group Base Specifications Issue 8 (IEEE Std 1003.1-2024). For what each call
  promises, and for what a shell has to do.
