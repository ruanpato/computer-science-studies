package cfg

import (
	"cmp"
	"slices"
)

// Language returns every word of a grammar with at most maxLen terminals, shortest first; words of one
// length are in the order of the terminals of the grammar.
//
// It follows the definition of the language: the words of a non-terminal are the concatenations of words
// of the symbols of its alternatives. For each length, it applies every production until no word is new,
// which ends because there are finitely many words of that length. Words that would not fit in any word of
// the grammar with at most maxLen terminals are not listed. No transformation of the grammar is involved, so
// the tests use it to judge them.
func Language(g *Grammar, maxLen int) [][]Symbol {
	terminals := g.Terminals()
	letter := map[Symbol]string{}
	for i, t := range terminals {
		letter[t] = string(rune(i + 1))
	}
	// words[A][n] holds the words of length n that A derives, one rune per terminal.
	words := map[Symbol][]map[string]bool{}
	room := g.room(maxLen)
	for _, s := range g.Nonterminals() {
		words[s] = make([]map[string]bool, maxLen+1)
		for n := range words[s] {
			words[s][n] = map[string]bool{}
		}
	}
	for n := 0; n <= maxLen; n++ {
		for changed := true; changed; {
			changed = false
			for _, p := range g.Productions {
				if n > room[p.Left] {
					continue
				}
				var found []string
				var concat func(right []Symbol, left int, prefix string)
				concat = func(right []Symbol, left int, prefix string) {
					switch {
					case len(right) == 0:
						if left == 0 && !words[p.Left][n][prefix] {
							found = append(found, prefix)
						}
					case right[0].Terminal():
						if left > 0 {
							concat(right[1:], left-1, prefix+letter[right[0]])
						}
					default:
						for k := range left + 1 {
							if len(right) == 1 && k < left {
								continue
							}
							for w := range words[right[0]][k] {
								concat(right[1:], left-k, prefix+w)
							}
						}
					}
				}
				concat(p.Right, n, "")
				for _, w := range found {
					if !words[p.Left][n][w] {
						words[p.Left][n][w] = true
						changed = true
					}
				}
			}
		}
	}
	var out [][]Symbol
	for _, set := range words[g.Start] {
		sorted := make([]string, 0, len(set))
		for w := range set {
			sorted = append(sorted, w)
		}
		slices.Sort(sorted)
		for _, w := range sorted {
			word := make([]Symbol, 0, len(w))
			for _, r := range w {
				word = append(word, terminals[r-1])
			}
			out = append(out, word)
		}
	}
	return out
}

// room returns, for each non-terminal, how long its part of a word of at most maxLen terminals can be: what is
// left once the rest of the word is as short as it gets; negative when it has no part in any such word.
func (g *Grammar) room(maxLen int) map[Symbol]int {
	shortest := map[Symbol]int{} // the length of the shortest word of each symbol, or never
	const never = 1 << 30
	for _, t := range g.Terminals() {
		shortest[t] = 1
	}
	for _, s := range g.Nonterminals() {
		shortest[s] = never
	}
	length := func(symbols []Symbol) int {
		n := 0
		for _, s := range symbols {
			n = min(n+shortest[s], never)
		}
		return n
	}
	for changed := true; changed; {
		changed = false
		for _, p := range g.Productions {
			if n := length(p.Right); n < shortest[p.Left] {
				shortest[p.Left] = n
				changed = true
			}
		}
	}
	room := map[Symbol]int{}
	for _, s := range g.Nonterminals() {
		room[s] = -1
	}
	room[g.Start] = maxLen
	for changed := true; changed; {
		changed = false
		for _, p := range g.Productions {
			for i, s := range p.Right {
				if s.Terminal() {
					continue
				}
				if n := room[p.Left] - length(p.Right[:i]) - length(p.Right[i+1:]); n > room[s] {
					room[s] = n
					changed = true
				}
			}
		}
	}
	return room
}

// Difference is a word that only one of two languages has.
type Difference struct {
	Word    []Symbol
	InFirst bool
}

// Compare looks for a shortest word of at most maxLen terminals that one grammar generates and the other
// does not; nil means that they agree up to that length. Terminals are the same when they have the same
// text: "x" in one grammar is x in another. No algorithm can compare two grammars for every length.
func Compare(a, b *Grammar, maxLen int) *Difference {
	la, lb := Language(a, maxLen), Language(b, maxLen)
	only := func(words, others [][]Symbol) []Symbol {
		in := map[string]bool{}
		for _, w := range others {
			in[wordKey(w)] = true
		}
		for _, w := range words {
			if !in[wordKey(w)] {
				return w
			}
		}
		return nil
	}
	first, second := only(la, lb), only(lb, la)
	switch {
	case first == nil && second == nil:
		return nil
	case second == nil || first != nil && cmp.Compare(len(first), len(second)) <= 0:
		return &Difference{first, true}
	}
	return &Difference{second, false}
}

func wordKey(word []Symbol) string {
	key := ""
	for _, s := range word {
		key += s.Name + "\x00"
	}
	return key
}
