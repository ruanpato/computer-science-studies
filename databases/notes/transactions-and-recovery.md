**English** · [Português](transactions-and-recovery.pt-BR.md)

# Transactions, recovery and locks

A transaction is a group of reads and writes that has to happen whole or not at all, also when the power goes out in the middle
and also when others work on the same data. This note follows two tools that make it so: a log, which repairs the database after a
crash, and two-phase locking, which keeps transactions at the same time from spoiling each other.

**Before reading:** what is in memory and what is on a disk; [pages and indexes](pages-and-indexes.md) for blocks and the buffer.
**In this repository:** the engine, the scenarios and the crash tests of [transactions](../transactions/README.md).

## What a transaction promises

Paying 30 from account A to account B takes two writes. Four properties, known as **ACID**, say what can be expected of them:

- **atomicity**: both writes stay, or none;
- **consistency**: a transaction that is right by itself takes a right database to another right one;
- **isolation**: transactions at the same time give a result that they could give one after the other;
- **durability**: after the commit is answered, the writes survive a crash.

The log takes care of atomicity and durability, and the locks of isolation. Consistency is the work of who writes the transaction.

## Why a crash is a problem

Writes are made in a buffer in memory, and blocks go to the disk at other moments. Two decisions of the buffer matter:

| | The block may go to the disk before the commit | It may not |
|---|---|---|
| **It may stay in memory after the commit** | steal, no force: needs undo and redo | no steal, no force: needs redo |
| **It has to be on the disk at the commit** | steal, force: needs undo | no steal, force: needs neither |

Keeping every changed block in memory until the commit may need more memory than there is, and writing all of them at the commit makes
each commit wait for many writes in different places. So database systems steal and do not force. After a crash, then, the disk
may have changes that did not commit, and may miss changes that did.

## The undo/redo log

The log is a file that only grows, with a record for each thing that happens. The record of a change has the old value, to undo it, and
the new one, to redo it. Writing at the end of one file is cheap next to writing blocks all over the disk.

### How it works

Two rules tie the log to the blocks:

- **write-ahead**: before a block with a change goes to the disk, the record of that change is there;
- **force at commit**: before a commit is answered, its record is on the disk, and so are the ones before it.

Without the first, a block may arrive with a change that nobody can undo, because its old value is nowhere. Without the second, a commit
that was answered may not exist after a crash.

### Worked example

A has 100 and B has 50. T1 pays 30 from A to B and commits; T2 starts to pay 50 more. `run crash-and-recovery` plays it:

```text
position  record
       0  <T1 start>
      48  <T1, A, 100, 70>
     132  <T1, B, 50, 80>
     215  <T1 commit>
     264  <T2 start>
     312  <T2, A, 70, 20>
```

The block of A was written to the disk after the change of T2, and the block of B was not written at all. Then the power goes out:

| | A | B |
|---|---:|---:|
| in memory, before the crash | 20 | 80 |
| on the disk, after it | 20 | 50 |
| right: the changes of T1, and none of T2 | 70 | 80 |

The log has what it takes to go from the second line to the third.

### In the code

`Engine.write()` and `Engine.write_back()`, in `transactions/engine.py`. The frame of a key in memory has `log_end`, the place up to which
the log has to be safe before the block goes.

## The recovery

### How it works

```text
recover:
    analysis: go through the log and find the transactions without a commit and without an abort
    redo:     forwards, for each change in the log, of any transaction: key <- new value
    undo:     backwards, for each change of an unfinished transaction that was not undone yet:
                  write <T, key, old value, undoes position> to the log
                  key <- old value
              at the start of the transaction, write <T abort>
```

The redo repeats everything, what did not commit included. It looks like wasted work, since the undo takes it back, and it is what
makes the rest simple: after it, the memory is as it was at the crash, and undoing is what an abort does on any other day.

The undo goes backwards because a transaction may change a key twice. If T changes A from 1 to 2 and from 2 to 3, the old values have to
be used in the order 2, 1.

### Worked example

With the log above, the unfinished transaction is T2:

| Phase | Record | A | B |
|---|---|---:|---:|
| | on the disk | 20 | 50 |
| redo | `<T1, A, 100, 70>` | 70 | 50 |
| redo | `<T1, B, 50, 80>` | 70 | 80 |
| redo | `<T2, A, 70, 20>` | 20 | 80 |
| undo | `<T2, A, 70, 20>` | 70 | 80 |

### Giving up, and why undoing is written down

T1 changes A from 1 to 10 and gives up. A goes back to 1. Then T2 changes A to 5 and commits. After a crash, T1 has no commit. If the recovery
undid it at the end, A would be 1, and the committed 5 would be lost.

So taking back a change is also a change, and has a record: `<T1, A, 1, undoes 48>`. The redo repeats the change of T1, its undoing and
the change of T2, in this order, and A ends as 5. T1 has `<T1 abort>`, so the undo leaves it alone. These records, called compensation
records, have only the new value, since an undoing is never undone.

### Crashing again

The recovery may crash too. The next one starts from the beginning and reads a longer log, with the undoings that were already written. The
redo sets each key to a value, and doing that twice is the same as doing it once: the recovery is **idempotent**. The undo does not take
back again a change that some record undoes, so each change has one undoing, no matter how many crashes there are.

### In the code

`recover()`, in `transactions/recovery.py`, has the three phases in this order. `scenarios/rollback.txt` is the second example.

## Checkpoints

Without anything else, a recovery reads the log from its first day. A **checkpoint** gives it a place to start: a moment whose earlier
changes are all on the disk.

### How it works

The simple way stops every transaction, writes all the blocks and writes a record. This one lets the transactions go on:

1. write `<checkpoint start, active: ...>`, with the transactions that did not end, and remember which blocks have changes;
2. write those blocks to the disk, when it suits, and make sure that they are safe;
3. write `<checkpoint end>`, flush the log, and write in a fixed place where the checkpoint started.

A crash in the middle finds the fixed place still pointing to the checkpoint before, which is still true.

The redo starts at the start of the checkpoint, because the changes before it are on the disk. The undo may have to go further back: a
transaction that was active at the checkpoint, and did not end, has changes before it. That is why the record has their list.

### Worked example

```mermaid
flowchart LR
    A["0<br/>T1 starts,<br/>changes A,<br/>commits"] --> B["179<br/>T2 starts,<br/>changes B"] --> C["309<br/>checkpoint starts<br/>active: T2"] --> D["370<br/>T2 changes C"] --> E["452<br/>checkpoint<br/>ends"] --> F["502<br/>T3 starts,<br/>changes D,<br/>commits"] --> G["crash"]
```

The recovery redoes from 309: the change of C and the one of D. It undoes the changes of T2, C and then B, and the one of B is before the
checkpoint, so it reads from 179. It never reads the records of T1.

### Cost

Let $u$ be the changes between two checkpoints. The redo repeats at most about $u$ changes, instead of all of them since the log began.
The checkpoints write blocks that would otherwise be written later, or fewer times. After 999 transactions with two changes each,
`costs` counts 1,999 changes repeated without checkpoints and 199 with one every 100 transactions, for 17 blocks more written before the
crash, in 1,579.

### In the code

`start_checkpoint()` and `end_checkpoint()`, in `transactions/engine.py`, so that a scenario can put other steps between them.

## Schedules and conflicts

A **schedule** is the order in which the steps of some transactions happen. `r1(A)` is a read of A by T1, `w2(A)` a write of T2, and `c1` a
commit. Two steps **conflict** when they are of different transactions, on the same key, and at least one of them writes: their order
matters. Two reads do not conflict.

A schedule is **conflict-serialisable** when some serial order, with the transactions one after the other, has every conflict in the same
order. To find out, draw the **precedence graph**: an edge from T1 to T2 for each conflict in which the step of T1 comes first. The
schedule is conflict-serialisable when the graph has no cycle, and then any order that respects the edges is an answer.

### Worked example

There are ten loaves, and two customers take three and four. Without any control:

```text
r1(loaves)=10  r2(loaves)=10  w1(loaves)=7  w2(loaves)=6  c1  c2
```

Seven loaves left, and the database says that six are still there. The update of T1 was **lost**. In the graph, `r1` before `w2` gives
T1 -> T2, and `r2` before `w1` gives T2 -> T1:

```mermaid
flowchart LR
    T1 -->|"r1 before w2"| T2
    T2 -->|"r2 before w1"| T1
```

A cycle: T1 would have to come before T2 and after it.

### In the code

`conflicts()`, `precedence_graph()` and `serial_order()`, in `transactions/schedule.py`. The command `schedule` shows them for any schedule.

## Two-phase locking

A **shared** lock (S) allows reading a key, and an **exclusive** one (X) allows writing it:

| | asks for S | asks for X |
|---|---|---|
| **another one has S** | goes on | waits |
| **another one has X** | waits | waits |

Locks alone are not enough. If T1 locks A, writes it, gives up the lock and then locks B, another transaction may see the new A and the old
B. **Two-phase locking** (2PL) forbids it: a transaction gets locks in a first phase and gives them up in a second one, and after giving up
the first it gets no other.

Why does it work? Put the transactions in the order of the moment at which each one has all of its locks. If a step of T1 conflicts with a
later step of T2, T2 got its lock after T1 gave it up, so T1 had all of its locks before T2 did. Every edge of the graph goes forwards in
this order, so there is no cycle.

The **strict** form keeps the exclusive locks until the end of the transaction. It adds something that the plain form does not have: nobody
reads or changes what a transaction wrote before it commits, so undoing it does not spoil the work of another one. The undo of the recovery
depends on it. The engine here keeps the shared locks until the end too, which is called **rigorous**.

### Worked example

The two customers again, now with locks. T2 asks for S while T1 has X, and waits. What is done is serial:

```text
T1         T2
r1 = 10                 T1 has S
w1 = 7                  T1 has X
           r2 waits     T1 has X, then T2 S
c1                      T2 has S
           r2 = 7
           w2 = 3       T2 has X
           c2
```

Three loaves are left, as they should be.

### What it costs

2PL never lets a wrong schedule happen, and it also delays some right ones. For two transfers that read and write the same two accounts,
there are $\binom{10}{5} = 252$ ways to mix the steps, with the commits. `census` runs all of them:

| Schedules | |
|---|---:|
| conflict-serialisable | 56 |
| done by strict 2PL in the order asked | 2, the two serial ones |
| with something that waited | 110 |
| with a deadlock | 140 |
| results that are not serialisable | 0 |

The transfers here were chosen to get in each other's way. Transactions that touch different keys do not wait at all.

## Deadlocks

T1 has A and waits for B, and T2 has B and waits for A. Nobody goes on. Two readers of the same key that both want to write it are in the
same situation.

The **waits-for graph** has an edge from each transaction that waits to each one that it waits for. There is a deadlock when it has a
cycle, so it is enough to look for one each time that somebody starts to wait. Then one transaction of the cycle, the victim, is undone, and
its locks let the others go on. Choosing the youngest loses the least work in most cases. The application starts the victim again.

### Worked example

```text
T1         T2                        locks
w1(A)                                A: T1 X
           w2(B)                     A: T1 X; B: T2 X
r1(B) waits                          A: T1 X; B: T2 X, then T1 S
           r2(A) waits               A: T1 X, then T2 S; B: T2 X, then T1 S
```

```mermaid
flowchart LR
    T1 -->|"waits for B"| T2
    T2 -->|"waits for A"| T1
```

T2 is the youngest. Its change of B is undone, with a compensation record as in any abort, and T1 gets the lock of B at once.

### In the code

`LockManager.waits_for()` and `find_cycle()`, in `transactions/locks.py`, and `Scheduler._break_deadlocks()`, in `transactions/scheduler.py`.
`find_cycle()` also finds the cycles of the precedence graph. The other ways out of a deadlock, with threads and mutexes, are in
[synchronising threads](../../operating-systems/notes/synchronisation.md).

## Common mistakes

- **Testing a recovery with a crash that loses nothing.** If the "disk" of the test is the same object that the engine was changing, every
  write survives, and a broken rule does not show. Say what is safe and what is not, and throw the rest away.
- **Undoing at the end everything that has no commit.** A transaction that gave up before the crash was already undone, and others may have
  changed the same keys after it.
- **Undoing forwards.** With two changes of the same key, the older value has to be the last one that is put back.
- **Writing the end of a checkpoint before its blocks are safe.** The recovery then starts after changes that are nowhere.
- **Giving up a lock as soon as the key was read.** Each key is right by itself, and the transaction sees a mixture.
- **Taking a deadlock for an error of the database.** It is a normal result of locking, and the program that asked has to be ready to start
  the transaction again.

## Check yourself

1. In the worked example of the log, the crash comes just before `<T1 commit>` is safe, and the records before it are. What are A and B
   after the recovery? Try it: `crash-test crash-and-recovery` shows every point.
2. A buffer writes every changed block at the commit, and may also write blocks before it. Which of undo and redo does its recovery need?
3. The checkpoint of the example has no list of active transactions. Which value is wrong after the recovery?
4. Is `r1(A) w2(A) w2(B) r1(B)` conflict-serialisable? And `r1(A) w2(A) r3(B) w1(B)`? Compare with the command `schedule`.
5. Three transactions read and write A, B and C in a circle: `r1(A) w1(B) r2(B) w2(C) r3(C) w3(A)`. Find an order in which all of
   them wait for each other, and then look at how many there are with `census`.
6. Run `crash-test --break sync-at-checkpoint` and take its first wrong line. Which change was lost, and why does the redo not bring it back?

## References

The ISBNs and DOIs, and where each entry was checked, are in the
[databases references](../../docs/references/databases.md).

- SILBERSCHATZ, A.; KORTH, H. F.; SUDARSHAN, S. Sistema de banco de dados. 5. ed. Elsevier, 2006. For transactions, concurrency control and
  recovery, with a chapter for each.
- GARCIA-MOLINA, H.; ULLMAN, J. D.; WIDOM, J. Database systems: the complete book. 2nd ed. Pearson Prentice Hall, 2009. For undo, redo and
  undo/redo logs compared, and checkpoints while transactions run.
- RAMAKRISHNAN, R.; GEHRKE, J. Sistemas de gerenciamento de banco de dados. 3. ed. McGraw-Hill, 2008. For two-phase locking, deadlocks and
  the ARIES recovery.
- HAERDER, T.; REUTER, A. Principles of transaction-oriented database recovery. ACM Computing Surveys, 15(4), 1983. For steal, force and
  the name ACID.
- MOHAN, C. et al. ARIES: a transaction recovery method supporting fine-granularity locking and partial rollbacks using write-ahead logging.
  ACM Transactions on Database Systems, 17(1), 1992. For repeating history and compensation records.
- ESWARAN, K. P.; GRAY, J. N.; LORIE, R. A.; TRAIGER, I. L. The notions of consistency and predicate locks in a database system.
  Communications of the ACM, 19(11), 1976. For two-phase locking, and the proof that it is enough.
