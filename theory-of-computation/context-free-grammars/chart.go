package cfg

import "math/big"

// Chart holds every way in which the productions of a grammar, as written, derive the parts of one word.
// It needs no normal form: ε-productions, unit productions and cycles are fine.
type Chart struct {
	g    *Grammar
	word []Symbol
	alts map[Symbol][][]Symbol
	// found[A][i][j] is the first derivation found of word[i:j] from A; it uses only parts found before
	// it, so following it always ends.
	found map[Symbol][][]*choice
}

// choice is an alternative of a non-terminal with the place where each of its symbols ends.
type choice struct {
	right []Symbol
	ends  []int
}

// NewChart fills the chart of a word, from the empty parts to the whole word. Parts of one length can
// depend on each other through nullable symbols and unit productions, so each length repeats until
// nothing is new.
func NewChart(g *Grammar, word []Symbol) *Chart {
	n := len(word)
	c := &Chart{g: g, word: word, alts: map[Symbol][][]Symbol{}, found: map[Symbol][][]*choice{}}
	nonterminals := g.Nonterminals()
	for _, s := range nonterminals {
		c.alts[s] = g.Alternatives(s)
		c.found[s] = make([][]*choice, n+1)
		for i := range c.found[s] {
			c.found[s][i] = make([]*choice, n+1)
		}
	}
	for length := 0; length <= n; length++ {
		for i := 0; i+length <= n; i++ {
			j := i + length
			for changed := true; changed; {
				changed = false
				for _, a := range nonterminals {
					if c.found[a][i][j] != nil {
						continue
					}
					c.choices(a, i, j, func(ch *choice) bool {
						c.found[a][i][j] = ch
						changed = true
						return false
					})
				}
			}
		}
	}
	return c
}

// derives reports whether a symbol derives word[i:j], as far as the chart is filled.
func (c *Chart) derives(s Symbol, i, j int) bool {
	if s.Terminal() {
		return j == i+1 && c.word[i] == s
	}
	return c.found[s][i][j] != nil
}

// completes returns, for each k, the places from which right[k:] derives the rest of the word up to j.
func (c *Chart) completes(right []Symbol, i, j int) [][]bool {
	ok := make([][]bool, len(right)+1)
	for k := range ok {
		ok[k] = make([]bool, j+1)
	}
	ok[len(right)][j] = true
	for k := len(right) - 1; k >= 0; k-- {
		for from := i; from <= j; from++ {
			for to := from; to <= j && !ok[k][from]; to++ {
				ok[k][from] = ok[k+1][to] && c.derives(right[k], from, to)
			}
		}
	}
	return ok
}

// choices calls yield with each way in which a derives word[i:j] in one production, until it returns
// false.
func (c *Chart) choices(a Symbol, i, j int, yield func(*choice) bool) {
	for _, right := range c.alts[a] {
		ok := c.completes(right, i, j)
		ends := make([]int, len(right))
		var place func(k, from int) bool
		place = func(k, from int) bool {
			if k == len(right) {
				return yield(&choice{right, append([]int(nil), ends...)})
			}
			for to := from; to <= j; to++ {
				if ok[k+1][to] && c.derives(right[k], from, to) {
					ends[k] = to
					if !place(k+1, to) {
						return false
					}
				}
			}
			return true
		}
		if ok[0][i] && !place(0, i) {
			return
		}
	}
}

// Accepted reports whether the grammar generates the word.
func (c *Chart) Accepted() bool { return c.derives(c.g.Start, 0, len(c.word)) }

// tree builds the subtree of a choice from the first derivation of each part.
func (c *Chart) tree(a Symbol, i int, ch *choice) *Tree {
	node := &Tree{Symbol: a}
	for k, s := range ch.right {
		if s.Terminal() {
			node.Children = append(node.Children, &Tree{Symbol: s})
		} else {
			node.Children = append(node.Children, c.tree(s, i, c.found[s][i][ch.ends[k]]))
		}
		i = ch.ends[k]
	}
	return node
}

// Trees returns up to two different parse trees of the word: none when it is rejected, and one when its
// tree is unique.
//
// The second tree takes another choice at some node of the first one. If the word has a second tree at
// all, such a node exists: two trees that agree on the choice at every node are the same.
func (c *Chart) Trees() []*Tree {
	if !c.Accepted() {
		return nil
	}
	n := len(c.word)
	first := c.tree(c.g.Start, 0, c.found[c.g.Start][0][n])

	// change returns the tree of a part with another choice at its topmost node that has one.
	var change func(a Symbol, i, j int) *Tree
	change = func(a Symbol, i, j int) *Tree {
		chosen := c.found[a][i][j]
		var other *Tree
		c.choices(a, i, j, func(ch *choice) bool {
			if !sameChoice(ch, chosen) {
				other = c.tree(a, i, ch)
				return false
			}
			return true
		})
		if other != nil {
			return other
		}
		from := i
		for k, s := range chosen.right {
			if !s.Terminal() {
				if sub := change(s, from, chosen.ends[k]); sub != nil {
					node := c.tree(a, i, chosen)
					node.Children[k] = sub
					return node
				}
			}
			from = chosen.ends[k]
		}
		return nil
	}
	if second := change(c.g.Start, 0, n); second != nil {
		return []*Tree{first, second}
	}
	return []*Tree{first}
}

func sameChoice(a, b *choice) bool {
	if FormatSymbols(a.right) != FormatSymbols(b.right) {
		return false
	}
	for k := range a.ends {
		if a.ends[k] != b.ends[k] {
			return false
		}
	}
	return true
}

// Count returns how many parse trees the word has, or nil when there are infinitely many, which happens
// when a non-terminal derives itself: A ⇒+ A.
func (c *Chart) Count() *big.Int {
	if !c.Accepted() {
		return new(big.Int)
	}
	type part struct {
		a    Symbol
		i, j int
	}
	type result struct {
		open bool     // being counted: reaching it again closes a cycle
		n    *big.Int // nil when infinite
	}
	memo := map[part]*result{}
	var count func(p part) *big.Int
	count = func(p part) *big.Int {
		if r := memo[p]; r != nil {
			if r.open {
				return nil
			}
			return r.n
		}
		r := &result{open: true}
		memo[p] = r
		total := new(big.Int)
		for _, right := range c.alts[p.a] {
			if ok := c.completes(right, p.i, p.j); ok[0][p.i] {
				total = add(total, c.ways(right, p.i, p.j, ok, func(s Symbol, i, j int) *big.Int {
					return count(part{s, i, j})
				}))
			}
		}
		r.open, r.n = false, total
		return total
	}
	return count(part{c.g.Start, 0, len(c.word)})
}

// ways counts the derivations of word[i:j] from the symbols of an alternative.
func (c *Chart) ways(right []Symbol, i, j int, ok [][]bool, count func(Symbol, int, int) *big.Int) *big.Int {
	one := big.NewInt(1)
	after := make([]*big.Int, j+1) // the ways from each place, for the symbols after k
	after[j] = one
	for k := len(right) - 1; k >= 0; k-- {
		here := make([]*big.Int, j+1)
		for from := i; from <= j; from++ {
			if !ok[k][from] || !c.reaches(right[:k], i, from) {
				continue
			}
			here[from] = new(big.Int)
			for to := from; to <= j; to++ {
				if !ok[k+1][to] || !c.derives(right[k], from, to) {
					continue
				}
				n := one
				if !right[k].Terminal() {
					n = count(right[k], from, to)
				}
				here[from] = add(here[from], multiply(n, after[to]))
			}
		}
		after = here
	}
	return after[i]
}

// reaches reports whether the symbols before a place derive the word up to it.
func (c *Chart) reaches(before []Symbol, i, from int) bool {
	return c.completes(before, i, from)[0][i]
}

// add and multiply treat nil as infinity; no factor is ever zero.
func add(a, b *big.Int) *big.Int {
	if a == nil || b == nil {
		return nil
	}
	return new(big.Int).Add(a, b)
}

func multiply(a, b *big.Int) *big.Int {
	if a == nil || b == nil {
		return nil
	}
	return new(big.Int).Mul(a, b)
}

// Ambiguity looks for the first word of at most maxLen terminals with more than one parse tree, and
// returns its chart, or nil when every word up to that length has one tree. No algorithm decides whether
// a grammar is ambiguous for every length, so nil proves nothing about longer words.
func Ambiguity(g *Grammar, maxLen int) (chart *Chart, words int) {
	for _, word := range Language(g, maxLen) {
		words++
		c := NewChart(g, word)
		if len(c.Trees()) > 1 {
			return c, words
		}
	}
	return nil, words
}

// Word returns the word of the chart.
func (c *Chart) Word() []Symbol { return c.word }
