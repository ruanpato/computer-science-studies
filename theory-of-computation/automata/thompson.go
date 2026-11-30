package automata

import "slices"

// DefaultAlphabet is the alphabet that . and negated classes refer to when [Thompson] is given none:
// the printable ASCII characters, tab and newline.
var DefaultAlphabet = func() []rune {
	out := []rune{'\t', '\n'}
	for r := rune(' '); r <= '~'; r++ {
		out = append(out, r)
	}
	return out
}()

// Thompson builds an ε-NFA for the expression by Thompson's construction: every subexpression becomes a
// fragment with one start state and one accepting state, and the operators join fragments with
// ε-moves. The automaton has at most twice as many states as the expression has symbols and operators.
//
// The alphabet of the result is the given alphabet joined with the symbols of the expression. When the
// expression has . or a negated class and the alphabet is nil, [DefaultAlphabet] is used.
func Thompson(re *Regex, alphabet []rune) *NFA {
	alphabet = normalizeAlphabet(alphabet)
	if len(alphabet) == 0 && re.usesAlphabet() {
		alphabet = slices.Clone(DefaultAlphabet)
	}
	alphabet = mergeAlphabets(alphabet, re.Symbols())
	n := NewNFA(alphabet)
	start, end := thompson(n, re, alphabet)
	n.Start = start
	n.Accept[end] = true
	return n
}

// thompson adds the fragment of re to n and returns its start and accepting states.
func thompson(n *NFA, re *Regex, alphabet []rune) (int, int) {
	switch re.Op {
	case OpConcat:
		start, end := thompson(n, re.Subs[0], alphabet)
		for _, s := range re.Subs[1:] {
			s0, s1 := thompson(n, s, alphabet)
			n.AddTransition(end, Epsilon, s0)
			end = s1
		}
		return start, end
	}

	start := n.AddState("", false)
	var end int
	switch re.Op {
	case OpEmpty:
		end = n.AddState("", false)
	case OpEpsilon:
		end = n.AddState("", false)
		n.AddTransition(start, Epsilon, end)
	case OpSymbol:
		end = n.AddState("", false)
		n.AddTransition(start, re.Sym, end)
	case OpAny, OpClass:
		end = n.AddState("", false)
		for _, sym := range classSymbols(re, alphabet) {
			n.AddTransition(start, sym, end)
		}
	case OpUnion:
		var ends []int
		for _, s := range re.Subs {
			s0, s1 := thompson(n, s, alphabet)
			n.AddTransition(start, Epsilon, s0)
			ends = append(ends, s1)
		}
		end = n.AddState("", false)
		for _, e := range ends {
			n.AddTransition(e, Epsilon, end)
		}
	case OpStar, OpPlus, OpOptional:
		s0, s1 := thompson(n, re.Subs[0], alphabet)
		end = n.AddState("", false)
		n.AddTransition(start, Epsilon, s0)
		n.AddTransition(s1, Epsilon, end)
		if re.Op != OpPlus {
			n.AddTransition(start, Epsilon, end) // zero times
		}
		if re.Op != OpOptional {
			n.AddTransition(s1, Epsilon, s0) // once more
		}
	}
	return start, end
}

// classSymbols returns the symbols a class or . stands for over the alphabet.
func classSymbols(re *Regex, alphabet []rune) []rune {
	switch {
	case re.Op == OpAny:
		return alphabet
	case re.Negated:
		return slices.DeleteFunc(slices.Clone(alphabet), func(r rune) bool {
			_, found := slices.BinarySearch(re.Set, r)
			return found
		})
	}
	return re.Set
}
