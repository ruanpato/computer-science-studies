**English** · [Português](cpu-scheduling.pt-BR.md)

# CPU scheduling

A computer runs more processes than it has processors, so somebody decides who gets the CPU next and for how
long: the scheduler of the operating system. This note explains the classic policies (first come, first
served; shortest job first; priorities; round-robin; queues with ageing), what each one is good at and what it
costs, all on one small workload that can be followed by hand.

**Before reading:** what a process is, and that the operating system can stop one and go on with it later.
Nothing else is needed. [Processes, descriptors and pipes](processes-and-descriptors.md) shows where processes come
from. [Synchronising threads](synchronisation.md) shows what may go wrong when the scheduler
stops a thread at a bad moment.
**In this repository:** the [CPU scheduling simulator](../cpu-scheduling/README.md), which draws every schedule
of this note.

## Processes, bursts and the ready queue

A process alternates between **bursts** of computation and waits for something else: a disk, the network, a
key. While it waits for the CPU itself, it is **ready**, and the ready processes form the **ready queue**.

```mermaid
stateDiagram-v2
    [*] --> Ready: arrives
    Ready --> Running: the scheduler chooses it
    Running --> Ready: it loses the CPU
    Running --> Blocked: it asks for input or output
    Blocked --> Ready: the device answers
    Running --> [*]: finishes
```

The scheduler has to choose whenever the CPU becomes free. A **non-preemptive** policy chooses only then: who
has the CPU keeps it to the end of the burst. A **preemptive** policy may also take the CPU from the running
process, when a better one arrives or when a timer goes off. Handing the CPU over is a **context switch**: the
registers of one process are saved and those of the other are loaded, and no process advances meanwhile.

This note, like the simulator, follows a single burst of each process: an arrival time, a burst time and, for
some policies, a priority, in which a smaller number is more urgent.

### Measuring a schedule

For a process that arrives at $a$, has a burst $b$, gets the CPU for the first time at $s$ and finishes at $f$:

$$
\text{turnaround} = f - a \qquad
\text{waiting} = f - a - b \qquad
\text{response} = s - a
$$

Turnaround is how long the process was in the system, waiting is the part of it spent in the ready queue, and
response is how long it took to start. Somebody who waits for a report cares about turnaround; somebody who
typed a letter cares about response. Averages over the processes compare two policies on the same workload.

As the burst is the same under every policy, the averages of waiting and turnaround always differ by the
average burst: a policy that is best at one of them is best at both.

Another way to look at the waiting time is to count who is in the queue. If $n$ processes finish in a time $T$
and wait $W$ on average, the ready queue holds on average

```math
L = \frac{n}{T} \, W
```

processes, because both $`L\,T`$ and $`n\,W`$ add up every unit of time that every process waited. This is Little's
law, and it is how a scheduler and a queue at a bank turn out to be one subject.

### The workload of this note

Five lunches and one office microwave, which is the CPU. The bursts are minutes, and priority 1 is for whoever
has a meeting.

| Process | Arrival | Burst | Priority |
|---|---|---|---|
| lasagna | 0 | 7 | 3 |
| noodles | 2 | 4 | 2 |
| coffee | 4 | 1 | 1 |
| popcorn | 5 | 4 | 2 |
| fish | 6 | 3 | 4 |

It is [workloads/office-microwave.txt](../cpu-scheduling/workloads/office-microwave.txt), and the charts below
come from the simulator: `#` is running and `.` is waiting.

## First come, first served

The ready queue is a queue: who arrives goes to the end, and the CPU serves the front until it finishes.

```text
         0     2     4     6     8     10    12    14    16    18
         |-----|-----|-----|-----|-----|-----|-----|-----|-----|--
lasagna  #####################
noodles        ...............############
coffee               .....................###
popcorn                 .....................############
fish                       ..............................#########
```

The waiting times are 0, 5, 7, 7 and 10, so the average is $29/5 = 5.8$. The coffee needs one minute and waits
for seven. When one long process is in front of many short ones, all of them pay for it: the **convoy effect**.

FCFS is simple, nobody is ever passed over, and the CPU changes hands only when a process finishes. It is a poor
choice when people are waiting for answers.

## Shortest job first

If the short ones are the ones that suffer, serve them first. When the CPU becomes free, SJF chooses the
smallest burst among the ready processes. At 7, when the lasagna finishes, the others are all waiting: coffee
needs 1, fish 3, noodles and popcorn 4, and the noodles arrived first.

```text
lasagna  #####################
noodles        ...........................############
coffee               .........###
popcorn                 ..............................############
fish                       ......#########
```

The average waiting time falls to $24/5 = 4.8$.

### Why shortest first

When all the processes are there from the start, no other order waits less. Take any order in which a process
with burst $x$ comes right before one with burst $y$, and $x > y$. Swapping the two changes nobody else: the
processes before them and after them keep their times. The one with burst $y$ starts $x$ earlier and the one
with burst $x$ starts $y$ later, so the total waiting time changes by $y - x < 0$. Every order that is not
sorted by burst has such a pair and can therefore be improved, and what is left is the sorted order.

### With preemption: shortest remaining time first

That argument needs everybody to be there. When a process arrives later, a non-preemptive policy may be in the
middle of a long burst. **Shortest remaining time first** (SRTF) compares what the newcomer needs with what is
*missing* of the running process, and gives the CPU to the smaller one.

| Time | What happens | Remaining times | Who gets the CPU |
|---|---|---|---|
| 0 | lasagna arrives | lasagna 7 | lasagna |
| 2 | noodles arrive | lasagna 5, noodles 4 | noodles |
| 4 | coffee arrives | lasagna 5, noodles 2, coffee 1 | coffee |
| 5 | popcorn arrives, coffee finishes | lasagna 5, noodles 2, popcorn 4 | noodles |
| 6 | fish arrives | lasagna 5, noodles 1, popcorn 4, fish 3 | noodles go on |
| 7 | noodles finish | lasagna 5, popcorn 4, fish 3 | fish |
| 10 | fish finishes | lasagna 5, popcorn 4 | popcorn |
| 14 | popcorn finishes | lasagna 5 | lasagna |

```text
lasagna  ######....................................###############
noodles        ######...######
coffee               ###
popcorn                 ...............############
fish                       ...#########
```

The average waiting time is $19/5 = 3.8$, and with one CPU and context switches that cost nothing no policy has a
smaller one, whatever the arrivals are: Schrage proved it in 1968. The tests of the simulator compare SRTF with
every other policy on 500 random workloads.

### What it costs

- **Starvation.** The lasagna waited for 12 minutes, more than under FCFS. If short processes keep arriving, a
  long one may never run.
- **Knowing the future.** Nobody tells the scheduler how long the next burst will be. A common estimate is an
  average that forgets the past little by little: after a burst that took $t_n$, the guess for the next one is
  $`\tau_{n+1} = \alpha\,t_n + (1 - \alpha)\,\tau_n`$, with $0 \le \alpha \le 1$. The simulator reads the bursts
  from the file, so it shows what these policies would do with perfect guesses.

## Priorities

Each process has a number that says how urgent it is, and the CPU goes to the most urgent ready process. SJF is
the special case in which the priority is the burst.

Without preemption, coffee (1) goes first at 7, then noodles and popcorn (2), then fish (4): the average waiting
time is $26/5 = 5.2$. With preemption, whoever arrives with a *more* urgent number takes the CPU at once:

```text
lasagna  ######...........................###############
noodles        ######...######
coffee               ###
popcorn                 ......############
fish                       ..............................#########
```

At 5 the popcorn arrives with the priority of the noodles, which keep the CPU: a tie takes it from nobody. The
average waiting time is $22/5 = 4.4$.

Priorities say what matters, which no other policy of this note can do, and they starve whoever matters least.
The workload [starvation.txt](../cpu-scheduling/workloads/starvation.txt) has a backup with priority 5 that is
ready at 0 and does not start before 32, when the last of eight urgent processes finishes.

## Round-robin

Round-robin gives everybody the same: the front of the queue runs for at most one **quantum**, and if it has not
finished it goes back to the end of the queue. It is FCFS with a timer.

```mermaid
flowchart LR
    A[arrivals] --> Q[ready queue]
    Q -->|front| C[CPU]
    C -->|finished| F[leaves]
    C -->|quantum ended| Q
```

### Worked example

With a quantum of 2, in the table the queue is the one right before each choice:

| Time | What happens | Queue | Runs | Until |
|---|---|---|---|---|
| 0 | lasagna arrives | lasagna | lasagna | 2 |
| 2 | noodles arrive, the quantum of lasagna ends | noodles, lasagna | noodles | 4 |
| 4 | coffee arrives, the quantum of noodles ends | lasagna, coffee, noodles | lasagna | 6 |
| 6 | fish arrives (popcorn did at 5), the quantum of lasagna ends | coffee, noodles, popcorn, fish, lasagna | coffee | 7 |
| 7 | coffee finishes | noodles, popcorn, fish, lasagna | noodles | 9 |
| 9 | noodles finish | popcorn, fish, lasagna | popcorn | 11 |
| 11 | the quantum of popcorn ends | fish, lasagna, popcorn | fish | 13 |
| 13 | the quantum of fish ends | lasagna, popcorn, fish | lasagna | 15 |
| 15 | the quantum of lasagna ends | popcorn, fish, lasagna | popcorn | 17 |
| 17 | popcorn finishes | fish, lasagna | fish | 18 |
| 18 | fish finishes | lasagna | lasagna | 19 |

```text
lasagna  ######......######.....................######.........###
noodles        ######.........######
coffee               ......###
popcorn                 ............######............######
fish                       ...............######............###
```

The average response is 2.2, against 5.8 of FCFS, but the average waiting time is the worst of all, 6.8: many
processes go forward together and finish late together.

### The same instant

At 2, two things happen at once: the noodles arrive and the quantum of the lasagna ends. The result depends on
who gets in line first, and textbooks and programs differ. This repository always lets the arrivals in first. If
the lasagna went first, it would be at the front and run again until 4, and every time after that would change. An
exercise about round-robin has one answer only when it says this rule.

### Choosing the quantum

With $n$ ready processes and a quantum $q$, nobody waits for more than $`(n-1)\,q`$ for the next turn. A small
quantum answers fast but switches all the time, and each switch costs a little; a quantum longer than every
burst never ends, and round-robin becomes FCFS. `schedule quanta` shows the way from one to the other, for a
long process followed by four short ones:

| Quantum | Waiting | Response | Switches |
|---|---|---|---|
| 1 | 3.20 | 1.00 | 9 |
| 2 | 3.40 | 2.20 | 6 |
| 8 | 7.80 | 6.60 | 5 |
| 32 | 27.00 | 25.80 | 5 |
| 64, or FCFS | 32.20 | 32.20 | 4 |

## Queues with ageing

A system can hold processes of several kinds. A **multilevel queue** gives each priority a queue of its own,
served in round-robin, and looks at a queue only when the more urgent ones are empty. By itself it starves the
last queue, as every fixed priority does. **Ageing** repairs that: a process that has waited in a queue for long
enough moves up to the next one, and after its turn it returns to its own.

### Worked example

In the starvation workload, with ageing after 5 units, the backup has priority 5 and the other processes,
priority 1. It moves to queue 4 at 5, to queue 3 at 10, to queue 2 at 15 and to queue 1 at 20. There it is
behind whoever was already in line, so it runs at 24, for one quantum of 4, and returns to queue 5. Without
ageing it would have started at 32.

```text
            0    5    10   15   20   25   30   35
            |----|----|----|----|----|----|----|-
old-backup  ........................####........#
selfie-1    ####
selfie-2       .####
selfie-3           .####
selfie-4               .####
selfie-5                   .####
selfie-6                       .####
selfie-7                           .....####
selfie-8                               .....####
```

The price is that two urgent processes waited for 5 instead of 1. Ageing does not make the schedule faster; it
puts a limit on how long anybody is ignored.

## In the code

[scheduler.c](../cpu-scheduling/scheduler.c) has one simulation loop for all the policies. A policy is a row of
the table `policies`: a key, and four yes-or-no answers.

| Policy | Key | Ties by place in line | Preemptive | Quantum | Ageing |
|---|---|---|---|---|---|
| `fcfs` | none | no | no | no | no |
| `sjf` | remaining time | no | no | no | no |
| `srtf` | remaining time | no | yes | no | no |
| `priority` | priority | no | no | no | no |
| `priority-preemptive` | priority | no | yes | no | no |
| `rr` | none | yes | no | yes | no |
| `multilevel` | level | yes | yes | yes | yes |

The loop does not tick. It jumps to the next instant at which something may change: an arrival, the end of a
burst or of a quantum, or a process that has waited long enough. At each one it does four things, and their
order is the rule for ties:

```c
admit_arrivals(&simulation);
check_running(&simulation); // has it finished, or has its quantum ended?
if (parameters->policy->uses_ageing)
    apply_ageing(&simulation);
choose(&simulation);
```

The ready queue is an array kept sorted, so the next process is always the first one and entering the queue
takes a time proportional to the processes it passes, at most $n$.

## Common mistakes

- **Comparing bursts instead of remaining times in SRTF.** At 5, the noodles have a burst of 4 but need only 2
  more; compared by burst, they would tie with the popcorn.
- **Measuring the waiting time up to the first run.** That is the response time. A process that lost the CPU
  waits again.
- **Forgetting that the CPU may be idle.** If nobody is ready, the clock jumps to the next arrival, and that time
  belongs to nobody.
- **Comparing two schedules with different rules for ties.** The averages may differ with both of them right.
- **Reading "priority 1" without asking.** In some systems the larger number is the more urgent one.

## Check yourself

1. Why does the average waiting time of two policies differ by as much as their average turnaround?
2. Do the round-robin example again with a quantum of 3, and check it with
   `./run operating-systems/cpu-scheduling run run workloads/office-microwave.txt --policy rr --quantum 3`.
3. Change one priority of the office microwave so that `priority` gives the schedule of `fcfs`. Is one enough?
4. In the starvation workload, what is the shortest ageing time with which the backup gets the CPU no earlier
   than without ageing? Try values of `--ageing` from 5 up.
5. Why can SRTF preempt only when a process arrives, and never at another moment?

## References

The ISBNs and DOIs, and where each entry was checked, are in the
[operating systems references](../../docs/references/operating-systems.md).

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010. For the
  policies and the measures.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010. For the same policies,
  seen from the goals of each kind of system.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010. For the same
  topic, in a book written in Portuguese.
- SCHRAGE, L. A proof of the optimality of the shortest remaining processing time discipline. Operations
  Research, 16(3), 687–690, 1968. For the proof about SRTF.
- LITTLE, J. D. C. A proof for the queuing formula: $L = \lambda W$. Operations Research, 9(3), 383–387, 1961.
  For the law that ties the waiting time to the length of the queue.
