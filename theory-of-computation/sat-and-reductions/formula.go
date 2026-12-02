package sat

import (
	"fmt"
	"slices"
	"strconv"
	"strings"
)

// Clause is a disjunction of literals. The literal v is the variable v, from 1 up, and -v is its negation. The
// empty clause is false.
type Clause []int

// Formula is a conjunction of clauses over the variables 1 to Vars. A formula without clauses is true.
type Formula struct {
	Vars    int
	Clauses []Clause
	Names   map[int]string // optional: what a variable stands for
}

// Model gives a value to each variable: m[v] is the value of v, and m[0] is not used.
type Model []bool

// True tells whether the model makes a literal true.
func (m Model) True(literal int) bool {
	if literal < 0 {
		return !m[-literal]
	}
	return m[literal]
}

// Check returns an error that names the first clause that the model makes false, or nil for a model of the formula.
func (f *Formula) Check(m Model) error {
	if len(m) != f.Vars+1 {
		return fmt.Errorf("the model has %d variables and the formula has %d", len(m)-1, f.Vars)
	}
	for i, c := range f.Clauses {
		if !slices.ContainsFunc(c, m.True) {
			return fmt.Errorf("clause %d is false: %s", i+1, f.ClauseString(c))
		}
	}
	return nil
}

// Normal returns the clause without repeated literals, and whether it has a variable and its negation, which makes
// it true in every model.
func (c Clause) Normal() (Clause, bool) {
	out := make(Clause, 0, len(c))
	for _, l := range c {
		if slices.Contains(out, -l) {
			return nil, true
		}
		if !slices.Contains(out, l) {
			out = append(out, l)
		}
	}
	return out, false
}

// atMostOne adds the clauses that let at most one of the variables be true.
func (f *Formula) atMostOne(vars []int) {
	for i, a := range vars {
		for _, b := range vars[:i] {
			f.Clauses = append(f.Clauses, Clause{-b, -a})
		}
	}
}

// exactlyOne adds the clauses that make exactly one of the variables true.
func (f *Formula) exactlyOne(vars []int) {
	f.Clauses = append(f.Clauses, append(Clause{}, vars...))
	f.atMostOne(vars)
}

// LiteralString writes a literal with the name of its variable.
func (f *Formula) LiteralString(l int) string {
	v := max(l, -l)
	name := f.Names[v]
	if name == "" {
		name = "x" + strconv.Itoa(v)
	}
	if l < 0 {
		return "¬" + name
	}
	return name
}

// ClauseString writes a clause with the names of its variables. The empty clause is □.
func (f *Formula) ClauseString(c Clause) string {
	if len(c) == 0 {
		return "□"
	}
	parts := make([]string, len(c))
	for i, l := range c {
		parts[i] = f.LiteralString(l)
	}
	return strings.Join(parts, " ∨ ")
}
