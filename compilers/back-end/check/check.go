// Package check runs a Tatu program in three ways and compares what each prints: the interpreter of the
// semantic analysis, which walks the annotated tree and is the reference; the three-address code, as
// generated and as optimised; and the RISC-V assembly in RARS, compiled with each set of options.
package check

import (
	"errors"
	"fmt"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/compiler"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/opt"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/sim"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/tac"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/interp"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
)

// Outcome is what a run of a program shows from outside: what it prints, the message of a runtime
// error, and the exit status, which is the result of main modulo 256, 0 for a main that returns
// nothing, and 1 after a runtime error.
type Outcome struct {
	Stdout string
	Stderr string
	Status int
}

func (o Outcome) String() string {
	s := fmt.Sprintf("exit status %d", o.Status)
	if o.Stderr != "" {
		s += ", " + strings.TrimSpace(o.Stderr)
	}
	return s
}

// Mode is one way of compiling a program.
type Mode struct {
	Name    string
	Options compiler.Options
}

// Modes are the ways each program is compiled and run in the end-to-end tests: with and without the
// optimiser, with all registers, with two, so that many values are spilled, and with none, so that
// every value lives in the stack frame.
func Modes() []Mode {
	all := compiler.Default()
	none := all
	none.Passes = nil
	two := all
	two.Registers = 2
	zero := none
	zero.Registers = 0
	return []Mode{
		{"optimised", all},
		{"not optimised", none},
		{"optimised, 2 registers", two},
		{"not optimised, no registers", zero},
	}
}

// Reference runs the program with the interpreter of the semantic analysis.
func Reference(src string) (Outcome, error) {
	s, err := sema.Analyse(src, sema.Options{})
	if err != nil {
		return Outcome{}, err
	}
	var out strings.Builder
	res, err := interp.Run(s.Tree, &out, interp.Options{})
	o := Outcome{Stdout: out.String()}
	var re *interp.RuntimeError
	switch {
	case errors.As(err, &re):
		o.Stderr, o.Status = re.Error()+"\n", 1
	case err != nil:
		return o, err
	case res.HasInt:
		o.Status = int(uint8(res.Value))
	}
	return o, nil
}

// Code runs the three-address code of the program, optimised with the given passes, with the
// interpreter of package tac.
func Code(src string, passes []opt.Pass) (Outcome, error) {
	s, err := sema.Analyse(src, sema.Options{})
	if err != nil {
		return Outcome{}, err
	}
	p := tac.Generate(s.Tree)
	opt.Optimise(p, passes)
	var out strings.Builder
	res, err := tac.Run(p, &out, tac.RunOptions{})
	o := Outcome{Stdout: out.String()}
	var re *tac.RuntimeError
	switch {
	case errors.As(err, &re):
		o.Stderr, o.Status = re.Error()+"\n", 1
	case err != nil:
		return o, err
	case res.HasInt:
		o.Status = int(uint8(res.Value))
	}
	return o, nil
}

// Simulate compiles the program and runs it in RARS.
func Simulate(src string, o compiler.Options) (Outcome, *compiler.Result, error) {
	r, err := compiler.Compile(src, o)
	if err != nil {
		return Outcome{}, nil, err
	}
	run, err := sim.Execute(r.Asm.String(), strings.NewReader(""))
	if err != nil {
		return Outcome{}, r, err
	}
	return Outcome{Stdout: run.Stdout, Stderr: run.Stderr, Status: run.Status}, r, nil
}

// Difference says how two outcomes differ, or "" when they are the same.
func Difference(want, got Outcome) string {
	var d []string
	if want.Stdout != got.Stdout {
		d = append(d, fmt.Sprintf("it printed\n%s\ninstead of\n%s", indent(got.Stdout), indent(want.Stdout)))
	}
	if want.Stderr != got.Stderr {
		d = append(d, fmt.Sprintf("its error was %q instead of %q", got.Stderr, want.Stderr))
	}
	if want.Status != got.Status {
		d = append(d, fmt.Sprintf("its exit status was %d instead of %d", got.Status, want.Status))
	}
	return strings.Join(d, "; ")
}

func indent(s string) string {
	if s == "" {
		return "    (nothing)"
	}
	return "    " + strings.ReplaceAll(strings.TrimSuffix(s, "\n"), "\n", "\n    ")
}
