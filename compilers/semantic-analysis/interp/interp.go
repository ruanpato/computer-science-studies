// Package interp runs a Tatu program by walking its annotated syntax tree. It reads nothing but the
// annotations: the slots of the symbols, the types and the constant values, which is the information
// the back end of the compiler has too. It serves as the reference that the code the back end
// generates is compared with.
package interp

import (
	"errors"
	"fmt"
	"io"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/annotated"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/symtab"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
)

// Options limit a run.
type Options struct {
	MaxSteps int // the most statements and expressions to evaluate; 0 means 10 000 000
	MaxDepth int // the most nested calls; 0 means 10 000
}

// RuntimeError is an error that only the run of a program finds: a division by zero, or a limit of
// Options reached.
type RuntimeError struct {
	Pos     parser.Pos
	Message string
}

func (e *RuntimeError) Error() string { return e.Pos.String() + ": runtime error: " + e.Message }

// Result is what a run of main gives: its result, when main returns int, and the number of steps.
type Result struct {
	Value  int32
	HasInt bool
	Steps  int
}

type frame struct {
	params, locals []int32
}

type machine struct {
	out       io.Writer
	globals   []int32
	functions map[*symtab.Symbol]*annotated.Node
	opt       Options
	steps     int
	depth     int
}

// returned unwinds the statements of a function up to its call.
type returned struct{ value int32 }

// Run runs main of an analysed program without errors and writes what print writes to out.
func Run(prog *annotated.Node, out io.Writer, opt Options) (res Result, err error) {
	if opt.MaxSteps == 0 {
		opt.MaxSteps = 10_000_000
	}
	if opt.MaxDepth == 0 {
		opt.MaxDepth = 10_000
	}
	m := &machine{out: out, functions: map[*symtab.Symbol]*annotated.Node{}, opt: opt}
	var main *annotated.Node
	for _, d := range prog.Children {
		switch d.Kind {
		case annotated.Global:
			m.globals = append(m.globals, d.Value)
		case annotated.Function:
			m.functions[d.Sym] = d
			if d.Sym.Name == "main" {
				main = d
			}
		}
	}
	if main == nil {
		return res, errors.New("the program has no function main")
	}
	defer func() {
		if r := recover(); r != nil {
			re, ok := r.(*RuntimeError)
			if !ok {
				panic(r)
			}
			err = re
		}
		res.Steps = m.steps
	}()
	v := m.call(main, nil, main.Pos)
	return Result{Value: v, HasInt: main.Type == types.Int}, nil
}

func (m *machine) fail(pos parser.Pos, format string, args ...any) {
	panic(&RuntimeError{Pos: pos, Message: fmt.Sprintf(format, args...)})
}

func (m *machine) step(pos parser.Pos) {
	m.steps++
	if m.steps > m.opt.MaxSteps {
		m.fail(pos, "stopped after %d steps; the program may loop forever", m.opt.MaxSteps)
	}
}

func (m *machine) call(f *annotated.Node, args []int32, pos parser.Pos) (result int32) {
	m.depth++
	if m.depth > m.opt.MaxDepth {
		m.fail(pos, "more than %d nested calls", m.opt.MaxDepth)
	}
	fr := &frame{params: args, locals: make([]int32, len(f.Sym.Locals))}
	defer func() {
		m.depth--
		if r := recover(); r != nil {
			ret, ok := r.(returned)
			if !ok {
				panic(r)
			}
			result = ret.value
		}
	}()
	m.exec(fr, f.Children[len(f.Children)-1])
	return 0
}

func (m *machine) exec(fr *frame, n *annotated.Node) {
	m.step(n.Pos)
	switch n.Kind {
	case annotated.Block:
		for _, s := range n.Children {
			m.exec(fr, s)
		}
	case annotated.Local:
		var v int32
		if len(n.Children) > 0 {
			v = m.eval(fr, n.Children[0])
		}
		fr.locals[n.Sym.Slot] = v
	case annotated.Assign:
		m.store(fr, n.Sym, m.eval(fr, n.Children[0]))
	case annotated.If:
		switch {
		case m.eval(fr, n.Children[0]) != 0:
			m.exec(fr, n.Children[1])
		case len(n.Children) == 3:
			m.exec(fr, n.Children[2])
		}
	case annotated.While:
		for m.eval(fr, n.Children[0]) != 0 {
			m.exec(fr, n.Children[1])
		}
	case annotated.Return:
		var v int32
		if len(n.Children) > 0 {
			v = m.eval(fr, n.Children[0])
		}
		panic(returned{v})
	case annotated.Call:
		m.eval(fr, n)
	default:
		panic("interp: no statement " + n.Kind.String())
	}
}

func (m *machine) load(fr *frame, s *symtab.Symbol) int32 {
	switch s.Kind {
	case symtab.Global:
		return m.globals[s.Slot]
	case symtab.Param:
		return fr.params[s.Slot]
	}
	return fr.locals[s.Slot]
}

func (m *machine) store(fr *frame, s *symtab.Symbol, v int32) {
	switch s.Kind {
	case symtab.Global:
		m.globals[s.Slot] = v
	case symtab.Param:
		fr.params[s.Slot] = v
	default:
		fr.locals[s.Slot] = v
	}
}

func (m *machine) eval(fr *frame, n *annotated.Node) int32 {
	m.step(n.Pos)
	switch {
	case n.Kind == annotated.Number || n.Kind == annotated.True || n.Kind == annotated.False:
		return n.Value
	case n.Kind == annotated.Name:
		return m.load(fr, n.Sym)
	case n.Kind == annotated.Call:
		args := make([]int32, len(n.Children))
		for i, c := range n.Children {
			args[i] = m.eval(fr, c)
		}
		if n.Sym.Kind == symtab.Builtin {
			words := make([]string, len(args))
			for i, a := range args {
				words[i] = fmt.Sprint(a)
			}
			fmt.Fprintln(m.out, strings.Join(words, " "))
			return 0
		}
		return m.call(m.functions[n.Sym], args, n.Pos)
	case n.Kind == annotated.And:
		if m.eval(fr, n.Children[0]) == 0 {
			return 0
		}
		return bit(m.eval(fr, n.Children[1]) != 0)
	case n.Kind == annotated.Or:
		if m.eval(fr, n.Children[0]) != 0 {
			return 1
		}
		return bit(m.eval(fr, n.Children[1]) != 0)
	case n.Kind.Unary():
		v, _ := annotated.Fold(n.Kind, m.eval(fr, n.Children[0]), 0)
		return v
	case n.Kind.Binary():
		a := m.eval(fr, n.Children[0])
		b := m.eval(fr, n.Children[1])
		v, ok := annotated.Fold(n.Kind, a, b)
		if !ok {
			m.fail(n.Pos, "division by zero")
		}
		return v
	}
	panic("interp: no expression " + n.Kind.String())
}

func bit(c bool) int32 {
	if c {
		return 1
	}
	return 0
}
