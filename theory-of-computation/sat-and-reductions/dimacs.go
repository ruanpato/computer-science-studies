package sat

import (
	"fmt"
	"maps"
	"slices"
	"strconv"
	"strings"
)

// ParseError is a mistake in a file, with the line it is on.
type ParseError struct {
	Line int
	Msg  string
}

func (e *ParseError) Error() string { return fmt.Sprintf("line %d: %s", e.Line, e.Msg) }

func wrong(line int, format string, a ...any) error {
	return &ParseError{line, fmt.Sprintf(format, a...)}
}

// The largest sizes that a header may announce, so that a wrong number does not ask for all the memory.
const (
	MaxVars     = 1_000_000
	MaxVertices = 5_000
)

const (
	cnfHeader   = "p cnf VARIABLES CLAUSES"
	graphHeader = "p edge VERTICES EDGES"
)

// header reads the two numbers of a header of the given shape.
func header(line int, fields []string, shape string, most int) (int, int, error) {
	want := strings.Fields(shape)
	if fields[0] != "p" || len(fields) != 4 {
		return 0, 0, wrong(line, "the header has the form %q", shape)
	}
	if fields[1] != want[1] && (want[1] != "edge" || fields[1] != "col") {
		return 0, 0, wrong(line, "this file is of the kind %q; here the header has the form %q", fields[1], shape)
	}
	a, errA := strconv.Atoi(fields[2])
	b, errB := strconv.Atoi(fields[3])
	if errA != nil || errB != nil || a < 0 || b < 0 {
		return 0, 0, wrong(line, "%s and %s are whole numbers from 0 up", want[2], want[3])
	}
	if a > most {
		return 0, 0, wrong(line, "%s is %d, and this program takes %d at most", want[2], a, most)
	}
	return a, b, nil
}

// named reads a comment such as "c var 1 armadillo", which gives a name to a number.
func named(fields []string, kind string) (int, string, bool) {
	if len(fields) < 4 || fields[0] != "c" || fields[1] != kind {
		return 0, "", false
	}
	n, err := strconv.Atoi(fields[2])
	return n, strings.Join(fields[3:], " "), err == nil
}

// ParseCNF reads a formula in the DIMACS format:
//
//	c a comment
//	c var 1 armadillo      a name for variable 1, an addition of this package
//	p cnf 3 2              the numbers of variables and of clauses
//	1 -3 0                 a clause, with a 0 at its end; it may go over several lines
//	2 3 -1 0
//
// A line that starts with % ends the file, as in some collections of instances. The number of clauses has to be
// the one that the header announces, and no literal may be beyond its variables.
func ParseCNF(text string) (*Formula, error) {
	var f *Formula
	type name struct {
		line, v int
		text    string
	}
	var names []name
	announced, headerLine, started, last := 0, 0, 0, 1
	clause := Clause{}
	for i, raw := range strings.Split(text, "\n") {
		line := i + 1
		fields := strings.Fields(raw)
		if len(fields) == 0 {
			continue
		}
		last = line
		if strings.HasPrefix(fields[0], "%") {
			break
		}
		switch fields[0][0] {
		case 'c':
			if v, text, ok := named(fields, "var"); ok {
				names = append(names, name{line, v, text})
			}
			continue
		case 'p':
			if f != nil {
				return nil, wrong(line, "a second header; the first is on line %d", headerLine)
			}
			vars, clauses, err := header(line, fields, cnfHeader, MaxVars)
			if err != nil {
				return nil, err
			}
			f, announced, headerLine = &Formula{Vars: vars}, clauses, line
			continue
		}
		if f == nil {
			return nil, wrong(line, "the header, %q, has to come before this", cnfHeader)
		}
		for _, field := range fields {
			l, err := strconv.Atoi(field)
			if err != nil {
				return nil, wrong(line, "%q is not a literal: write a whole number, negative for a negation, and 0 at the end of a clause", field)
			}
			if l == 0 {
				f.Clauses = append(f.Clauses, clause)
				clause = Clause{}
				continue
			}
			if l > f.Vars || l < -f.Vars {
				return nil, wrong(line, "literal %d is beyond the %d variables that the header announces", l, f.Vars)
			}
			if len(clause) == 0 {
				started = line
			}
			clause = append(clause, l)
		}
	}
	if f == nil {
		return nil, wrong(last, "there is no header: a formula starts with %q", cnfHeader)
	}
	if len(clause) > 0 {
		return nil, wrong(started, "this clause has no 0 at its end")
	}
	if len(f.Clauses) != announced {
		return nil, wrong(headerLine, "the header announces %d clauses and the file has %d", announced, len(f.Clauses))
	}
	for _, n := range names {
		if n.v < 1 || n.v > f.Vars {
			return nil, wrong(n.line, "a name for variable %d, and the header announces %d", n.v, f.Vars)
		}
		if f.Names == nil {
			f.Names = map[int]string{}
		}
		f.Names[n.v] = n.text
	}
	return f, nil
}

// CNF writes the formula in the DIMACS format, after the given comments.
func (f *Formula) CNF(comments ...string) string {
	var b strings.Builder
	for _, c := range comments {
		fmt.Fprintf(&b, "c %s\n", c)
	}
	for _, v := range slices.Sorted(maps.Keys(f.Names)) {
		fmt.Fprintf(&b, "c var %d %s\n", v, f.Names[v])
	}
	fmt.Fprintf(&b, "p cnf %d %d\n", f.Vars, len(f.Clauses))
	for _, c := range f.Clauses {
		for _, l := range c {
			b.WriteString(strconv.Itoa(l) + " ")
		}
		b.WriteString("0\n")
	}
	return b.String()
}

// ParseGraph reads an undirected graph in the DIMACS format for colouring:
//
//	c a comment
//	c k 3                  the size that is asked about, an addition of this package
//	c vertex 1 macaw       a name for vertex 1, another addition
//	p edge 4 2             the numbers of vertices and of edges
//	e 1 2                  an edge
//	e 2 3
//
// The header may say "col" for "edge". An edge that comes twice, in either direction, is one edge, and the header
// may count it once or twice.
func ParseGraph(text string) (*Graph, error) {
	var g *Graph
	names := map[int]string{}
	k, announced, headerLine, lines, last := -1, 0, 0, 0, 1
	for i, raw := range strings.Split(text, "\n") {
		line := i + 1
		fields := strings.Fields(raw)
		if len(fields) == 0 {
			continue
		}
		last = line
		switch {
		case fields[0][0] == 'c':
			if len(fields) == 3 && fields[0] == "c" && fields[1] == "k" {
				n, err := strconv.Atoi(fields[2])
				if err != nil {
					return nil, wrong(line, "%q is not a size", fields[2])
				}
				k = max(n, -1)
			}
			if v, text, ok := named(fields, "vertex"); ok {
				names[v] = text
			}
		case fields[0][0] == 'p':
			if g != nil {
				return nil, wrong(line, "a second header; the first is on line %d", headerLine)
			}
			n, m, err := header(line, fields, graphHeader, MaxVertices)
			if err != nil {
				return nil, err
			}
			g, announced, headerLine = NewGraph(n), m, line
		case fields[0] != "e":
			return nil, wrong(line, "a line starts with c (a comment), p (the header) or e (an edge), and not with %q", fields[0])
		case g == nil:
			return nil, wrong(line, "the header, %q, has to come before this", graphHeader)
		case len(fields) != 3:
			return nil, wrong(line, "an edge has the form %q", "e 1 2")
		default:
			u, errU := strconv.Atoi(fields[1])
			v, errV := strconv.Atoi(fields[2])
			if errU != nil || errV != nil || u < 1 || v < 1 || u > g.N || v > g.N {
				return nil, wrong(line, "the ends of an edge are vertices from 1 to %d", g.N)
			}
			if u == v {
				return nil, wrong(line, "an edge from %d to itself: the graphs have no loops", u)
			}
			lines++
			g.Connect(u, v)
		}
	}
	if g == nil {
		return nil, wrong(last, "there is no header: a graph starts with %q", graphHeader)
	}
	if announced != lines && announced != len(g.Edges()) {
		return nil, wrong(headerLine, "the header announces %d edges and the file has %d", announced, lines)
	}
	if len(names) > 0 {
		g.Names = names
	}
	g.K = k
	return g, nil
}

// DIMACS writes the graph in the DIMACS format for colouring, after the given comments.
func (g *Graph) DIMACS(comments ...string) string {
	var b strings.Builder
	for _, c := range comments {
		fmt.Fprintf(&b, "c %s\n", c)
	}
	if g.K >= 0 {
		fmt.Fprintf(&b, "c k %d\n", g.K)
	}
	for _, v := range slices.Sorted(maps.Keys(g.Names)) {
		fmt.Fprintf(&b, "c vertex %d %s\n", v, g.Names[v])
	}
	edges := g.Edges()
	fmt.Fprintf(&b, "p edge %d %d\n", g.N, len(edges))
	for _, e := range edges {
		fmt.Fprintf(&b, "e %d %d\n", e[0], e[1])
	}
	return b.String()
}
