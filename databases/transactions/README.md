**English** · [Português](README.pt-BR.md)

# Transactions

A small transaction engine in Python: an undo/redo log with checkpoints that repairs the database after a crash, and strict
two-phase locking for transactions at the same time. Every scenario is a text file that can be played again, and the program
shows each record of the log, each block that moves and each lock, in the order in which they happen.

| | |
|---|---|
| Area | [Databases](../README.md) |
| Language and tools | Python 3 with the standard library only; `unittest` and ruff |
| Runs in | `python` |

Python fits because what matters here is the order of the events and the state after each one, and the same code that runs a
scenario can also run it thousands of times, with a crash in a different place each time.

## What it asks

- A key-value database with transactions: begin, read, write, commit and abort.
- A log with the old and the new value of each change, written before the change goes to the disk, and checkpoints.
- A recovery that repeats the committed work and undoes the unfinished one, from the last checkpoint.
- Crashes at chosen points, with the state before and after the recovery.
- A lock manager with shared and exclusive locks, under strict two-phase locking.
- Schedules that two-phase locking allows and blocks, and a deadlock with its detection.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run databases/transactions test                          # ruff, the unit tests and the runs of the command line
./run databases/transactions demo                          # play a scripted session, without input
./run databases/transactions run                           # list the scenarios
./run databases/transactions run run crash-and-recovery    # play one of them
./run databases/transactions run shell                     # type the lines of a scenario one by one
./run databases/transactions run crash-test                # crash a workload at every point
./run databases/transactions shell                         # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

| Command | What it does |
|---|---|
| `list` | the scenarios of [`scenarios/`](scenarios); also what happens without a command |
| `run <scenario>` | plays a scenario, by its name or from a file |
| `shell` | reads the lines from the terminal; `help` lists them |
| `crash-test [scenario]` | crashes a workload before each operation on the disk, recovers and checks; `--all` shows every crash, and `--break <rule>` does without one of the rules |
| `schedule "r1(A) w2(A) c1 c2"` | says if a schedule is conflict-serialisable, and runs it with locks |
| `census "r1(A) w1(A) r2(A) w2(A)"` | runs every way to mix the transactions of a schedule, and counts |
| `costs` | measures the recovery with and without checkpoints |

`--no-color`, before the command, and the `NO_COLOR` variable turn the colours off.

### Natively

In this folder:

| System | Requirements | Run |
|---|---|---|
| Linux | Python 3.13 or newer; `ruff` for the tests | `python3 -m transactions`, `sh demo.sh`, `sh tests/run-tests.sh` |
| macOS | the same | the same |
| Windows | the same, in WSL | the same |

The scripts call `python`, which has to be Python 3. These commands were checked inside the container, with Python 3.14, and
the unit tests also with Python 3.13; none of them on a native install.

### Example

Part of `run crash-and-recovery`. A line with `log` is a record as it is written, with its position, and a line with `disk` is
what moved:

```text
$ ./run databases/transactions run run crash-and-recovery
T2 begin
    log   264  <T2 start>
T2 read A  -> 70
T2 write A = A - 50  -> 20
    log   312  <T2, A, 70, 20>
The block of A goes to the disk with a change of T2, which did not commit. The record goes first.
write back A
    disk: flush the log, write the block of A
...
CRASH: the memory is gone, and so are 0 bytes of the log; blocks that arrived: A
...
recovery: read 6 records, from position 0
  committed: T1
  unfinished: T2
  redo     48  <T1, A, 100, 70>
  redo    132  <T1, B, 50, 80>
  redo    312  <T2, A, 70, 20>
  undo    312  <T2, A, 70, 20>
  changes repeated: 3, undone: 1. A checkpoint ends it.
```

### Writing a scenario

```text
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
```

## The disk, and what a crash takes

A simulated crash is only worth something if it loses what a real one would lose. [`transactions/disk.py`](transactions/disk.py)
keeps the log and the blocks as bytes, each of them in two places: what is **safe**, and what is **on its way**, as in the
cache of an operating system. Writing puts bytes on their way. Only a flush of the log, or a sync of the blocks, makes them
safe.

A crash throws the whole engine away: the buffer, the locks, the list of transactions. The next one starts from a new disk, made
of what was safe and of a **part** of what was on its way. The part is an argument: nothing, some of the blocks without the
others, or the beginning of the log, up to the middle of a record. Nothing else goes from one engine to the next.

What is assumed: a block is written whole or not at all, and so is the small record that says where the last checkpoint is.

## Concepts

### The log

Each record is a line with a checksum, and its position in bytes is its name. The program shows the records in the notation of the
textbooks:

| Record | Meaning |
|---|---|
| `<T1 start>`, `<T1 commit>` | the first and the last one of a transaction |
| `<T1, A, 100, 70>` | T1 changed A from 100 to 70. The old value undoes it, and the new one redoes it |
| `<T1, A, 100, undoes 48>` | the change at position 48 was taken back |
| `<T1 abort>` | everything that T1 did was taken back |
| `<checkpoint start, active: T2>`, `<checkpoint end, of 309>` | between them, the blocks that had changes went to the disk |

A block may go to the disk before its transaction commits ("steal"), and may stay in memory after it ("no force"). Three rules make
that safe:

1. **Write-ahead.** Before a block goes to the disk, the log is safe up to the last change of that block.
2. **Force at commit.** A commit is answered after its record is safe.
3. **Checkpoint.** It ends after the blocks that had changes when it started are safe, and then its place is written.

### The recovery

```mermaid
flowchart LR
    A["analysis<br/>from the last checkpoint on:<br/>who did not end?"] --> R["redo<br/>forwards: repeat every change,<br/>of every transaction"] --> U["undo<br/>backwards: take back the changes<br/>of those that did not end"] --> C["checkpoint"]
```

The redo repeats also what did not commit, and what was undone before the crash. After it, the memory is as it was at the crash, so
the undo has only to do what an abort would have done. Each undoing goes to the log. When the recovery itself crashes, the next one
repeats the undoings too, and goes on from there.

### Two-phase locking

A transaction needs a shared lock (S) to read a key and an exclusive one (X) to write it. Only S goes with S. Once it gives up a lock, it
cannot get another one. Here every lock is kept until the commit or the abort, which is the strict form, and nobody sees a change that
may still be undone.

A request that cannot be served waits in the queue of its key, first come first served. Who waits for whom is a graph, and a cycle in it
is a **deadlock**. The program looks for one each time that somebody starts to wait, and aborts the youngest transaction of the cycle.

Nothing runs at the same time for real. The order of the steps comes from the scenario, the next steps of who waits are kept, and the
same scenario always gives the same output.

The full explanation is in [transactions, recovery and locks](../notes/transactions-and-recovery.md).

### The files

| File | What it has |
|---|---|
| [`transactions/records.py`](transactions/records.py) | the records, and how they become bytes |
| [`transactions/disk.py`](transactions/disk.py) | the disk that can crash |
| [`transactions/engine.py`](transactions/engine.py) | the buffer, the transactions and the checkpoints |
| [`transactions/recovery.py`](transactions/recovery.py) | analysis, redo and undo |
| [`transactions/locks.py`](transactions/locks.py), [`scheduler.py`](transactions/scheduler.py) | the locks, and who goes on when |
| [`transactions/schedule.py`](transactions/schedule.py), [`interleave.py`](transactions/interleave.py) | conflicts and serial orders; every way to mix some transactions |
| [`transactions/crashes.py`](transactions/crashes.py), [`costs.py`](transactions/costs.py) | the crashes at every point, and the measurement |
| [`transactions/scenario.py`](transactions/scenario.py), [`view.py`](transactions/view.py), [`cli.py`](transactions/cli.py) | the scenarios, what is shown, and the commands |

## The scenarios, as walk-throughs

| Scenario | What to look for |
|---|---|
| [crash-and-recovery](scenarios/crash-and-recovery.txt) | After the crash, the disk has a change of T2, which did not commit, and misses the changes of T1, which did. The redo brings A to 20, as it was in memory, and the undo to 70. |
| [checkpoint](scenarios/checkpoint.txt) | The recovery reads from position 179, the start of T2, because the checkpoint found T2 active. It redoes from 309, the checkpoint. The changes of T1 are not even read. |
| [torn-log](scenarios/torn-log.txt) | 50 bytes of a record of T3 are on the disk. Their checksum is wrong, and they are cut. |
| [rollback](scenarios/rollback.txt) | T1 gave up, and then T2 changed A and committed. The recovery repeats both, in order. If it took back the changes of T1 at the end, because T1 did not commit, A would lose the 5 of T2. |
| [lost-update](scenarios/lost-update.txt) | Without locks, both customers read 10. The graph of conflicts has T1 -> T2 and T2 -> T1, a cycle: no order of the two gives this result. |
| [locks](scenarios/locks.txt) | T2 waits for the lock of T1. Its next step is kept for later, and both happen when T1 commits. |
| [deadlock](scenarios/deadlock.txt) | Each transaction has the key that the other one wants. T2, the youngest, is undone, T1 goes on at once, and T3 does again what T2 wanted. |

## Crashing at every point

`crash-test` plays [a workload](scenarios/workload.txt) with six transactions, one of which gives up, one waits for another, and one never
ends, with two checkpoints and only two blocks of memory. It crashes just before each operation on the disk: each record that goes
to the log, each flush, block, sync and place of a checkpoint. For each of them, it recovers once for each part of what was on its way that
may survive.

The right answer does not come from the log. The workload runs once without a crash, and the values after each commit are kept. After a
crash, the database has to be as it was after as many commits as there are commit records, and no commit that was answered may be
missing.

| Engine | Points | Crashes | Ended wrong |
|---|---:|---:|---:|
| with the three rules | 60 | 263 | 0 |
| `--break write-ahead` | 55 | 278 | 27, with changes of transactions that did not commit |
| `--break force-at-commit` | 58 | 243 | 24, with commits that were answered and are gone |
| `--break sync-at-checkpoint` | 58 | 303 | 49, with old values that the recovery did not repair |

The last three lines say that the test can fail: the disk does lose what was not safe.

## Tests

`sh tests/run-tests.sh` runs ruff, the unit tests and the commands above, whose output is compared with `tests/expected/`.

- `test_recovery.py`: the crashes at every point, as above, in every scenario and in 100 random workloads with waits, deadlocks, undone
  transactions and blocks written too early. A crash at every point of every recovery. The log cut at each of its bytes. A recovery that
  crashes many times and undoes each change once. Each rule, broken on purpose.
- `test_schedules.py`: the serial order compared with the definition, by trying every order of the transactions of 3000 random schedules.
  Two-phase locking on every way to mix five sets of transactions and on 3000 random schedules: what is done is always
  conflict-serialisable, and nobody reads or changes what an unfinished transaction changed. The values at the end are those of the
  transactions one after the other, in the order of their commits.
- `test_locks.py`, `test_records.py`, `test_scenarios.py`: the queues and the cycles, the bytes of the log, and what a wrong line says.

```sh
./run databases/transactions test
```

A failure shows the difference from the expected output, or the crash that ended wrong: its point, the operation and what was kept.
`sh tests/run-tests.sh --record` writes the expected files again.

## Limitations

- The disk is in memory. A scenario starts from nothing, and the program writes no database to a real file.
- A block holds one key. With many keys in a page, the write-ahead rule needs the position of the last change of the page, and a lock of a
  key would not be a lock of its block.
- The log only grows. The program knows from where a recovery reads, and does not cut what is before.
- The locks are on keys. There are no ranges and no tables, so a key that another transaction creates is not seen as a conflict with a
  count (a "phantom").
- The victim of a deadlock is not started again by the program, and one that is always the youngest could lose every time.
- A recovery that crashes before the end of its redo starts it again from the beginning, so one that always crashes there never ends.
- Values are whole numbers and texts, and a transaction computes with `+`, `-` and `*`.

## Beyond the assignment

- **A crash at every point**, and the same with a rule missing: `crash-test --break write-ahead`.
- **The log, the blocks and the lock table step by step**: `run`, and `shell` with a scenario of your own.
- **A census of every way to mix some transactions.** For two transfers, `census "r1(A) w1(A) r1(B) w1(B) r2(A) w2(A) r2(B) w2(B)"`,
  56 of the 252 schedules are conflict-serialisable, and strict two-phase locking does only 2 of them in the order in which they are asked.
  In the others something waits or is undone, and none of the 252 ends wrong.
- **The recovery measured.** 999 transactions with two changes each, and a crash in the next one:

  | Checkpoint | Records read | Changes repeated | Blocks moved by the recovery | Blocks written before the crash |
  |---|---:|---:|---:|---:|
  | never | 3,998 | 1,999 | 3,198 | 1,579 |
  | every 500 | 2,000 | 999 | 1,564 | 1,582 |
  | every 100 | 400 | 199 | 310 | 1,596 |
  | every 20 | 80 | 39 | 64 | 1,689 |
  | every 5 | 20 | 9 | 14 | 1,910 |

  These are the worst moments to crash, just before the next checkpoint. With a checkpoint every 5 transactions, the recovery
  reads 200 times fewer records, and a fifth more blocks are written before it.

## Related works

The [DBMS simulator](../dbms-simulator/README.md) has the pages and the index of a database, without a log: a change that stops in the
middle leaves its files in disagreement. This work has what it would need. The four conditions of a deadlock, with threads, are in
[synchronising threads](../../operating-systems/notes/synchronisation.md).

## References

- SILBERSCHATZ, A.; KORTH, H. F.; SUDARSHAN, S. Sistema de banco de dados. 5. ed. Elsevier, 2006.
- GARCIA-MOLINA, H.; ULLMAN, J. D.; WIDOM, J. Database systems: the complete book. 2nd ed. Pearson Prentice Hall, 2009.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008.
- HAERDER, T.; REUTER, A. Principles of transaction-oriented database recovery. ACM Computing Surveys, 15(4), 1983.
- MOHAN, C. et al. ARIES: a transaction recovery method supporting fine-granularity locking and partial rollbacks using write-ahead
  logging. ACM Transactions on Database Systems, 17(1), 1992.
- ESWARAN, K. P.; GRAY, J. N.; LORIE, R. A.; TRAIGER, I. L. The notions of consistency and predicate locks in a database system.
  Communications of the ACM, 19(11), 1976.

Where and when each entry was checked is in the [databases references](../../docs/references/databases.md).
