// Package randprog writes random Tatu programs that the semantic analysis accepts and that end: globals,
// functions that call the ones declared before them, nested blocks, if and else, loops with a counter,
// && and ||, every operator, and prints. The tests compare what such programs print when they are
// interpreted, optimised and compiled to RISC-V.
package randprog

import (
	"fmt"
	"math/rand/v2"
	"strings"
)

// Options shape the programs.
type Options struct {
	Functions int  // functions besides main
	Traps     bool // allow divisions whose divisor may be 0 when the program runs
}

type variable struct {
	name    string
	boolean bool
	counter bool // the counter of a loop: read, never assigned by the body
}

type gen struct {
	r       *rand.Rand
	o       Options
	b       strings.Builder
	indent  int
	scopes  [][]variable
	funcs   []fn
	names   int
	loops   int
	stmts   int // statements left in the current function
	current string
}

type fn struct {
	name    string
	params  []bool // whether each parameter is a bool
	boolean bool
}

// Program writes a random program from a seed.
func Program(seed uint64, o Options) string {
	g := &gen{r: rand.New(rand.NewPCG(seed, seed^0x9e3779b97f4a7c15)), o: o}
	g.line("// A random program, seed %d.", seed)
	g.scopes = [][]variable{nil}
	for i := range 1 + g.r.IntN(3) {
		name := fmt.Sprintf("g%d", i)
		if g.r.IntN(4) == 0 {
			g.line("bool %s = %s;", name, []string{"true", "false"}[g.r.IntN(2)])
			g.declare(variable{name: name, boolean: true})
		} else {
			g.line("int %s = %d;", name, g.r.IntN(41)-20)
			g.declare(variable{name: name})
		}
	}
	for i := range o.Functions {
		g.function(fmt.Sprintf("f%d", i))
	}
	g.line("void main() {")
	g.indent++
	g.scopes = append(g.scopes, nil)
	g.stmts = 14
	g.current = "main"
	for g.stmts > 0 {
		g.statement(0)
	}
	g.print()
	g.scopes = g.scopes[:len(g.scopes)-1]
	g.indent--
	g.line("}")
	return g.b.String()
}

func (g *gen) line(format string, args ...any) {
	g.b.WriteString(strings.Repeat("    ", g.indent) + fmt.Sprintf(format, args...) + "\n")
}

func (g *gen) declare(v variable) { g.scopes[len(g.scopes)-1] = append(g.scopes[len(g.scopes)-1], v) }

func (g *gen) fresh(prefix string) string {
	g.names++
	return fmt.Sprintf("%s%d", prefix, g.names)
}

func (g *gen) visible(boolean bool, assignable bool) []variable {
	var out []variable
	for _, s := range g.scopes {
		for _, v := range s {
			if v.boolean == boolean && !(assignable && v.counter) {
				out = append(out, v)
			}
		}
	}
	return out
}

func (g *gen) function(name string) {
	f := fn{name: name, boolean: g.r.IntN(5) == 0}
	var params []string
	g.scopes = append(g.scopes, nil)
	for range g.r.IntN(4) + g.r.IntN(2)*g.r.IntN(12) { // up to 14, past the eight of the registers
		p := g.fresh("p")
		isBool := g.r.IntN(5) == 0
		f.params = append(f.params, isBool)
		if isBool {
			params = append(params, "bool "+p)
		} else {
			params = append(params, "int "+p)
		}
		g.declare(variable{name: p, boolean: isBool})
	}
	result := "int"
	if f.boolean {
		result = "bool"
	}
	g.line("%s %s(%s) {", result, name, strings.Join(params, ", "))
	g.indent++
	g.scopes = append(g.scopes, nil)
	g.stmts = 4 + g.r.IntN(6)
	g.current = name
	for g.stmts > 0 {
		g.statement(0)
	}
	g.line("return %s;", g.expr(f.boolean, 0))
	g.scopes = g.scopes[:len(g.scopes)-2]
	g.indent--
	g.line("}")
	g.funcs = append(g.funcs, f)
}

func (g *gen) statement(depth int) {
	g.stmts--
	switch k := g.r.IntN(10); {
	case k < 3:
		isBool := g.r.IntN(4) == 0
		name := g.fresh("v")
		typ := "int"
		if isBool {
			typ = "bool"
		}
		if g.r.IntN(6) == 0 {
			g.line("%s %s;", typ, name)
		} else {
			g.line("%s %s = %s;", typ, name, g.expr(isBool, 0))
		}
		g.declare(variable{name: name, boolean: isBool})
	case k < 5:
		isBool := g.r.IntN(5) == 0
		targets := g.visible(isBool, true)
		if len(targets) == 0 {
			g.print()
			return
		}
		g.line("%s = %s;", targets[g.r.IntN(len(targets))].name, g.expr(isBool, 0))
	case k < 7 && depth < 3:
		g.line("if (%s) {", g.expr(true, 0))
		g.block(depth)
		switch g.r.IntN(3) {
		case 0:
			g.line("} else {")
			g.block(depth)
		case 1:
			g.line("} else if (%s) {", g.expr(true, 0))
			g.block(depth)
		}
		g.line("}")
	case k < 8 && depth < 2 && g.loops < 4:
		g.loops++
		counter := g.fresh("c")
		g.line("int %s = 0;", counter)
		g.declare(variable{name: counter, counter: true})
		cond := fmt.Sprintf("%s < %d", counter, 1+g.r.IntN(5))
		if g.r.IntN(3) == 0 {
			cond += " && " + g.paren(g.expr(true, 1))
		}
		g.line("while (%s) {", cond)
		g.indent++
		g.scopes = append(g.scopes, nil)
		for range 1 + g.r.IntN(3) {
			g.statement(depth + 1)
		}
		g.line("%s = %s + 1;", counter, counter)
		g.scopes = g.scopes[:len(g.scopes)-1]
		g.indent--
		g.line("}")
	default:
		g.print()
	}
}

func (g *gen) block(depth int) {
	g.indent++
	g.scopes = append(g.scopes, nil)
	for range 1 + g.r.IntN(3) {
		g.statement(depth + 1)
	}
	g.scopes = g.scopes[:len(g.scopes)-1]
	g.indent--
}

func (g *gen) print() {
	args := make([]string, 1+g.r.IntN(3))
	for i := range args {
		args[i] = g.expr(false, 0)
	}
	g.line("print(%s);", strings.Join(args, ", "))
}

// expr writes an expression of a type, int or bool, shallower as depth grows.
func (g *gen) expr(boolean bool, depth int) string {
	if depth > 3 || g.r.IntN(depth+2) == 0 {
		return g.leaf(boolean)
	}
	if boolean {
		switch g.r.IntN(6) {
		case 0:
			return "!" + g.paren(g.expr(true, depth+1))
		case 1:
			return g.paren(g.expr(true, depth+1)) + " && " + g.paren(g.expr(true, depth+1))
		case 2:
			return g.paren(g.expr(true, depth+1)) + " || " + g.paren(g.expr(true, depth+1))
		case 3:
			op := []string{"==", "!="}[g.r.IntN(2)]
			return g.paren(g.expr(true, depth+1)) + " " + op + " " + g.paren(g.expr(true, depth+1))
		case 4:
			if c := g.call(true, depth); c != "" {
				return c
			}
		}
		op := []string{"<", "<=", ">", ">=", "==", "!="}[g.r.IntN(6)]
		return g.paren(g.expr(false, depth+1)) + " " + op + " " + g.paren(g.expr(false, depth+1))
	}
	switch g.r.IntN(9) {
	case 0:
		return "-" + g.paren(g.expr(false, depth+1))
	case 1:
		if c := g.call(false, depth); c != "" {
			return c
		}
	case 2, 3:
		// A divisor that is never 0: x % 7 is between -6 and 6, so x % 7 + 8 is between 2 and 14.
		op := []string{"/", "%"}[g.r.IntN(2)]
		divisor := "(" + g.paren(g.expr(false, depth+1)) + " % 7 + 8)"
		// With traps, a variable alone: it may be 0 when the program runs, which the analysis cannot
		// know, while a constant 0 is an error the analysis reports.
		if vars := g.visible(false, false); g.o.Traps && len(vars) > 0 && g.r.IntN(4) == 0 {
			divisor = vars[g.r.IntN(len(vars))].name
		}
		return g.paren(g.expr(false, depth+1)) + " " + op + " " + divisor
	}
	op := []string{"+", "-", "*"}[g.r.IntN(3)]
	return g.paren(g.expr(false, depth+1)) + " " + op + " " + g.paren(g.expr(false, depth+1))
}

func (g *gen) paren(e string) string {
	if strings.ContainsAny(e, " ") {
		return "(" + e + ")"
	}
	return e
}

func (g *gen) leaf(boolean bool) string {
	vars := g.visible(boolean, false)
	if len(vars) > 0 && g.r.IntN(3) > 0 {
		return vars[g.r.IntN(len(vars))].name
	}
	if boolean {
		return []string{"true", "false"}[g.r.IntN(2)]
	}
	switch g.r.IntN(8) {
	case 0:
		return "2147483647"
	case 1:
		return fmt.Sprint(g.r.IntN(100000))
	}
	return fmt.Sprint(g.r.IntN(10))
}

// call writes a call to a function declared before the current one, so that no call loops, or "".
func (g *gen) call(boolean bool, depth int) string {
	var choices []fn
	for _, f := range g.funcs {
		if f.boolean == boolean && f.name != g.current {
			choices = append(choices, f)
		}
	}
	if len(choices) == 0 || depth > 2 {
		return ""
	}
	f := choices[g.r.IntN(len(choices))]
	args := make([]string, len(f.params))
	for i, isBool := range f.params {
		args[i] = g.expr(isBool, depth+2)
	}
	return f.name + "(" + strings.Join(args, ", ") + ")"
}
