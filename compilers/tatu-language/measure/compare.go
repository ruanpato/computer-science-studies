package measure

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"sync"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/compiler"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/sim"
	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/samples"
)

// Hand is a version of a routine written by hand, in a program that prints what the sample prints.
type Hand struct {
	Name     string
	Files    []string              // the program first, from the root of the repository
	Input    func(size int) string // what the program reads
	Routines []string              // the routine first, then the ones only it calls
}

// Comparison is a sample of this work next to versions of it written by hand.
type Comparison struct {
	Name     string // the sample
	Title    string
	Function string // the function of the sample that is compared
	Variable string // the local of main that holds the size
	Unit     string // what the size counts
	Max      int    // the largest size whose numbers fit in an int
	Hand     []Hand
}

func lines(numbers ...int) string {
	var b strings.Builder
	for _, n := range numbers {
		fmt.Fprintln(&b, n)
	}
	return b.String()
}

const (
	stirlingFolder = "computer-organization/stirling-triangles"
	riscvFolder    = "computer-organization/riscv"
	handFolder     = "compilers/tatu-language/hand"
)

func stirling(kind int) []Hand {
	return []Hand{{
		Name:     "by hand",
		Files:    []string{stirlingFolder + "/programs/words.s", stirlingFolder + "/lib/words.s", riscvFolder + "/lib/io.s"},
		Input:    func(rows int) string { return lines(kind, rows) },
		Routines: []string{fmt.Sprintf("stirling%d_word", kind)},
	}}
}

// Comparisons lists the samples that have a version written by hand.
func Comparisons() []Comparison {
	return []Comparison{
		{
			Name: "factorial", Title: "Factorials by recursion", Function: "factorial", Variable: "last", Unit: "0! to N!", Max: 12,
			Hand: []Hand{
				{
					Name:     "by hand, shifts and adds",
					Files:    []string{handFolder + "/factorials.s", riscvFolder + "/lib/recursion.s", riscvFolder + "/lib/arithmetic.s"},
					Input:    func(last int) string { return lines(last) },
					Routines: []string{"factorial", "multiply"},
				},
				{
					Name:     "by hand, with mul",
					Files:    []string{handFolder + "/factorials.s", handFolder + "/factorial_mul.s"},
					Input:    func(last int) string { return lines(last) },
					Routines: []string{"factorial"},
				},
			},
		},
		{
			Name: "stirling-first", Title: "Stirling numbers of the first kind", Function: "stirling1", Variable: "rows", Unit: "rows", Max: 13,
			Hand: stirling(1),
		},
		{
			Name: "stirling-second", Title: "Stirling numbers of the second kind", Function: "stirling2", Variable: "rows", Unit: "rows", Max: 15,
			Hand: stirling(2),
		},
	}
}

// Find returns the comparison of a sample.
func Find(name string) (Comparison, bool) {
	all := Comparisons()
	i := slices.IndexFunc(all, func(c Comparison) bool { return c.Name == name })
	if i < 0 {
		return Comparison{}, false
	}
	return all[i], true
}

// Source is the sample with another size: the number that main gives to c.Variable is the only change. Size
// 0 keeps the one in the file.
func (c Comparison) Source(size int) (src string, used int, err error) {
	s, ok := samples.Find(c.Name)
	if !ok {
		return "", 0, fmt.Errorf("no sample is called %s", c.Name)
	}
	declaration := regexp.MustCompile(`\bint ` + c.Variable + ` = (\d+);`)
	m := declaration.FindStringSubmatch(s.Source)
	if m == nil {
		return "", 0, fmt.Errorf("samples/%s.tatu does not declare int %s", c.Name, c.Variable)
	}
	if size == 0 {
		size, err = strconv.Atoi(m[1])
		return s.Source, size, err
	}
	if size < 1 || size > c.Max {
		return "", 0, fmt.Errorf("the size of %s goes from 1 to %d, not %d: the numbers after that do not fit in an int", c.Name, c.Max, size)
	}
	return declaration.ReplaceAllLiteralString(s.Source, fmt.Sprintf("int %s = %d;", c.Variable, size)), size, nil
}

// Result is what one version did.
type Result struct {
	Version string
	Output  string
	Routine Cost
	Frame   int        // bytes of the frame of the routine
	Whole   sim.Counts // the whole program, its loops and its printing included
	Stack   int        // how far below its first value sp went, in whole frames
	Trace   string     // the file with the trace
	Cache   []CacheRun // one for each of CacheSizes
}

// PerCall is the number of instructions run for each call of the routine.
func (r Result) PerCall() float64 { return float64(r.Routine.Run) / float64(r.Routine.Calls) }

// ErrNoTools says what to do where RARS or Python is missing.
var ErrNoTools = errors.New("a comparison needs rars, rars-trace and python3 on the PATH: run it in the riscv image, with ./run compilers/tatu-language run compare")

// Run measures every version of a comparison at one size: those written by hand, then the compiled one,
// with and without the optimiser. The traces go to folder, with the names of the versions. Root is the
// root of the repository.
func (c Comparison) Run(root, folder string, size int) ([]Result, error) {
	src, size, err := c.Source(size)
	if err != nil {
		return nil, err
	}
	if !Available() {
		return nil, ErrNoTools
	}
	if err := os.MkdirAll(folder, 0o755); err != nil {
		return nil, err
	}
	work, err := os.MkdirTemp("", "tatu")
	if err != nil {
		return nil, err
	}
	defer os.RemoveAll(work)
	type job struct {
		version, stdin  string
		files, routines []string
		labels          []string
	}
	var jobs []job
	for _, h := range c.Hand {
		j := job{version: h.Name, stdin: h.Input(size), routines: h.Routines}
		for _, f := range h.Files {
			file := filepath.Join(root, filepath.FromSlash(f))
			found, err := globals(file)
			if err != nil {
				return nil, err
			}
			j.files, j.labels = append(j.files, file), append(j.labels, found...)
		}
		jobs = append(jobs, j)
	}
	for _, optimised := range []bool{true, false} {
		o, version := compiler.Default(), "compiled"
		if !optimised {
			o.Passes, version = nil, "compiled, no optimiser"
		}
		res, err := compiler.Compile(src, o)
		if err != nil {
			return nil, err
		}
		j := job{version: version, routines: []string{"fn_" + c.Function}}
		asm := res.Asm.String()
		for _, f := range res.Optimised.Funcs {
			j.labels = append(j.labels, "fn_"+f.Name)
			// The compiler makes no label global, and the table of addresses is in a file of its own.
			asm = strings.Replace(asm, "\nfn_"+f.Name+":", "\n    .globl fn_"+f.Name+"\nfn_"+f.Name+":", 1)
		}
		j.files = []string{filepath.Join(work, slug(version)+".s")}
		if err := os.WriteFile(j.files[0], []byte(asm), 0o644); err != nil {
			return nil, err
		}
		jobs = append(jobs, j)
	}
	results := make([]Result, len(jobs))
	errs := make([]error, len(jobs))
	var wait sync.WaitGroup
	for i, j := range jobs {
		wait.Go(func() {
			trace := filepath.Join(folder, fmt.Sprintf("%s-%d-%s.trace", c.Name, size, slug(j.version)))
			results[i], errs[i] = measure(root, trace, j.stdin, j.files, j.labels, j.routines)
			results[i].Version = j.version
		})
	}
	wait.Wait()
	for i, err := range errs {
		if err != nil {
			return nil, fmt.Errorf("%s, %s: %w", c.Name, jobs[i].version, err)
		}
	}
	return results, nil
}

func measure(root, trace, stdin string, files, labels, routines []string) (Result, error) {
	r := Result{Trace: trace}
	img, err := Assemble(files, labels)
	if err != nil {
		return r, err
	}
	out, accesses, err := Record(trace, stdin, files)
	if err != nil {
		return r, err
	}
	r.Output, r.Whole = out, sim.Count(accesses)
	r.Stack = (r.Whole.StackBytes + 15) / 16 * 16
	if r.Routine, err = img.Routines(accesses, routines...); err != nil {
		return r, err
	}
	if r.Frame, err = img.Frame(routines[0]); err != nil {
		return r, err
	}
	for _, size := range CacheSizes {
		run, err := Replay(root, trace, size)
		if err != nil {
			return r, err
		}
		if run.Total.Accesses != len(accesses) {
			return r, fmt.Errorf("the cache simulator replayed %d accesses of %d", run.Total.Accesses, len(accesses))
		}
		r.Cache = append(r.Cache, run)
	}
	return r, nil
}

func slug(version string) string {
	return strings.ReplaceAll(strings.ReplaceAll(version, ",", ""), " ", "-")
}

var globalLine = regexp.MustCompile(`(?m)^\s*\.globl\s+(\w+)`)

// globals lists the labels that a file of assembly makes global.
func globals(file string) ([]string, error) {
	data, err := os.ReadFile(file)
	if err != nil {
		return nil, err
	}
	var out []string
	for _, m := range globalLine.FindAllStringSubmatch(string(data), -1) {
		out = append(out, m[1])
	}
	return out, nil
}

// Root finds the root of this repository: the folder, from the current one up, that holds the programs
// written by hand and the cache simulator.
func Root() (string, error) {
	start, err := os.Getwd()
	if err != nil {
		return "", err
	}
	for dir := start; ; dir = filepath.Dir(dir) {
		if _, err := os.Stat(filepath.Join(dir, filepath.FromSlash(stirlingFolder), "lib", "words.s")); err == nil {
			return dir, nil
		}
		if dir == filepath.Dir(dir) {
			return "", errors.New("the programs written by hand are in computer-organization: run this inside a copy of the repository")
		}
	}
}

// Listing is the code of one routine of a file of assembly, without comments, from its label to the line
// before the next global label or comment block.
func Listing(asm, label string) []string {
	var out []string
	inside := false
	for line := range strings.Lines(asm) {
		code, _, _ := strings.Cut(line, "#")
		code = strings.TrimRight(code, " \t\r\n")
		switch {
		case strings.TrimSpace(code) == label+":":
			inside = true
		case inside && (strings.TrimSpace(line) == "" || strings.HasPrefix(line, "#")):
			return out
		}
		if inside && strings.TrimSpace(code) != "" {
			fields := strings.Fields(code)
			text := strings.Join(fields, " ")
			if !strings.HasSuffix(text, ":") {
				text = fmt.Sprintf("    %-5s %s", fields[0], strings.Join(fields[1:], " "))
			}
			out = append(out, strings.TrimRight(text, " "))
		}
	}
	return out
}
