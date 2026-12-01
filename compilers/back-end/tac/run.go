package tac

import (
	"errors"
	"fmt"
	"io"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/annotated"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
)

// RunOptions limit a run of the code.
type RunOptions struct {
	MaxSteps int // the most instructions to run; 0 means 50 000 000
	MaxDepth int // the most nested calls; 0 means 10 000
}

// RuntimeError is a division by zero, or a limit of RunOptions reached. Its message is the one the
// interpreter of the semantic analysis gives, so that the two can be compared.
type RuntimeError struct {
	Pos     parser.Pos
	Message string
}

func (e *RuntimeError) Error() string { return e.Pos.String() + ": runtime error: " + e.Message }

// RunResult is what a run of main gives: its result when it returns int, and the instructions run.
type RunResult struct {
	Value  int32
	HasInt bool
	Steps  int
}

// Run runs main and writes what print writes to out. It is the reference the optimiser is checked
// against: the code before and after the optimisations must print the same and return the same.
func Run(p *Program, out io.Writer, opt RunOptions) (res RunResult, err error) {
	if opt.MaxSteps == 0 {
		opt.MaxSteps = 50_000_000
	}
	if opt.MaxDepth == 0 {
		opt.MaxDepth = 10_000
	}
	m := &runner{p: p, out: out, opt: opt, globals: map[*Global]int32{}, labels: map[*Func]map[string]int{}}
	for _, g := range p.Globals {
		m.globals[g] = g.Value
	}
	main := p.Func("main")
	if main == nil {
		return res, errors.New("the program has no function main")
	}
	defer func() {
		res.Steps = m.steps
		if r := recover(); r != nil {
			re, ok := r.(*RuntimeError)
			if !ok {
				panic(r)
			}
			err = re
		}
	}()
	v := m.call(main, nil, parser.Pos{})
	return RunResult{Value: v, HasInt: main.Result == types.Int}, nil
}

type runner struct {
	p       *Program
	out     io.Writer
	opt     RunOptions
	globals map[*Global]int32
	labels  map[*Func]map[string]int
	steps   int
	depth   int
}

func (m *runner) fail(pos parser.Pos, format string, args ...any) {
	panic(&RuntimeError{Pos: pos, Message: fmt.Sprintf(format, args...)})
}

func (m *runner) call(f *Func, args []int32, pos parser.Pos) int32 {
	m.depth++
	defer func() { m.depth-- }()
	if m.depth > m.opt.MaxDepth {
		m.fail(pos, "more than %d nested calls", m.opt.MaxDepth)
	}
	labels, ok := m.labels[f]
	if !ok {
		labels = map[string]int{}
		for i, in := range f.Code {
			if in.Op == Label {
				labels[in.Label] = i
			}
		}
		m.labels[f] = labels
	}
	vars := make([]int32, len(f.Vars))
	for i, p := range f.Params {
		vars[p.ID] = args[i]
	}
	val := func(o Operand) int32 {
		if o.Var != nil {
			return vars[o.Var.ID]
		}
		return o.Value
	}
	for pc := 0; pc < len(f.Code); pc++ {
		in := f.Code[pc]
		if in.Op == Label {
			continue
		}
		m.steps++
		if m.steps > m.opt.MaxSteps {
			m.fail(in.Pos, "stopped after %d steps; the program may loop forever", m.opt.MaxSteps)
		}
		switch {
		case in.Op == Copy:
			vars[in.Dst.ID] = val(in.A)
		case in.Op.Binary() || in.Op == Neg || in.Op == Not:
			v, ok := Fold(in.Op, val(in.A), val(in.B))
			if !ok {
				m.fail(in.Pos, "division by zero")
			}
			vars[in.Dst.ID] = v
		case in.Op == Load:
			vars[in.Dst.ID] = m.globals[in.Global]
		case in.Op == Store:
			m.globals[in.Global] = val(in.A)
		case in.Op == Goto:
			pc = labels[in.Label]
		case in.Op == If:
			if v, _ := Fold(in.Rel, val(in.A), val(in.B)); v != 0 {
				pc = labels[in.Label]
			}
		case in.Op == Call:
			args := make([]int32, len(in.Args))
			for i, a := range in.Args {
				args[i] = val(a)
			}
			var v int32
			if in.Builtin {
				words := make([]string, len(args))
				for i, a := range args {
					words[i] = fmt.Sprint(a)
				}
				fmt.Fprintln(m.out, strings.Join(words, " "))
			} else {
				v = m.call(m.p.Func(in.Callee), args, in.Pos)
			}
			if in.Dst != nil {
				vars[in.Dst.ID] = v
			}
		case in.Op == Return:
			return val(in.A)
		}
	}
	return 0
}

var foldKinds = map[Op]annotated.Kind{Add: annotated.Add, Sub: annotated.Sub, Mul: annotated.Mul,
	Div: annotated.Div, Mod: annotated.Mod, Eq: annotated.Eq, Ne: annotated.Ne, Lt: annotated.Lt,
	Le: annotated.Le, Gt: annotated.Gt, Ge: annotated.Ge, Neg: annotated.Neg, Not: annotated.Not}

// Fold computes an operation on two constants as the program would when it runs, with the arithmetic
// of the semantic analysis: 32 bits that wrap around, division toward zero. ok is false for a division
// or a remainder by zero. For Neg and Not, b is not used.
func Fold(op Op, a, b int32) (int32, bool) {
	return annotated.Fold(foldKinds[op], a, b)
}
