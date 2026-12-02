package cfg

import "slices"

// CYK is the recogniser of Cocke, Younger and Kasami for one grammar in Chomsky normal form.
type CYK struct {
	grammar  *Grammar
	symbols  []Symbol       // the non-terminals
	index    map[Symbol]int // and their places
	terminal map[Symbol][]int
	binary   []binary
	empty    bool // the empty word is in the language
}

type binary struct{ left, b, c int }

// NewCYK prepares a grammar in Chomsky normal form; any other grammar is an error.
func NewCYK(g *Grammar) (*CYK, error) {
	if err := CheckCNF(g); err != nil {
		return nil, err
	}
	c := &CYK{grammar: g, symbols: g.Nonterminals(), index: map[Symbol]int{}, terminal: map[Symbol][]int{}}
	for i, s := range c.symbols {
		c.index[s] = i
	}
	for _, p := range g.Productions {
		left := c.index[p.Left]
		switch len(p.Right) {
		case 0:
			c.empty = true
		case 1:
			c.terminal[p.Right[0]] = append(c.terminal[p.Right[0]], left)
		case 2:
			c.binary = append(c.binary, binary{left, c.index[p.Right[0]], c.index[p.Right[1]]})
		}
	}
	return c, nil
}

// Table is the result of the algorithm for one word: the cell (i, length) holds the non-terminals that
// derive the length terminals from position i on.
type Table struct {
	cyk  *CYK
	Word []Symbol
	// cells[length-1][i][A] says how A derives that part of the word; the zero value means it does not.
	cells [][][]reason
}

// reason is the first way found to derive a part of the word: a terminal, when split is 0, or the binary
// production b → B C with split terminals for B.
type reason struct {
	ok    bool
	split int
	b     binary
}

// Run fills the table for a word, in O(n³ |G|) time and O(n² |N|) space.
func (c *CYK) Run(word []Symbol) *Table {
	n := len(word)
	t := &Table{cyk: c, Word: word, cells: make([][][]reason, n)}
	for length := 1; length <= n; length++ {
		t.cells[length-1] = make([][]reason, n-length+1)
		for i := range t.cells[length-1] {
			cell := make([]reason, len(c.symbols))
			t.cells[length-1][i] = cell
			if length == 1 {
				for _, a := range c.terminal[word[i]] {
					cell[a].ok = true
				}
			}
			for split := 1; split < length; split++ {
				first, second := t.cells[split-1][i], t.cells[length-split-1][i+split]
				for _, b := range c.binary {
					if !cell[b.left].ok && first[b.b].ok && second[b.c].ok {
						cell[b.left] = reason{true, split, b}
					}
				}
			}
		}
	}
	return t
}

// Accepted reports whether the grammar generates the word. The empty word has no cell: it is accepted
// when the grammar has S → ε.
func (t *Table) Accepted() bool {
	if len(t.Word) == 0 {
		return t.cyk.empty
	}
	return t.cells[len(t.Word)-1][0][t.cyk.index[t.cyk.grammar.Start]].ok
}

// Cell returns the non-terminals that derive the length terminals from position i on, counted from 0, in
// the order of the grammar.
func (t *Table) Cell(i, length int) []Symbol {
	var out []Symbol
	for a, r := range t.cells[length-1][i] {
		if r.ok {
			out = append(out, t.cyk.symbols[a])
		}
	}
	return out
}

// Tree returns a parse tree of the word in the normal form, or nil when the word is rejected.
func (t *Table) Tree() *Tree {
	if !t.Accepted() {
		return nil
	}
	start := t.cyk.grammar.Start
	if len(t.Word) == 0 {
		return &Tree{Symbol: start}
	}
	var build func(a, i, length int) *Tree
	build = func(a, i, length int) *Tree {
		r := t.cells[length-1][i][a]
		node := &Tree{Symbol: t.cyk.symbols[a]}
		if r.split == 0 {
			node.Children = []*Tree{{Symbol: t.Word[i]}}
		} else {
			node.Children = []*Tree{build(r.b.b, i, r.split), build(r.b.c, i+r.split, length-r.split)}
		}
		return node
	}
	return build(slices.Index(t.cyk.symbols, start), 0, len(t.Word))
}

// Accepts converts a grammar to Chomsky normal form and runs CYK on a word.
func Accepts(g *Grammar, word []Symbol) bool {
	cnf, _ := ToCNF(g)
	c, err := NewCYK(cnf)
	if err != nil {
		panic("cfg: ToCNF did not give Chomsky normal form: " + err.Error())
	}
	return c.Run(word).Accepted()
}
