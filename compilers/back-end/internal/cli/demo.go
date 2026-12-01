package cli

import (
	"bytes"
	"fmt"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/sim"
)

type demoStep struct {
	title    string
	explain  string
	args     []string
	status   int
	expect   []string // text the output must contain
	rars     bool     // the step runs RARS
	maxLines int      // show only the first lines of a long output; 0 shows all
	tail     int      // and this many lines of its end
}

var demoSteps = []demoStep{
	{
		title:   "From the annotated tree to three-address code",
		explain: "Each operator of the tree becomes one instruction with at most three addresses; a value without a name gets a temporary. Nothing is computed yet: 3 * 4 is an instruction.",
		args:    []string{"tac", "--no-opt", "examples/first-burrow.tatu"},
		expect:  []string{"function main(): int", "t1 = 3 * 4", "rooms = 2 + t1", "return rooms"},
	},
	{
		title:    "Jumping code for conditions",
		explain:  "A condition jumps straight to the code it chooses, and && jumps past its right operand when the left one decides. The loop of dig tests its condition at the top and jumps back from the bottom.",
		args:     []string{"tac", "--no-opt", "examples/burrows.tatu"},
		expect:   []string{"if burrows <= 0 goto L2", "t1 = call too_cold(t2)", "if t1 != 0 goto L2", "goto L1"},
		maxLines: 42,
	},
	{
		title:    "The optimiser, pass by pass",
		explain:  "Constants fold and propagate inside each block, the second beetles * 3 becomes a copy of the first, values nobody reads go, and so does a branch that can never run. Each change is listed with its pass and round.",
		args:     []string{"opt", "examples/leftovers.tatu"},
		expect:   []string{"per_night = t1 / 1200 → per_night = 3", "cse t3 = beetles * 3 → t3 = t2", "removed the block B4, which no path reaches", "27 instructions → 18"},
		maxLines: 52,
		tail:     1,
	},
	{
		title:    "Basic blocks and liveness",
		explain:  "The control-flow graph of each function: every block with where control comes from and goes to, and the variables live on entry and on exit. Liveness tells dead-code elimination what nobody reads, and the allocator how long each value must stay.",
		args:     []string{"cfg", "examples/pantry.tatu"},
		expect:   []string{"L1 from B0, L3 to L2, B2", "live in: night greedy", "live out: night greedy bites"},
		maxLines: 42,
	},
	{
		title:    "Registers by linear scan",
		explain:  "Each variable lives from its first write to its last read, numbered by the instructions listed above the table. A variable live across a call takes a saved register, s1–s11, which the callee restores; the others try t0–t2 first.",
		args:     []string{"alloc", "examples/crowded.tatu"},
		expect:   []string{"iara parameter entry–8 s6", "frame: 32 bytes; saved registers: s1 s2 s3 s4 s5 s6", "night local 2–9 yes s1"},
		maxLines: 33,
		tail:     12,
	},
	{
		title:    "When the registers run out",
		explain:  "With only t0 and t1, a variable live across a call finds no saved register and is spilled: it lives in the frame, below ra and s0, and every use loads it into a scratch register. The others share t0 and t1 as their intervals end.",
		args:     []string{"alloc", "--registers", "2", "--steps", "examples/pantry.tatu"},
		expect:   []string{"night lives across a call and no saved register is free; night is spilled", "night local 0–17 yes -12(s0)", "bites gets t0"},
		maxLines: 8,
		tail:     32,
	},
	{
		title:    "The assembly",
		explain:  "The prologue makes a frame of a multiple of 16 bytes and saves ra, s0 and the saved registers it uses; arguments go in a0–a7 and the result comes back in a0. Each instruction of three-address code is a comment above its RISC-V.",
		args:     []string{"asm", "examples/pantry.tatu"},
		expect:   []string{"fn_appetite:", "rem t0, t0, t4", "sw s1, -12(s0)", "jal ra, fn_appetite", "lw ra, 12(sp)", "ret"},
		maxLines: 40,
	},
	{
		title:    "Arguments past the eighth",
		explain:  "census takes nine parameters: the first eight travel in a0–a7, the ninth on the stack, at the bottom of the caller's frame, where the callee finds it at 0(s0).",
		args:     []string{"asm", "examples/crowded.tatu"},
		expect:   []string{"lw s6, 0(s0) # parameter iara, from the stack", "argument 9, on the stack"},
		maxLines: 28,
	},
	{
		title:   "Running in RARS",
		explain: "The assembly runs in RARS, without its window. main returns how many times dig was called, which becomes the exit status.",
		args:    []string{"run", "examples/tunnels.tatu"},
		status:  28,
		expect:  []string{"8 15", "9 28", "12 1"},
		rars:    true,
	},
	{
		title:   "A runtime error",
		explain: "RISC-V divides by zero without complaint, so the code checks each divisor that is not a constant and stops with the message of the interpreter, the position included.",
		args:    []string{"run", "examples/crumbs.tatu"},
		status:  ExitRejected,
		expect:  []string{"1 12", "3:19: runtime error: division by zero"},
		rars:    true,
	},
	{
		title:   "Compared with the interpreter",
		explain: "The same program compiled four ways, and its three-address code before and after the optimiser, against the interpreter of the semantic analysis: each prints the same and exits the same.",
		args:    []string{"check", "examples/winter.tatu"},
		expect:  []string{"RARS, optimised, 2 registers exit status 0 ✔", "RARS, not optimised, no registers exit status 0 ✔", "4 5"},
		rars:    true,
	},
	{
		title:   "Instructions run, with and without the optimiser",
		explain: "Counted from the memory trace of each run: one fetch per instruction, and the loads and stores, many of them on the stack.",
		args:    []string{"counts", "examples/pantry.tatu", "examples/leftovers.tatu"},
		expect:  []string{"155 (−17.6 %)", "425 (−0.7 %)"},
		rars:    true,
	},
	{
		title:    "A memory trace, replayed in the cache simulator",
		explain:  "rars-trace records every access of the run in the format of the cache simulator of computer-organization, which replays it: 1 KiB, four ways, blocks of 16 bytes. Instruction fetches and the stack frames make up most of the trace.",
		args:     []string{"trace", "--cache", "examples/pantry.tatu"},
		expect:   []string{"12 0", "build/traces/pantry.trace: 519 accesses", "fetches (I) 425 408 17", "Misses by cause"},
		rars:     true,
		maxLines: 22,
	},
	{
		title:   "What the optimiser saves",
		explain: "Instructions as written, for the sample programs: the three-address code and the assembly, without and with the optimiser.",
		args:    []string{"stats", "examples/pantry.tatu", "examples/leftovers.tatu", "examples/tunnels.tatu", "examples/crowded.tatu", "examples/winter.tatu", "examples/burrows.tatu"},
		expect:  []string{"examples/leftovers.tatu 27 18 86 67 22.1 %"},
	},
}

// Demo plays every step of the tour and returns ExitOK, or ExitError at the first step whose output is
// not what the step describes. The sample programs come from the program itself. The steps that run
// RARS are skipped, with a note, where rars and rars-trace are not on the PATH.
func Demo(env Env, color bool) int {
	p := paint(color)
	inner := env
	inner.ReadFile = func(name string) ([]byte, error) {
		if data, ok := readSample(name); ok {
			return data, nil
		}
		return env.ReadFile(name)
	}
	inner.Color = color
	rars := sim.Available() && sim.TraceAvailable()
	skipped := 0
	for i, step := range demoSteps {
		fmt.Fprintf(env.Stdout, "%s %s\n", p.cyan(fmt.Sprintf("━━ %d/%d", i+1, len(demoSteps))), p.bold(step.title))
		fmt.Fprintf(env.Stdout, "%s\n", p.dim(wrap(step.explain, 100, "   ")))
		fmt.Fprintf(env.Stdout, "%s tatuc %s\n", p.yellow("$"), strings.Join(step.args, " "))
		if step.rars && !rars {
			fmt.Fprintf(env.Stdout, "%s skipped: rars and rars-trace are not on the PATH; the riscv image has them\n\n", p.yellow("—"))
			skipped++
			continue
		}
		var out bytes.Buffer
		inner.Stdout, inner.Stderr = &out, &out
		args := step.args
		if !color {
			args = append([]string{args[0], "--no-color"}, args[1:]...)
		}
		status := Main(args, inner)
		env.Stdout.Write([]byte(clip(out.String(), step.maxLines, step.tail)))
		plain := squeeze(stripANSI(out.String()))
		var missing []string
		for _, want := range step.expect {
			if !strings.Contains(plain, squeeze(want)) {
				missing = append(missing, want)
			}
		}
		if status != step.status || len(missing) > 0 {
			fmt.Fprintf(env.Stdout, "%s step %d exited with %d (expected %d)", p.red("✘"), i+1, status, step.status)
			if len(missing) > 0 {
				fmt.Fprintf(env.Stdout, " and did not print %q", missing)
			}
			fmt.Fprintln(env.Stdout)
			return ExitError
		}
		fmt.Fprintln(env.Stdout)
	}
	if skipped > 0 {
		fmt.Fprintf(env.Stdout, "%s %d steps showed what they describe; %d needed RARS and were skipped.\n",
			p.yellow("✔"), len(demoSteps)-skipped, skipped)
		return ExitOK
	}
	fmt.Fprintf(env.Stdout, "%s all %d steps showed what they describe.\n", p.green("✔"), len(demoSteps))
	return ExitOK
}

// clip keeps the first lines and the last tail lines of a text, and says how many it skipped.
func clip(text string, lines, tail int) string {
	if lines == 0 {
		return text
	}
	all := strings.SplitAfter(text, "\n")
	if all[len(all)-1] == "" {
		all = all[:len(all)-1]
	}
	if len(all) <= lines+tail {
		return text
	}
	cut := len(all) - lines - tail
	return strings.Join(all[:lines], "") + fmt.Sprintf("   … %d more lines\n", cut) + strings.Join(all[len(all)-tail:], "")
}

func wrap(text string, width int, indent string) string {
	var lines []string
	line := indent
	for _, word := range strings.Fields(text) {
		if len([]rune(line))+len([]rune(word))+1 > width && line != indent {
			lines = append(lines, strings.TrimRight(line, " "))
			line = indent
		}
		line += word + " "
	}
	return strings.Join(append(lines, strings.TrimRight(line, " ")), "\n")
}

// squeeze turns every run of blanks into one space, so that the expected text of a step does not
// depend on the width of a column.
func squeeze(s string) string { return strings.Join(strings.Fields(s), " ") }
