package lr

import (
	"fmt"
	"sort"
	"strings"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/grammar"
)

// State1 is a state of the canonical LR(1) collection: LR(0) items, each with its set of lookaheads.
type State1 struct {
	Index  int
	Items  []Item
	LA     []grammar.Set // the lookaheads of Items[i]
	Kernel int
	Trans  []Transition
}

// Automaton1 is the canonical collection of LR(1) item sets.
type Automaton1 struct {
	G      *grammar.Grammar
	States []State1
	gotoOf []map[grammar.Symbol]int
}

// Closure1 is closure with lookaheads: for an item [A → α · B β, L], every production B → γ gets the
// item [B → · γ, FIRST(β L)], where FIRST(β L) takes L when β derives ε. Items with the same core
// share one set of lookaheads, which grows until nothing changes.
func Closure1(g *grammar.Grammar, kernel []Item, las []grammar.Set) ([]Item, []grammar.Set) {
	items := append([]Item(nil), kernel...)
	sets := make([]grammar.Set, len(las))
	for i, s := range las {
		sets[i] = s.Clone()
	}
	index := map[Item]int{}
	for i, it := range items {
		index[it] = i
	}
	for changed := true; changed; {
		changed = false
		for i := 0; i < len(items); i++ {
			b, ok := next(g, items[i])
			if !ok || g.IsTerminal(b) {
				continue
			}
			rest := g.Productions[items[i].Prod].Right[items[i].Dot+1:]
			la, nullable := g.FirstOf(rest)
			if nullable {
				la.Union(sets[i])
			}
			for _, p := range g.ProductionsOf(b) {
				it := Item{Prod: p}
				if j, ok := index[it]; ok {
					if sets[j].Union(la) {
						changed = true
					}
					continue
				}
				index[it] = len(items)
				items = append(items, it)
				sets = append(sets, la.Clone())
				changed = true
			}
		}
	}
	return items, sets
}

func kernelKey1(kernel []Item, las []grammar.Set) string {
	order := make([]int, len(kernel))
	for i := range order {
		order[i] = i
	}
	sort.Slice(order, func(i, j int) bool {
		a, b := kernel[order[i]], kernel[order[j]]
		if a.Prod != b.Prod {
			return a.Prod < b.Prod
		}
		return a.Dot < b.Dot
	})
	var b strings.Builder
	for _, i := range order {
		fmt.Fprintf(&b, "%d.%d:%x ", kernel[i].Prod, kernel[i].Dot, []uint64(las[i]))
	}
	return b.String()
}

// LR1 builds the canonical collection of LR(1) item sets, starting from [S' → · S, $].
func LR1(g *grammar.Grammar) *Automaton1 {
	a := &Automaton1{G: g}
	index := map[string]int{}
	add := func(kernel []Item, las []grammar.Set) int {
		key := kernelKey1(kernel, las)
		if i, ok := index[key]; ok {
			return i
		}
		i := len(a.States)
		index[key] = i
		items, sets := Closure1(g, kernel, las)
		a.States = append(a.States, State1{Index: i, Items: items, LA: sets, Kernel: len(kernel)})
		a.gotoOf = append(a.gotoOf, map[grammar.Symbol]int{})
		return i
	}
	end := g.NewSet()
	end.Add(g.End)
	add([]Item{{Prod: 0}}, []grammar.Set{end})
	for s := 0; s < len(a.States); s++ {
		st := a.States[s]
		for _, x := range symbolsAfterDot(g, st.Items) {
			var kernel []Item
			var las []grammar.Set
			for i, it := range st.Items {
				if y, ok := next(g, it); ok && y == x {
					kernel = append(kernel, Item{it.Prod, it.Dot + 1})
					las = append(las, st.LA[i])
				}
			}
			to := add(kernel, las)
			a.States[s].Trans = append(a.States[s].Trans, Transition{Symbol: x, To: to})
			a.gotoOf[s][x] = to
		}
	}
	return a
}

// Canonical builds the canonical LR(1) table: a complete item [A → α ·, L] reduces on the terminals of L.
func Canonical(a *Automaton1) *Table {
	g := a.G
	t := &Table{G: g, Method: Canonical1}
	for _, st := range a.States {
		var r row
		for i, it := range st.Items {
			if x, ok := next(g, it); ok {
				if g.IsTerminal(x) {
					r.add(x, Action{Shift, a.gotoOf[st.Index][x]}, []Item{it})
				}
				continue
			}
			if it.Prod == 0 {
				r.add(g.End, Action{Kind: Accept}, []Item{it})
				continue
			}
			for _, term := range st.LA[i].Members() {
				r.add(term, Action{Reduce, it.Prod}, []Item{it})
			}
		}
		t.addRow(st.Items, st.Kernel, r)
		gotos := make([]int, g.NumNonterminals())
		for i, nt := range g.Nonterminals() {
			gotos[i] = -1
			if to, ok := a.gotoOf[st.Index][nt]; ok {
				gotos[i] = to
			}
		}
		t.gotoTable = append(t.gotoTable, gotos)
	}
	return t
}

// LALR builds the LALR(1) table: the LR(1) states with the same core are merged into the LR(0) state of
// that core, with the union of their lookaheads. It has as many states as the LR(0) automaton.
func LALR(a *Automaton, a1 *Automaton1) *Table {
	cores := a.kernelIndex()
	merged := make([]map[Item]grammar.Set, len(a.States))
	for i := range merged {
		merged[i] = map[Item]grammar.Set{}
	}
	for _, st := range a1.States {
		s := cores[kernelKey(st.Items[:st.Kernel])]
		for i, it := range st.Items {
			if set, ok := merged[s][it]; ok {
				set.Union(st.LA[i])
			} else {
				merged[s][it] = st.LA[i].Clone()
			}
		}
	}
	return build(a, LALR1, func(state int, it Item) grammar.Set { return merged[state][it] })
}

// Summary is one line of a comparison of methods.
type Summary struct {
	Method       Method
	States       int
	ShiftReduce  int
	ReduceReduce int
	Actions      int // cells of the action part that are not empty
}

// Summarize counts the states, conflicts and cells of a table.
func Summarize(t *Table) Summary {
	s := Summary{Method: t.Method, States: t.NumStates()}
	for _, c := range t.Conflicts {
		if c.Kind() == "shift/reduce" {
			s.ShiftReduce++
		} else {
			s.ReduceReduce++
		}
	}
	s.Actions, _ = t.Cells()
	return s
}

// Compare builds the four tables of a grammar: LR(0), SLR(1), LALR(1) and canonical LR(1).
func Compare(g *grammar.Grammar) []Summary {
	a := LR0(g)
	a1 := LR1(g)
	return []Summary{
		Summarize(LR0Table(a)),
		Summarize(SLR(a)),
		Summarize(LALR(a, a1)),
		Summarize(Canonical(a1)),
	}
}
