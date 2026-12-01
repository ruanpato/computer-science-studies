package lr

import (
	"fmt"
	"sort"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
)

// ActionKind is what the parser does in a cell of the action table.
type ActionKind uint8

// The kinds of action.
const (
	Error ActionKind = iota
	Shift
	Reduce
	Accept
)

// Action is a cell of the action table: shift and go to state N, reduce by production N, accept, or
// error.
type Action struct {
	Kind ActionKind
	N    int
}

func (a Action) String() string {
	switch a.Kind {
	case Shift:
		return fmt.Sprintf("s%d", a.N)
	case Reduce:
		return fmt.Sprintf("r%d", a.N)
	case Accept:
		return "acc"
	}
	return ""
}

// Method names a way of building the table.
type Method string

// The methods. LR(0) reduces on every terminal; SLR(1) on FOLLOW of the left side; LALR(1) and LR(1) on
// the lookaheads of the LR(1) items.
const (
	LR0Method  Method = "LR(0)"
	SLR1       Method = "SLR(1)"
	LALR1      Method = "LALR(1)"
	Canonical1 Method = "LR(1)"
)

// Conflict is a cell of the action table with more than one action.
type Conflict struct {
	State    int
	Terminal grammar.Symbol
	Actions  []Action // every candidate, the chosen one first
	// Items are, for each candidate, the items of the state that ask for it: for a shift, the items with
	// the terminal after their dot; for a reduction, the complete item.
	Items [][]Item
}

// Kind is "shift/reduce" or "reduce/reduce".
func (c Conflict) Kind() string {
	for _, a := range c.Actions {
		if a.Kind == Shift {
			return "shift/reduce"
		}
	}
	return "reduce/reduce"
}

// Table is an LR parsing table: the action of each state on each terminal and the goto of each state on
// each non-terminal. Where a cell has a conflict, it holds the action that the parser takes: shift
// before reduce, and the production written first among reductions, as yacc does.
type Table struct {
	G         *grammar.Grammar
	Method    Method
	States    [][]Item // the items of each state, for messages; the cores of the LR(1) states
	Kernels   []int    // the kernel size of each state
	action    [][]Action
	gotoTable [][]int
	Conflicts []Conflict
}

// NumStates is the number of rows of the table.
func (t *Table) NumStates() int { return len(t.action) }

// Action returns the action of a state on a terminal.
func (t *Table) Action(state int, term grammar.Symbol) Action { return t.action[state][term] }

// Goto returns the state that the parser goes to from a state after reducing to a non-terminal, or -1.
func (t *Table) Goto(state int, nt grammar.Symbol) int {
	return t.gotoTable[state][t.G.NonterminalIndex(nt)]
}

// Cells counts the cells that are not empty, in the action part and in the goto part.
func (t *Table) Cells() (actions, gotos int) {
	for s := range t.action {
		for _, a := range t.action[s] {
			if a.Kind != Error {
				actions++
			}
		}
		for _, g := range t.gotoTable[s] {
			if g >= 0 {
				gotos++
			}
		}
	}
	return actions, gotos
}

// row collects the candidate actions of one state before the conflicts are settled.
type row struct {
	cands map[grammar.Symbol][]Action
	why   map[grammar.Symbol][][]Item
}

func (r *row) add(t grammar.Symbol, a Action, items []Item) {
	if r.cands == nil {
		r.cands, r.why = map[grammar.Symbol][]Action{}, map[grammar.Symbol][][]Item{}
	}
	for i, b := range r.cands[t] {
		if b == a {
			r.why[t][i] = append(r.why[t][i], items...)
			return
		}
	}
	r.cands[t] = append(r.cands[t], a)
	r.why[t] = append(r.why[t], items)
}

// lookaheads gives, for a complete item of a state, the terminals on which to reduce by it.
type lookaheads func(state int, it Item) grammar.Set

// build fills a table from the LR(0) automaton; only the lookaheads of the reductions change from one
// method to the other.
func build(a *Automaton, method Method, la lookaheads) *Table {
	g := a.G
	t := &Table{G: g, Method: method}
	for _, st := range a.States {
		var r row
		for _, it := range st.Items {
			if x, ok := next(g, it); ok {
				if g.IsTerminal(x) {
					r.add(x, Action{Shift, a.Goto(st.Index, x)}, []Item{it})
				}
				continue
			}
			if it.Prod == 0 {
				r.add(g.End, Action{Kind: Accept}, []Item{it})
				continue
			}
			for _, term := range la(st.Index, it).Members() {
				r.add(term, Action{Reduce, it.Prod}, []Item{it})
			}
		}
		t.addRow(st.Items, st.Kernel, r)
		gotos := make([]int, g.NumNonterminals())
		for i, nt := range g.Nonterminals() {
			gotos[i] = a.Goto(st.Index, nt)
		}
		t.gotoTable = append(t.gotoTable, gotos)
	}
	return t
}

func (t *Table) addRow(items []Item, kernel int, r row) {
	g := t.G
	state := len(t.action)
	actions := make([]Action, g.NumTerminals())
	for _, term := range g.Terminals() {
		cands := r.cands[term]
		if len(cands) == 0 {
			continue
		}
		order := make([]int, len(cands))
		for i := range order {
			order[i] = i
		}
		// Shift first, then accept, then the reductions by the production written first.
		sort.SliceStable(order, func(i, j int) bool {
			a, b := cands[order[i]], cands[order[j]]
			rank := func(x Action) int {
				switch x.Kind {
				case Shift:
					return 0
				case Accept:
					return 1
				}
				return 2
			}
			if rank(a) != rank(b) {
				return rank(a) < rank(b)
			}
			return a.N < b.N
		})
		actions[term] = cands[order[0]]
		if len(cands) > 1 {
			c := Conflict{State: state, Terminal: term}
			for _, i := range order {
				c.Actions = append(c.Actions, cands[i])
				c.Items = append(c.Items, r.why[term][i])
			}
			t.Conflicts = append(t.Conflicts, c)
		}
	}
	t.action = append(t.action, actions)
	t.States = append(t.States, items)
	t.Kernels = append(t.Kernels, kernel)
}

// SLR builds the SLR(1) table: a complete item A → α · reduces on the terminals of FOLLOW(A).
func SLR(a *Automaton) *Table {
	return build(a, SLR1, func(_ int, it Item) grammar.Set {
		return a.G.Follow(a.G.Productions[it.Prod].Left)
	})
}

// LR0Table builds the LR(0) table, which reduces on every terminal: a grammar is LR(0) when this table
// has no conflict.
func LR0Table(a *Automaton) *Table {
	all := a.G.NewSet()
	for _, t := range a.G.Terminals() {
		all.Add(t)
	}
	return build(a, LR0Method, func(int, Item) grammar.Set { return all })
}
