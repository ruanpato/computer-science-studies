// Package sim runs generated assembly in RARS, the RISC-V simulator of the riscv image, from the
// command line, and reads the memory traces that rars-trace records.
package sim

import (
	"bufio"
	"bytes"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"strings"
)

// MaxSteps is the most instructions a run in RARS may take before it is stopped.
const MaxSteps = 20_000_000

// Available reports whether the rars command is on the PATH.
func Available() bool {
	_, err := exec.LookPath("rars")
	return err == nil
}

// TraceAvailable reports whether the rars-trace command is on the PATH.
func TraceAvailable() bool {
	_, err := exec.LookPath("rars-trace")
	return err == nil
}

// ErrNoRARS says what to do when RARS is missing.
var ErrNoRARS = errors.New("rars is not on the PATH: run this in the riscv image, with ./run compilers/back-end run, or install RARS 1.6 and a script named rars that runs java -jar rars1_6.jar nc")

// Run is the outcome of one run of a program.
type Run struct {
	Stdout string
	Stderr string // what the program wrote on standard error, without the messages of RARS
	Status int    // the exit status: the value given to the exit call, modulo 256
}

// Execute assembles and runs a program in RARS, with stdin as its input. RARS exits with status 2 when
// the program does not assemble and 3 when the simulation stops with an error; both come back as an
// error, with what RARS said.
func Execute(asm string, stdin io.Reader) (*Run, error) {
	if !Available() {
		return nil, ErrNoRARS
	}
	dir, err := os.MkdirTemp("", "tatuc")
	if err != nil {
		return nil, err
	}
	defer os.RemoveAll(dir)
	file := filepath.Join(dir, "program.s")
	if err := os.WriteFile(file, []byte(asm), 0o644); err != nil {
		return nil, err
	}
	// ae2: status 2 when the program does not assemble; se3: 3 on a runtime error of the simulator;
	// me: the messages of RARS on standard error; the number: the most steps.
	cmd := java(dir, "rars", "ae2", "se3", "me", strconv.Itoa(MaxSteps), file)
	cmd.Stdin = stdin
	var out, errs bytes.Buffer
	cmd.Stdout, cmd.Stderr = &out, &errs
	err = cmd.Run()
	status := 0
	var exit *exec.ExitError
	if errors.As(err, &exit) {
		status = exit.ExitCode()
	} else if err != nil {
		return nil, err
	}
	stderr := cleanMessages(errs.String())
	switch {
	case strings.Contains(stderr, "maximum step limit"):
		return nil, fmt.Errorf("RARS stopped the program after %d steps; it may loop forever", MaxSteps)
	case status == 2 && strings.Contains(stderr, "Error"):
		return nil, fmt.Errorf("RARS did not assemble the program:\n%s", stderr)
	case status == 3 && strings.Contains(stderr, "Error"):
		return nil, fmt.Errorf("the simulation stopped with an error:\n%s", stderr)
	}
	return &Run{Stdout: out.String(), Stderr: stderr, Status: status}, nil
}

// cleanMessages drops the lines that RARS and Java write themselves: the end of the run, the option.
func cleanMessages(s string) string {
	var keep []string
	for _, line := range strings.SplitAfter(s, "\n") {
		t := strings.TrimSpace(line)
		if t != "" && t != "Program terminated by calling exit" && !strings.HasPrefix(t, "Picked up JAVA_TOOL_OPTIONS") {
			keep = append(keep, line)
		}
	}
	return strings.Join(keep, "")
}

// Record runs a program with rars-trace and writes its memory accesses to trace.
func Record(asm, trace string, stdin io.Reader) (*Run, error) {
	if !TraceAvailable() {
		return nil, errors.New("rars-trace is not on the PATH: run this in the riscv image, with ./run compilers/back-end run")
	}
	dir, err := os.MkdirTemp("", "tatuc")
	if err != nil {
		return nil, err
	}
	defer os.RemoveAll(dir)
	file := filepath.Join(dir, "program.s")
	if err := os.WriteFile(file, []byte(asm), 0o644); err != nil {
		return nil, err
	}
	cmd := java(dir, "rars-trace", trace, file)
	cmd.Stdin = stdin
	var out, errs bytes.Buffer
	cmd.Stdout, cmd.Stderr = &out, &errs
	err = cmd.Run()
	status := 0
	var exit *exec.ExitError
	if errors.As(err, &exit) {
		status = exit.ExitCode()
	} else if err != nil {
		return nil, err
	}
	return &Run{Stdout: out.String(), Stderr: cleanMessages(errs.String()), Status: status}, nil
}

// Counts sums up a trace.
type Counts struct {
	Fetches     int // instruction fetches: one per instruction run
	Reads       int // data reads
	Writes      int // data writes
	StackReads  int // reads at or above StackFloor: the stack
	StackWrites int
	StackBytes  int // how far below its first value sp went, from the lowest stack address touched
}

// StackFloor is an address below every address of the stack and above the data segment, in the memory
// configuration RARS uses by default: the stack starts at 0x7fffeffc and grows down; the data segment
// starts at 0x10010000.
const StackFloor = 0x70000000

// StackTop is the value of sp when a program starts in RARS.
const StackTop = 0x7fffeffc

// Access is one line of a trace.
type Access struct {
	Kind    byte // I, R or W
	Address uint32
	Size    int
}

// ParseTrace reads a trace in the format of the cache simulator of this repository: one access per
// line, the kind (I, R or W, in either case), the address in hexadecimal with 0x or in decimal, and
// the size in bytes, 4 when it is left out; # starts a comment, and blank lines are skipped.
func ParseTrace(r io.Reader) ([]Access, error) {
	var out []Access
	sc := bufio.NewScanner(r)
	line := 0
	for sc.Scan() {
		line++
		text := sc.Text()
		if i := strings.IndexByte(text, '#'); i >= 0 {
			text = text[:i]
		}
		fields := strings.Fields(text)
		if len(fields) == 0 {
			continue
		}
		if len(fields) > 3 {
			return nil, fmt.Errorf("line %d: %d fields; an access is a kind, an address and a size", line, len(fields))
		}
		kind := strings.ToUpper(fields[0])
		if kind != "I" && kind != "R" && kind != "W" {
			return nil, fmt.Errorf("line %d: the kind %q is not I, R or W", line, fields[0])
		}
		addr, err := strconv.ParseUint(fields[1], 0, 32)
		if err != nil {
			return nil, fmt.Errorf("line %d: the address %q is not a number of 32 bits", line, fields[1])
		}
		size := 4
		if len(fields) == 3 {
			size, err = strconv.Atoi(fields[2])
			if err != nil || size < 1 {
				return nil, fmt.Errorf("line %d: the size %q is not a positive number", line, fields[2])
			}
		}
		out = append(out, Access{Kind: kind[0], Address: uint32(addr), Size: size})
	}
	return out, sc.Err()
}

// Count sums up the accesses of a trace.
func Count(accesses []Access) Counts {
	var c Counts
	lowest := uint32(StackTop)
	for _, a := range accesses {
		stack := a.Address >= StackFloor
		switch a.Kind {
		case 'I':
			c.Fetches++
			continue
		case 'R':
			c.Reads++
			if stack {
				c.StackReads++
			}
		case 'W':
			c.Writes++
			if stack {
				c.StackWrites++
			}
		}
		if stack && a.Address < lowest {
			lowest = a.Address
		}
	}
	c.StackBytes = int(StackTop - lowest)
	return c
}

// java makes the command of a tool that runs on Java, with the preferences of Java kept in dir: two
// runs at once would otherwise fight over the lock of the preferences of the user, and Java would
// write a warning on standard error. Java says on standard error that it picked up the option, and
// cleanMessages drops that line.
func java(dir, name string, args ...string) *exec.Cmd {
	prefs := filepath.Join(dir, "prefs")
	// Made beforehand, so that Java does not log that it made it.
	_ = os.MkdirAll(filepath.Join(prefs, ".java", ".userPrefs"), 0o755)
	cmd := exec.Command(name, args...)
	cmd.Env = append(os.Environ(), "JAVA_TOOL_OPTIONS=-Djava.util.prefs.userRoot="+prefs)
	return cmd
}
