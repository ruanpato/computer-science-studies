package automata

import (
	"slices"
	"strconv"
	"strings"
	"unicode/utf8"
)

// Minimize returns the minimal DFA for the language of d, with a partial transition function: the
// state that rejects everything is left out. States are numbered in breadth-first order from the start,
// taking symbols in alphabet order, so two DFAs for the same language minimise to the same transition
// table; only the names may differ. A state that merges several states of d is named after them, as in
// {A,B}. States with different tags are never merged.
func Minimize(d *DFA) *DFA {
	m, _ := minimize(d, false)
	return m
}

// MinimizeComplete is [Minimize] with a total transition function: the dead state stays when the
// language needs one.
func MinimizeComplete(d *DFA) *DFA {
	m, _ := minimize(d, true)
	return m
}

// Refinement records the partition refinement behind [Minimize]. Automaton is d made complete and
// restricted to its reachable states; Rounds[i] is the partition of its states after round i, each
// block sorted, the blocks in order of their smallest state. Round 0 splits the states by whether they
// accept, and by tag.
type Refinement struct {
	Automaton *DFA
	Rounds    [][][]int
}

// MinimizeTrace is [Minimize] that also returns the rounds of the partition refinement.
func MinimizeTrace(d *DFA) (*DFA, Refinement) {
	return minimize(d, false)
}

func minimize(d *DFA, complete bool) (*DFA, Refinement) {
	c := reachable(d.Complete())
	block, rounds := refine(c)

	// One state of the quotient per block, its moves taken from any member.
	blocks := len(rounds[len(rounds)-1])
	members := make([][]int, blocks)
	for q, b := range block {
		members[b] = append(members[b], q)
	}
	q := NewDFA(c.Alphabet)
	for b := range blocks {
		first := members[b][0]
		q.AddState(blockName(c, members[b]), c.Accept[first])
		q.Tags[b] = c.Tags[first]
	}
	q.Start = block[c.Start]
	for b := range blocks {
		first := members[b][0]
		for _, sym := range c.Alphabet {
			q.Delta[b][sym] = block[c.Delta[first][sym]]
		}
	}
	if !complete {
		q = dropDead(q)
	}
	return canonical(q), Refinement{Automaton: c, Rounds: rounds}
}

// refine runs Moore's partition refinement on a complete DFA. It returns the block of each state and
// the partition after each round.
func refine(c *DFA) ([]int, [][][]int) {
	block := make([]int, c.NumStates())
	ids := map[string]int{}
	for q := range block {
		key := strconv.FormatBool(c.Accept[q]) + "/" + strconv.Itoa(c.Tags[q])
		if _, ok := ids[key]; !ok {
			ids[key] = len(ids)
		}
		block[q] = ids[key]
	}
	block, count := renumberBlocks(block)
	rounds := [][][]int{partition(block, count)}
	for {
		ids := map[string]int{}
		next := make([]int, len(block))
		for q := range block {
			var key strings.Builder
			key.WriteString(strconv.Itoa(block[q]))
			for _, sym := range c.Alphabet {
				key.WriteByte(' ')
				key.WriteString(strconv.Itoa(block[c.Delta[q][sym]]))
			}
			k := key.String()
			if _, ok := ids[k]; !ok {
				ids[k] = len(ids)
			}
			next[q] = ids[k]
		}
		next, nextCount := renumberBlocks(next)
		if nextCount == count {
			return block, rounds
		}
		block, count = next, nextCount
		rounds = append(rounds, partition(block, count))
	}
}

// renumberBlocks numbers the blocks in order of their smallest state.
func renumberBlocks(block []int) ([]int, int) {
	ids := map[int]int{}
	out := make([]int, len(block))
	for q, b := range block {
		if _, ok := ids[b]; !ok {
			ids[b] = len(ids)
		}
		out[q] = ids[b]
	}
	return out, len(ids)
}

func partition(block []int, count int) [][]int {
	out := make([][]int, count)
	for q, b := range block {
		out[b] = append(out[b], q)
	}
	return out
}

func blockName(d *DFA, members []int) string {
	if len(members) == 1 {
		return d.Names[members[0]]
	}
	names := make([]string, len(members))
	for i, q := range members {
		names[i] = d.Names[q]
	}
	if joined := "{" + strings.Join(names, ",") + "}"; utf8.RuneCountInString(joined) <= maxBlockName {
		return joined
	}
	return names[0] + "+" + strconv.Itoa(len(names)-1)
}

// maxBlockName is the longest name a merged state gets; a longer one becomes the name of its first
// state followed by + and the number of the others, as in {idle,meow}+3.
const maxBlockName = 24

// reachable returns the DFA restricted to the states reachable from the start.
func reachable(d *DFA) *DFA {
	order := bfsOrder(d)
	return renumber(d, order)
}

// canonical renumbers the states in breadth-first order from the start, symbols in alphabet order.
func canonical(d *DFA) *DFA {
	return renumber(d, bfsOrder(d))
}

func bfsOrder(d *DFA) []int {
	seen := make([]bool, d.NumStates())
	order := []int{d.Start}
	seen[d.Start] = true
	for i := 0; i < len(order); i++ {
		for _, sym := range d.Alphabet {
			if t, ok := d.Delta[order[i]][sym]; ok && !seen[t] {
				seen[t] = true
				order = append(order, t)
			}
		}
	}
	return order
}

// renumber keeps the states in order, in that order, and drops the others with the moves into them.
func renumber(d *DFA, order []int) *DFA {
	index := make([]int, d.NumStates())
	for i := range index {
		index[i] = -1
	}
	for i, q := range order {
		index[q] = i
	}
	out := NewDFA(d.Alphabet)
	for _, q := range order {
		s := out.AddState(d.Names[q], d.Accept[q])
		out.Tags[s] = d.Tags[q]
	}
	out.Start = index[d.Start]
	for i, q := range order {
		for sym, t := range d.Delta[q] {
			if index[t] >= 0 {
				out.Delta[i][sym] = index[t]
			}
		}
	}
	return out
}

// dropDead removes the states from which no accepting state can be reached, keeping the start.
func dropDead(d *DFA) *DFA {
	live := make([]bool, d.NumStates())
	for q, acc := range d.Accept {
		live[q] = acc
	}
	for changed := true; changed; {
		changed = false
		for q := range d.Delta {
			if live[q] {
				continue
			}
			for _, t := range d.Delta[q] {
				if live[t] {
					live[q] = true
					changed = true
					break
				}
			}
		}
	}
	var keep []int
	for q := range live {
		if live[q] || q == d.Start {
			keep = append(keep, q)
		}
	}
	if !slices.Contains(keep, d.Start) {
		keep = append(keep, d.Start)
	}
	out := renumber(d, keep)
	if !live[d.Start] {
		// The language is empty: one rejecting state with no moves.
		out.Delta[out.Start] = map[rune]int{}
	}
	return out
}
