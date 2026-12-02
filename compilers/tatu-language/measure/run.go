// Package measure compares the code the compiler writes for a routine with the same routine written by
// hand: it runs both in RARS with rars-trace, counts what each routine and each whole program did, and
// replays the two traces in the cache simulator of this repository.
package measure

import (
	"bytes"
	"errors"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"slices"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/sim"
)

// The text segment of RARS starts at textStart, and the data segment at dataStart.
const (
	textStart = 0x00400000
	dataStart = 0x10010000
)

// Available reports whether rars, rars-trace and python3 are on the PATH.
func Available() bool {
	for _, name := range []string{"rars", "rars-trace", "python3"} {
		if _, err := exec.LookPath(name); err != nil {
			return false
		}
	}
	return true
}

// Symbol is a label of the text segment and its address.
type Symbol struct {
	Name    string
	Address uint32
}

// Image is a program as RARS assembles it.
type Image struct {
	Symbols []Symbol // the labels asked for, by address
	Text    []uint32 // the machine instructions, from textStart
}

// magic marks the table of addresses in the data segment; no program of this work holds it.
const magic = 0x7a7a5a5a

// Assemble assembles the files and finds the addresses of labels. It adds a file with a table of them to
// the data segment, which changes no instruction, and reads the table from the dump that RARS writes. The
// labels must be global, or in the last file.
func Assemble(files, labels []string) (*Image, error) {
	dir, err := os.MkdirTemp("", "tatu")
	if err != nil {
		return nil, err
	}
	defer os.RemoveAll(dir)
	table := filepath.Join(dir, "table.s")
	text := fmt.Sprintf("\n    .data\n    .align 2\n    .word 0x%x, %s\n", magic, strings.Join(labels, ", "))
	if err := os.WriteFile(table, []byte(text), 0o644); err != nil {
		return nil, err
	}
	dump := func(segment string) string { return filepath.Join(dir, segment+".hex") }
	args := []string{"a", "ae2", "me", "dump", ".data", "HexText", dump("data"), "dump", ".text", "HexText", dump("text")}
	if _, stderr, status, err := java(dir, "", "rars", append(append(args, files...), table)...); err != nil {
		return nil, err
	} else if status != 0 {
		return nil, fmt.Errorf("RARS did not assemble the program:\n%s", stderr)
	}
	data, err := readHex(dump("data"))
	if err != nil {
		return nil, err
	}
	img := &Image{}
	if img.Text, err = readHex(dump("text")); err != nil {
		return nil, err
	}
	at := slices.Index(data, magic)
	if at < 0 || at+len(labels) >= len(data) {
		return nil, errors.New("the table of addresses is not in the dump of the data segment")
	}
	for i, name := range labels {
		if address := data[at+1+i]; address >= textStart && address < dataStart {
			img.Symbols = append(img.Symbols, Symbol{name, address})
		}
	}
	slices.SortStableFunc(img.Symbols, func(a, b Symbol) int { return int(a.Address) - int(b.Address) })
	return img, nil
}

func readHex(name string) ([]uint32, error) {
	data, err := os.ReadFile(name)
	if err != nil {
		return nil, err
	}
	var out []uint32
	for _, word := range strings.Fields(string(data)) {
		v, err := strconv.ParseUint(word, 16, 32)
		if err != nil {
			return nil, fmt.Errorf("%s: %q is not a word in hexadecimal", filepath.Base(name), word)
		}
		out = append(out, uint32(v))
	}
	return out, nil
}

// Range returns the addresses from a label up to the next one, or up to the end of the text.
func (m *Image) Range(name string) (from, to uint32, err error) {
	for i, s := range m.Symbols {
		if s.Name != name {
			continue
		}
		if i+1 < len(m.Symbols) {
			return s.Address, m.Symbols[i+1].Address, nil
		}
		return s.Address, textStart + uint32(4*len(m.Text)), nil
	}
	return 0, 0, fmt.Errorf("no routine is called %s", name)
}

// Frame is the size of the frame a routine makes: the most it subtracts from sp in one addi sp, sp, -N.
func (m *Image) Frame(name string) (int, error) {
	from, to, err := m.Range(name)
	if err != nil {
		return 0, err
	}
	frame := 0
	for _, word := range m.Text[(from-textStart)/4 : (to-textStart)/4] {
		const addiSpSp = 2<<15 | 0<<12 | 2<<7 | 0x13 // rs1 = sp, funct3 = 0, rd = sp, opcode OP-IMM
		if word&0xfffff == addiSpSp {
			frame = max(frame, -int(int32(word)>>20))
		}
	}
	return frame, nil
}

// Cost is what one or more routines did in a run.
type Cost struct {
	Written int // machine instructions they have
	Calls   int // how many times the first routine was entered
	Run     int // instructions run
	Loads   int // data reads they made
	Stores  int // data writes they made
}

// Routines adds up the accesses of a trace that were made while running the given routines. A data access
// belongs to the instruction fetched before it.
func (m *Image) Routines(trace []sim.Access, names ...string) (Cost, error) {
	type span struct{ from, to uint32 }
	var spans []span
	var c Cost
	for _, name := range names {
		from, to, err := m.Range(name)
		if err != nil {
			return c, err
		}
		spans = append(spans, span{from, to})
		c.Written += int(to-from) / 4
	}
	inside := false
	for _, a := range trace {
		switch a.Kind {
		case 'I':
			inside = slices.ContainsFunc(spans, func(s span) bool { return a.Address >= s.from && a.Address < s.to })
			if inside {
				c.Run++
			}
			if a.Address == spans[0].from {
				c.Calls++
			}
		case 'R':
			if inside {
				c.Loads++
			}
		case 'W':
			if inside {
				c.Stores++
			}
		}
	}
	return c, nil
}

// Record runs the files with rars-trace, with stdin as their input, and writes the trace to a file.
func Record(trace string, stdin string, files []string) (stdout string, accesses []sim.Access, err error) {
	dir, err := os.MkdirTemp("", "tatu")
	if err != nil {
		return "", nil, err
	}
	defer os.RemoveAll(dir)
	out, stderr, status, err := java(dir, stdin, "rars-trace", append([]string{trace}, files...)...)
	switch {
	case err != nil:
		return "", nil, err
	case status != 0 || stderr != "":
		return "", nil, fmt.Errorf("the run ended with status %d:\n%s", status, stderr)
	}
	f, err := os.Open(trace)
	if err != nil {
		return "", nil, err
	}
	defer f.Close()
	accesses, err = sim.ParseTrace(f)
	return out, accesses, err
}

// java runs a tool of the riscv image with the preferences of Java kept in dir, because two runs at once
// would fight over the lock of those of the user. It drops the line where Java says it read the option.
func java(dir, stdin, name string, args ...string) (stdout, stderr string, status int, err error) {
	prefs := filepath.Join(dir, "prefs")
	if err := os.MkdirAll(filepath.Join(prefs, ".java", ".userPrefs"), 0o755); err != nil {
		return "", "", 0, err
	}
	cmd := exec.Command(name, args...)
	cmd.Env = append(os.Environ(), "JAVA_TOOL_OPTIONS=-Djava.util.prefs.userRoot="+prefs)
	cmd.Stdin = strings.NewReader(stdin)
	var out, errs bytes.Buffer
	cmd.Stdout, cmd.Stderr = &out, &errs
	err = cmd.Run()
	var exit *exec.ExitError
	if errors.As(err, &exit) {
		status, err = exit.ExitCode(), nil
	}
	var keep strings.Builder
	for line := range strings.Lines(errs.String()) {
		if !strings.HasPrefix(line, "Picked up JAVA_TOOL_OPTIONS") && strings.TrimSpace(line) != "" {
			keep.WriteString(line)
		}
	}
	return out.String(), keep.String(), status, err
}
