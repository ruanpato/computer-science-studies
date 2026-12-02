**English** · [Português](README.pt-BR.md)

# Back end: three-address code, optimisation and RISC-V

The last stage of the compiler of this repository. It takes the annotated syntax tree that the
[semantic analysis](../semantic-analysis/README.md) builds for a Tatu program, translates it into
three-address code, improves that code with four optimisation passes, gives every value a register or a
place in the stack frame by linear scan, and writes RV32IM assembly that follows the calling convention
of RISC-V. The command `tatuc` shows each stage, runs the result in RARS, compares it with the
interpreter of the semantic analysis, and records the memory accesses of a run in the format of the
[cache simulator](../../computer-organization/cache-simulator/README.md). The
[reference of Tatu](../tatu-language/README.md) defines the language, has more sample programs, and compares
the code of this back end with the same routines written by hand. The
[Scheme interpreter](../../programming-languages/scheme-interpreter/README.md) runs programs in the other
way: it evaluates the tree and translates nothing.

| | |
|---|---|
| Area | [Compilers](../README.md) |
| Language and tools | Go 1.27, standard library only; RARS 1.6 and `rars-trace`; the cache simulator, in Python |
| Runs in | `riscv` |

The work is in Go, like the front end and the semantic analysis, so that it imports them as packages. It
runs in the `riscv` image because its end-to-end tests need the compiler, RARS and the cache simulator
in one place: that image has RARS and Python, and Go next to them.

## What it asks

The back end of the compiler, from the annotated tree to assembly that runs:

- Define a three-address code and generate it from the annotated tree.
- Write one simple optimisation, such as constant folding or the removal of dead code, with a flag that
  turns it off.
- Generate RISC-V assembly: stack frames, the calling convention, expressions and control flow.
- Give values registers with a simple scheme, and spill them to the stack when there are not enough.
- Run the generated programs in a RISC-V simulator from the command line, and in Ripes.
- Record the memory accesses of a run in the format the cache simulator reads.
- Follow one program from the source, through three-address code, to the assembly.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run compilers/back-end test     # gofmt, go vet, every test, and the programs run in RARS
./run compilers/back-end demo     # a tour of every command, without input
./run compilers/back-end run path examples/pantry.tatu      # one program, stage by stage
./run compilers/back-end run run examples/tunnels.tatu      # compile and run in RARS
./run compilers/back-end run trace --cache examples/pantry.tatu   # a memory trace, replayed in the cache
./run compilers/back-end shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run <folder> run` starts `tatuc` and
appends its own arguments, hence `run run`.

### Natively

The module needs the semantic analysis, the front end, the lexer generator and the automata toolkit next
to it, as in this repository: its `go.mod` points to them with `replace` lines. Without RARS, every
command that does not run a program works, and the tests that run RARS are skipped.

| System | Requirements | Build and run |
|---|---|---|
| Linux | Go 1.27 or newer; for `run`, `check`, `trace` and `counts`: Java, the RARS 1.6 jar and the two scripts below | `cd compilers/back-end && go test ./... && go run ./cmd/tatuc demo` |
| macOS | the same (`brew install go openjdk`) | `cd compilers/back-end && go test ./... && go run ./cmd/tatuc demo` |
| Windows | the same (`winget install GoLang.Go`), and a shell that runs the scripts, such as Git Bash | `cd compilers\back-end; go test ./...; go run ./cmd/tatuc demo` |

`tatuc` looks for two commands on the `PATH`: `rars`, which runs `java -jar rars1_6.jar nc` with its
arguments, and `rars-trace`, built from
[containers/riscv/RarsTrace.java](../../containers/riscv/RarsTrace.java) as the
[riscv Containerfile](../../containers/riscv/Containerfile) builds it. The native commands were not run:
the machine where this work was written has no Go outside the containers.

### Commands

```text
tac FILE         the three-address code, optimised (--no-opt: as generated from the tree)
opt FILE         the code before and after the optimiser, side by side, and every change it made
cfg FILE         the basic blocks of each function, their edges and live variables (--dot: Graphviz)
alloc FILE       the live interval of each variable and the register or stack slot it got (--steps)
asm FILE         the RISC-V assembly (-o FILE: write it to a file)
path FILE        every stage, from the source to the assembly
stats FILE...    instructions of three-address code and of assembly, with and without the optimiser
run FILE         compile, run in RARS, and print what the program prints; the exit status is the program's
check FILE...    run in RARS compiled four ways, and the three-address code, against the interpreter
trace FILE       record the memory accesses of a run (-o FILE; --cache: replay it in the cache simulator)
counts FILE...   instructions run, data reads and writes, with and without the optimiser
```

| Option | Meaning |
|---|---|
| `--no-opt` | no optimisation: the flag that turns the optimiser off (the same as `--passes none`) |
| `--passes LIST` | the passes to run, separated by commas: `fold`, `cse`, `dce`, `jumps`; `all`, the default, or `none` |
| `--registers N` | let the allocator use only N of its 14 registers, from 0 to 14, to watch it spill |
| `--no-comments` | no three-address code as comments in the assembly |
| `--text TEXT` | read the program from the command line instead of a file |
| `--no-color` | no colours; the `NO_COLOR` variable does the same |

Errors exit with status 1 (a program with errors, or a comparison that differs) or 2 (a bad command
line), and say what to do next; `run` exits with the status of the program. The sample programs are in
[examples](examples/), in the [examples of the semantic analysis](../semantic-analysis/examples/) and in
the [examples of the front end](../front-end/examples/); all three sets are built into `tatuc`, so a name
such as `examples/winter.tatu` that is not on disk is read from them.

| Sample | What it shows |
|---|---|
| [pantry.tatu](examples/pantry.tatu) | a loop, a call, a global, a constant to fold: the program followed below |
| [leftovers.tatu](examples/leftovers.tatu) | work for every pass: constants, a sum computed twice, values nobody reads, a branch that never runs |
| [crowded.tatu](examples/crowded.tatu) | a function of nine parameters and many values live at once: arguments on the stack and spills |
| [tunnels.tatu](examples/tunnels.tatu) | recursion, a global changed by calls, `||`, and a result of `main` that becomes the exit status |
| [crumbs.tatu](examples/crumbs.tatu) | a division by zero when the program runs |

## Three-address code

Each instruction does one thing to at most three addresses: two operands and a result. An address is a
constant, a variable of the source (a local or a parameter) or a temporary, `t1`, `t2`, … that the
generator makes for a value without a name. Globals live in memory, and two instructions move them.

| Instruction | Meaning |
|---|---|
| `x = y op z` | `op` is `+ - * / %` or a comparison, `== != < <= > >=`, which gives 1 or 0 |
| `x = -y`, `x = !y` | negation; `!` of a bool, 1 or 0 |
| `x = y` | copy |
| `x = @g`, `@g = y` | load and store a global |
| `L:`, `goto L` | a label and a jump |
| `if y rel z goto L` | a conditional jump on a comparison |
| `x = call f(a, b)`, `call f(a, b)` | a call, with its arguments as operands; `print` is a call too |
| `return y`, `return` | leave the function |

The translation follows the tree one node at a time ([tac/gen.go](tac/gen.go)). An operator gets a new
temporary, except at the top of an assignment, where the result goes straight into the variable:
`int rooms = 2 + 3 * 4;` becomes `t1 = 3 * 4` and `rooms = 2 + t1`. Nothing is computed while
translating; that is the optimiser's job. Conditions become jumping code: a comparison jumps where the
condition sends it, `&&` and `||` jump past their right operand when the left one decides, `!` swaps the
two targets, and an `if` or a `while` falls through into the code that runs when the condition holds.
`&&` and `||` used as values are jumping code that ends by writing 1 or 0.

[tac/run.go](tac/run.go) runs three-address code, and [tac/flow.go](tac/flow.go) splits each function
into basic blocks, links them into a control-flow graph and computes which variables are live where.

## The optimiser

Four passes ([opt/passes.go](opt/passes.go)), run in rounds until a round changes nothing:

| Pass | What it does |
|---|---|
| `fold` | constant folding with constant and copy propagation inside each basic block: after `x = 7`, a read of `x` is 7 until `x` changes; an operation on constants becomes its value, computed as RISC-V does; `x + 0`, `x * 1`, `x * 0`, `x - x`, `x / 1` and `x % 1` simplify; a branch on constants becomes a jump or goes away |
| `cse` | common-subexpression elimination inside each basic block: the second `a * b` on unchanged operands becomes a copy of the first |
| `dce` | dead-code elimination: an assignment whose value no path reads goes, by liveness; a call stays and only forgets its result; a division by a variable stays, because it may stop the program |
| `jumps` | blocks that no path reaches go; a jump to a return becomes the return; a jump to a jump goes to its end; a jump to the next instruction goes; then the labels no jump names |

`--no-opt` turns them all off, and `--passes` picks some. `tatuc opt` shows each function before and
after, side by side, and every change with its pass and round:

```text
$ tatuc opt examples/leftovers.tatu
  …
  round 1 fold  per_night = t1 / 1200  →  per_night = 3
  round 1 fold  t2 = beetles * per_night  →  t2 = beetles * 3
  round 1 fold  t3 = beetles * per_night  →  t3 = beetles * 3
  round 1 fold  if 1 <= 2 goto L2  →  goto L2
  round 1 cse   t3 = beetles * 3  →  t3 = t2
  round 1 dce   removed per_night = 3, never read
  round 1 jumps removed the block B4, which no path reaches (1 instruction)
  round 2 fold  again = t3 + 7  →  again = t2 + 7
  round 2 cse   again = t2 + 7  →  again = twice
  …
changes by pass: fold 11, cse 2, dce 7, jumps 5; 27 instructions → 18
```

## The RISC-V back end

### Instruction selection

[riscv/emit.go](riscv/emit.go) writes a short sequence for each instruction of three-address code, and
the code as a comment above it. A constant that fits in 12 bits goes into an immediate (`addi`, `slti`),
0 is the register `zero`, and any other constant is loaded with `li`. `<` is `slt`, `>` is `slt` with
the operands swapped, `>=` and `<=` add `xori … 1`, `==` and `!=` are `xor` (or `addi` with the negated
constant) followed by `seqz` or `snez`. A branch uses `beq`, `bne`, `blt` or `bge`, with the operands
swapped for `>` and `<=`. `*`, `/` and `%` are `mul`, `div` and `rem` of the M extension. RISC-V divides
by zero without a trap, so a division by anything but a constant other than 0 is preceded by
`beqz divisor, …`, which writes the message of the interpreter, `3:19: runtime error: division by zero`,
on standard error and exits with status 1.

The names of the program get a prefix, so that a function called `add` or a global called `sp` cannot be
taken for an instruction or a register: `fn_` for a function, `g_` for a global; the labels of a function
end with its name, `L3_main`.

### The calling convention and the frame

The code follows the standard convention of RISC-V: the first eight arguments in `a0`–`a7`, the others on
the stack, the result in `a0`, the return address in `ra`; `s0`–`s11` are saved by the function that
uses them, `t0`–`t6` and `a0`–`a7` may be overwritten by a call. Each function has a frame whose size is
a multiple of 16 bytes, with `s0` pointing to its top, which is the `sp` of the caller:

```text
s0 + 4·(k−8)   argument k, for k ≥ 8, written by the caller at the bottom of its own frame
s0 − 4         ra
s0 − 8         the s0 of the caller
s0 − 12 …      the saved registers this function uses
   …           the spilled variables, one word each
sp + 0 …       the arguments past the eighth of the calls this function makes
```

`main` is called by three instructions at the top of `.text`, and its result, or 0, becomes the exit
status, through the `exit` system call (93).

### Register allocation

The allocator ([riscv/alloc.go](riscv/alloc.go)) hands out 14 registers: `t0`–`t2` and `s1`–`s11`.
`t3`–`t6` are scratch for spilled values and addresses, `a0`–`a7` carry arguments and results, `s0` is
the frame pointer. It works by linear scan:

1. Liveness gives each variable an interval, from its first write to its last read. The instruction at
   index $i$ reads at point $2i$ and writes at point $2i+1$, so a value read for the last time can hand
   its register to the result of the same instruction.
2. A variable live across a call to a function may only take a saved register, since the callee may
   overwrite `t0`–`t6`; `print` is not such a call, it only uses `a0` and `a7`.
3. The intervals are visited by their start. The ones that ended free their registers; the new interval
   takes a free register, a temporary first.
4. When no register fits, the interval that ends last, among the active ones that could give up their
   register and the new one, is spilled: it lives in the frame for its whole range, and every use loads
   it into a scratch register.

`--registers N` restricts the allocator to the first N of `t0, t1, t2, s1, …, s11`, so that
`--registers 0` puts every variable in the frame; the end-to-end tests run with 14, 2 and 0.

## One program, from the source to the assembly

The armadillo's pantry, [examples/pantry.tatu](examples/pantry.tatu). `tatuc path` prints every stage;
here they are with what happens at each.

```text
// The armadillo eats from its pantry, night after night, until the pantry is empty.
int pantry = 20;

int appetite(int night) {
    return night % 3 + 1;
}

void main() {
    int night = 0;
    int greedy = 2 * 2 + 1;
    while (pantry > 0) {
        night = night + 1;
        int bites = appetite(night);
        if (bites * 2 > greedy) {
            bites = bites - 1;
        }
        pantry = pantry - bites;
    }
    print(night, pantry);
}
```

**1. The annotated tree.** The semantic analysis says what each name is: `pantry` is the global of slot
0, `night`, `greedy` and `bites` are locals of `main`, `night` in `appetite` is a parameter. It already
knows that `2 * 2 + 1` is 5, but the translation does not use that: folding is left to the optimiser.

```text
├── Local greedy  type=int  slot=1
│   └── Add  type=int  value=5
│       ├── Mul  type=int  value=4
…
├── While  returns=false
│   ├── Gt  type=bool
│   │   ├── Name pantry  type=int  of=global pantry (slot 0)
│   │   └── Number 0  type=int  value=0
```

**2. Three-address code, as generated.** The loop tests at the top, `L1`, and jumps out to `L2` when
`pantry > 0` fails, so the condition is written negated: `if t2 <= 0 goto L2`. The `if` jumps past its
block to `L3` when `bites * 2 > greedy` fails. Each read of `pantry` is a load, since a call could have
changed it.

```text
global @pantry = 20

function appetite(night): int
    t2 = night % 3
    t1 = t2 + 1
    return t1

function main(): void
    night = 0
    t1 = 2 * 2
    greedy = t1 + 1
L1:
    t2 = @pantry
    if t2 <= 0 goto L2
    night = night + 1
    bites = call appetite(night)
    t3 = bites * 2
    if t3 <= greedy goto L3
    bites = bites - 1
L3:
    t5 = @pantry
    t4 = t5 - bites
    @pantry = t4
    goto L1
L2:
    t6 = @pantry
    call print(night, t6)
    return
```

**3. The optimiser.** Three changes: `t1 = 2 * 2` folds to 4, the 4 propagates into the next instruction
of the same block, which folds to `greedy = 5`, and `t1`, no longer read, goes.

```text
  fold  t1 = 2 * 2  →  t1 = 4
  fold  greedy = t1 + 1  →  greedy = 5
  dce   removed t1 = 4, never read
```

`greedy` stays a variable: the 5 is not carried into the loop, because the loop is another basic block
and `fold` works inside one. That is a limitation of this optimiser, said below.

**4. Registers.** `night` and `greedy` are live across the call to `appetite`, so they take saved
registers, `s1` and `s2`; the other values never cross a call and share `t0` and `t1`.

```text
  variable  kind       live   across a call  lives in
  ───────────────────────────────────────────────────
  night     local      0–17   yes            s1
  greedy    local      1–14   yes            s2
  t2        temporary  3–4                   t0
  bites     local      6–12                  t0
  t3        temporary  7–8                   t1
  t5        temporary  11–12                 t1
  t4        temporary  12–13                 t0
  t6        temporary  16–17                 t0
frame: 16 bytes; saved registers: s1 s2; spilled words: 0; words for arguments: 0
```

**5. The assembly.** `appetite` is a leaf: its parameter arrives in `a0` and its result leaves in `a0`.
`main` saves `s1` and `s2` in its frame, because it uses them, and restores them before `ret`. `t2 <= 0`
becomes `bge zero, t0`, with the operands swapped; `bites * 2` loads the 2 into the scratch register
`t4`. The three-address code is the comment above each sequence.

```text
fn_appetite:  # function appetite(night): int
    # frame 16 bytes: ra -4(s0), s0 -8(s0)
    # variables: night t0, t2 t0, t1 t0
    addi sp, sp, -16             # prologue: make the frame
    sw ra, 12(sp)
    sw s0, 8(sp)
    addi s0, sp, 16              # s0 points to the top of the frame
    mv t0, a0                    # parameter night
    # t2 = night % 3
    li t4, 3
    rem t0, t0, t4
    # t1 = t2 + 1
    addi t0, t0, 1
    # return t1
    mv a0, t0
Lret_appetite:  # epilogue
    lw ra, 12(sp)
    lw s0, 8(sp)
    addi sp, sp, 16
    ret

fn_main:  # function main(): void
    # frame 16 bytes: ra -4(s0), s0 -8(s0), s1 -12(s0), s2 -16(s0)
    # variables: night s1, greedy s2, t2 t0, bites t0, t3 t1, t5 t1, t4 t0, t6 t0
    addi sp, sp, -16             # prologue: make the frame
    sw ra, 12(sp)
    sw s0, 8(sp)
    addi s0, sp, 16              # s0 points to the top of the frame
    sw s1, -12(s0)
    sw s2, -16(s0)
    # night = 0
    li s1, 0
    # greedy = 5
    li s2, 5
L1_main:
    # t2 = @pantry
    la t6, g_pantry
    lw t0, 0(t6)
    # if t2 <= 0 goto L2
    bge zero, t0, L2_main
    # night = night + 1
    addi s1, s1, 1
    # bites = call appetite(night)
    mv a0, s1
    jal ra, fn_appetite
    mv t0, a0
    # t3 = bites * 2
    li t4, 2
    mul t1, t0, t4
    # if t3 <= greedy goto L3
    bge s2, t1, L3_main
    # bites = bites - 1
    addi t0, t0, -1
L3_main:
    # t5 = @pantry
    la t6, g_pantry
    lw t1, 0(t6)
    # t4 = t5 - bites
    sub t0, t1, t0
    # @pantry = t4
    la t6, g_pantry
    sw t0, 0(t6)
    # goto L1
    j L1_main
L2_main:
    # t6 = @pantry
    la t6, g_pantry
    lw t0, 0(t6)
    # call print(night, t6)
    mv a0, s1
    li a7, 1                     # print an int
    ecall
    li a0, 32                    # a space
    li a7, 11                    # print a character
    ecall
    mv a0, t0
    li a7, 1                     # print an int
    ecall
    li a0, 10                    # a new line
    li a7, 11
    ecall
    # return
Lret_main:  # epilogue
    lw s1, -12(s0)
    lw s2, -16(s0)
    lw ra, 12(sp)
    lw s0, 8(sp)
    addi sp, sp, 16
    ret
```

The file starts with the data segment, `g_pantry: .word 20`, and the three instructions that call `main`
and exit. **6. The run.** `tatuc run examples/pantry.tatu` prints `12 0`: twelve nights, and the pantry
is empty.

## Running the programs

### In RARS

`tatuc run` writes the assembly to a temporary file and runs `rars ae2 se3 me 20000000 program.s`: RARS
without its window, exit status 2 when the program does not assemble and 3 on an error of the simulator,
its messages on standard error, and at most twenty million instructions. `tatuc check` runs a program in
RARS compiled four ways, with and without the optimiser, with all registers, two and none, and its
three-address code before and after the optimiser, and compares each with the interpreter of the
semantic analysis:

```text
$ tatuc check examples/winter.tatu
examples/winter.tatu — the interpreter of the semantic analysis: exit status 0
  way                                what it shows  same
  ──────────────────────────────────────────────────────
  three-address code, as generated   exit status 0  ✔
  three-address code, optimised      exit status 0  ✔
  RARS, optimised                    exit status 0  ✔
  RARS, not optimised                exit status 0  ✔
  RARS, optimised, 2 registers       exit status 0  ✔
  RARS, not optimised, no registers  exit status 0  ✔
what each printed:
1 0 -20
2 5
3 0 -20
4 5
18
```

### In Ripes

[Ripes](https://github.com/mortbopet/Ripes) is a graphical simulator of RISC-V that draws the datapath
of a processor; it has a window and does not run in the container. To open a program there:

1. Write the assembly to a file: `./run compilers/back-end run asm -o build/pantry.s examples/pantry.tatu`
   puts it in `compilers/back-end/build/pantry.s`.
2. In Ripes, choose a processor with the M extension: *Select Processor*, then tick `M` under
   *ISA Exts.*, since the code uses `mul`, `div` and `rem`.
3. Paste the file into the assembly editor of the *Editor* tab, which assembles it as it changes, and
   run it from the *Processor* tab.

The code uses the system calls 1 (print an int), 11 (print a character) and 93 (exit with a status),
which the [list of Ripes 2.0](https://github.com/mortbopet/Ripes/blob/master/docs/ecalls.md) has, and,
only after a division by zero, 64 (write to standard error), which that list does not have; from version
2.1 Ripes lists its calls in *Help → System calls*. The programs were run in RARS only: none was opened
in Ripes for this work, so these steps are written from the documentation of Ripes and are to be checked
by hand.

### Memory traces and the cache simulator

`tatuc trace` runs the program with `rars-trace`, which writes one line per memory access in the format of
the [cache simulator](../../computer-organization/cache-simulator/traces/README.md): `I` for an
instruction fetch, `R` for a data read, `W` for a data write, the address and the size. `--cache` replays
the trace in the simulator, with its default cache of 1 KiB, four ways and blocks of 16 bytes:

```text
$ tatuc trace --cache examples/pantry.tatu
12 0
✔ build/traces/pantry.trace: 519 accesses: 425 instruction fetches, 54 data reads (28 on the stack), 40 data writes (28 on the stack)
$ python3 -m cachesim run build/traces/pantry.trace
Cache: 1 KiB, 16-byte blocks, 4-way set-associative: 16 sets of 4 lines
Policies: LRU replacement, write-back with write-allocate
…
Accesses
  access       count  hits  misses  hit rate  miss rate
  fetches (I)    425   408      17   96.00 %     4.00 %
  reads (R)       54    53       1   98.15 %     1.85 %
  writes (W)      40    38       2   95.00 %     5.00 %
  total          519   499      20   96.15 %     3.85 %

Misses by cause
  cause       misses     share
  compulsory      20  100.00 %
  …
```

Without `--cache`, `tatuc trace` says how to replay the file from the root of the repository:
`./run computer-organization/cache-simulator run run ../../compilers/back-end/build/traces/pantry.trace`.
The traces are written to `build/` and are not kept in the repository.

## Concepts

- **Three-address code.** A linear code in which each instruction has at most one operator and three
  addresses; it names every intermediate value, which is what an optimiser and a register allocator need.
- **Jumping code.** A condition is translated into jumps to the code it chooses, so `&&` and `||` skip
  their right operand without computing a bool.
- **Basic blocks and liveness.** A basic block runs from its first instruction to its last; liveness, a
  backward data-flow analysis, says which values may still be read at each point.
- **Local optimisation.** Constant folding, constant and copy propagation and value numbering inside a
  block; dead-code elimination over the whole function.
- **Instruction selection.** Each operation becomes the RISC-V instructions that compute it, with
  immediates where the constant fits.
- **Register allocation by linear scan.** Live intervals visited in order, with the farthest-ending one
  spilled when the registers run out; each interval is visited once, against at most as many active
  intervals as there are registers.
- **Calling convention and frames.** Who saves which register, where arguments and results travel, and
  how each call builds and removes its frame.

The full explanation is in [Code generation: three-address code, optimisation and RISC-V](../notes/code-generation.md).

## Tests

- **Three-address code** ([tac/tac_test.go](tac/tac_test.go)): the code of each construct, worked out
  by hand: temporaries, globals, `&&` and `||` as values and as conditions, loops, `else if`, two locals
  of one name, calls as statements, `while (true)`; the basic blocks and live variables of a loop; the
  helpers of the instructions. Every sample run as three-address code prints what the interpreter of the
  semantic analysis prints.
- **The optimiser** ([opt/opt_test.go](opt/opt_test.go)): each pass alone on code where its effect is
  known, among them a division by 0 that must stay and a value that must not cross a block. **A
  comparison with a reference**: 400 random programs, run as three-address code before the optimiser,
  after each pass alone and after all of them, print what the interpreter prints and stop with the same
  runtime error. A second run of the passes changes nothing.
- **The back end** ([riscv/riscv_test.go](riscv/riscv_test.go)): linear scan on a function worked out by
  hand; the registers of variables live across a call; **a property** of every allocation of 80 random
  programs with 0, 1, 2, 3, 5 and 14 registers: no two variables live at once share a register, none live
  across a call is in `t0`–`t2`, and every saved register used is saved; the instructions chosen for each
  operation and branch; the calling convention with nine arguments; names that look like registers; a
  frame too large.
- **End to end** ([check/check_test.go](check/check_test.go)): the nine sample programs of the compiler,
  compiled with and without the optimiser and with 14, 2 and 0 registers, run in RARS and print what the
  interpreter prints, with the same runtime error and exit status; so do 16 random programs; the trace of
  a run has the format of the cache simulator, which replays it and counts as many accesses; the optimiser
  makes `leftovers.tatu` run fewer instructions.
- **Traces** ([sim/sim_test.go](sim/sim_test.go)): the format, its comments, decimal addresses and
  mistakes; the counts of a trace.
- **Random programs** ([internal/randprog](internal/randprog/randprog.go)): 300 of them pass the semantic
  analysis, and one seed always gives the same program.
- **Command** ([internal/cli/cli_test.go](internal/cli/cli_test.go)): each command, colours and
  `NO_COLOR`, the messages and exit status of mistakes. `TestDemo` plays the demonstration, whose fourteen
  steps fail when their output is not what they describe.

```sh
./run compilers/back-end test
```

`test.sh` sets `TATUC_REQUIRE_RARS`, so that in the image a missing RARS fails the tests instead of
skipping them.

## Limitations

- `fold` and `cse` look inside one basic block: a constant assigned before a loop, such as `greedy` in
  the pantry, is not carried into it. There is no global constant propagation, no loop optimisation and
  no inlining.
- `cse` does not reuse a load of a global: a call may change any global, and the pass does not track which.
- The allocator spills a whole interval: a spilled variable is loaded before every use even where a
  register would be free for part of its range. Intervals have no holes, and there is no coalescing of
  copies, so `x = y` is a `mv` even where `x` and `y` could share a register.
- Every function saves `ra` and `s0`, even a leaf that calls nothing.
- A frame holds at most 2032 bytes, the most that the 12-bit immediates of the prologue reach; a larger
  one is an error. A branch reaches 4 KiB, so a function of more than about a thousand instructions may
  not assemble.
- The code is written for RARS: its system calls and its start at the top of `.text`. It was not run in
  Ripes, and a division by zero uses a system call that Ripes 2.0 does not list.
- `print` writes each number with a system call of its own; output is not buffered.
- The native commands were not run; the tests and the demonstration ran in the image.

## Beyond the assignment

- **Four passes instead of one.** Besides constant folding, common-subexpression elimination,
  dead-code elimination by liveness and the clean-up of jumps; `--passes` turns each on or off.
- **A comparison with the interpreter.** `tatuc check` runs a program six ways and compares each with
  the interpreter of the semantic analysis, and the tests do it for every sample and for random
  programs, which [internal/randprog](internal/randprog/randprog.go) writes.
- **Instruction counts with and without the optimiser.** `tatuc stats` counts the instructions as
  written; `tatuc counts` counts the instructions run, from the trace:

  ```text
  $ tatuc counts examples/leftovers.tatu examples/pantry.tatu
    program                  optimiser  instructions run  data reads  data writes  stack accesses  stack bytes
    ──────────────────────────────────────────────────────────────────────────────────────────────────────────
    examples/leftovers.tatu  off                     188          18           15              30           32
                             on            155 (−17.6 %)          18           15              30           32
    examples/pantry.tatu     off                     428          54           40              56           24
                             on             425 (−0.7 %)          54           40              56           24
  ```

- **Spills on demand.** `--registers N` shrinks the register file, and `tatuc alloc --steps` tells each
  decision of the linear scan.
- **The control-flow graph for Graphviz.** `tatuc cfg --dot examples/pantry.tatu | dot -Tsvg` draws the
  basic blocks, with the fall-through of each branch dashed.
- **Runtime errors.** A division by zero stops the compiled program with the message and position the
  interpreter gives.
- **The trace in the cache.** `tatuc trace --cache` replays the run in the cache simulator of the
  computer organisation area.
- **A demonstration.** `./run compilers/back-end demo` plays fourteen steps, from three-address code to
  the cache, without input.

## References

- AHO, A. V.; LAM, M. S.; SETHI, R.; ULLMAN, J. D. Compiladores: princípios, técnicas e ferramentas. 2. ed.
  Pearson Addison Wesley, 2008. See [compilers references](../../docs/references/compilers.md).
- POLETTO, M.; SARKAR, V. Linear scan register allocation. ACM Transactions on Programming Languages and
  Systems, 21(5), 1999.
- PATTERSON, D. A.; HENNESSY, J. L. Computer organization and design RISC-V edition. 2nd ed. Morgan
  Kaufmann/Elsevier, 2021. See [computer organisation references](../../docs/references/computer-organization.md).
