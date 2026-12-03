package automata

import (
	"bytes"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"math/rand/v2"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
)

// testdata/answers.json holds what this package answers for the sample automata, for files with mistakes
// and for automata, words and expressions drawn from fixed seeds. An implementation in another language
// reads it to check that it gives the same answers, without Go: the web visualiser does. The test below
// keeps the file equal to the package; go test . -update writes it again.

var update = flag.Bool("update", false, "write testdata/answers.json from the current answers")

// answerRun is one word, the states after each symbol (the first set is the one before any) and the verdict.
type answerRun struct {
	Word     string  `json:"word"`
	Trace    [][]int `json:"trace"`
	Accepted bool    `json:"accepted"`
}

// answer is what the package says of one file or of one expression. Dfa and Min are the results of
// Determinize and Minimize; where only the reading is compared, they and the runs are empty.
type answer struct {
	File     string // a file of examples/, instead of Text
	Text     string
	Expr     *string
	Alphabet string // the alphabet given with Expr
	Error    string
	Kind     string
	Format   string
	Dfa      string
	Min      string
	Runs     []answerRun
}

func runsOf(n *NFA, words []string) []answerRun {
	var runs []answerRun
	for _, w := range words {
		run := answerRun{Word: w, Accepted: n.Accepts(w)}
		for _, step := range n.Trace(w) {
			run.Trace = append(run.Trace, append([]int{}, step.States...))
		}
		runs = append(runs, run)
	}
	return runs
}

func (a *answer) convert(n *NFA) {
	a.Dfa = Determinize(n).Format()
	if d, err := n.ToDFA(); err == nil {
		a.Min = Minimize(d).Format()
	} else {
		a.Min = Minimize(Determinize(n)).Format()
	}
}

// drawWords draws words of up to eight symbols; one in ten ends in a symbol that the alphabet may not have.
func drawWords(r *rand.Rand, alphabet []rune, count int) []string {
	out := []string{""}
	for len(out) < count {
		var w []rune
		for range 1 + r.IntN(8) {
			if len(alphabet) > 0 {
				w = append(w, alphabet[r.IntN(len(alphabet))])
			}
		}
		if r.IntN(10) == 0 {
			w = append(w, '?')
		}
		if !slices.Contains(out, string(w)) {
			out = append(out, string(w))
		} else if len(alphabet) == 0 {
			break
		}
	}
	return out
}

// drawText draws a file line by line: most lines are right, and some are made of any words of the format.
func drawText(r *rand.Rand) string {
	pick := func(from ...string) string { return from[r.IntN(len(from))] }
	state := func() string { return pick("p", "q", "start", "ε") }
	symbol := func() string { return pick("a", "a", "b", "é", "ε", "eps", `\s`, `\#`, `\\`, `\ε`, "ab", `\`) }
	var b strings.Builder
	if r.IntN(8) > 0 {
		b.WriteString("start p\n")
	}
	for range 1 + r.IntN(6) {
		switch r.IntN(9) {
		case 0:
			b.WriteString("accept " + state())
		case 1:
			b.WriteString("kind " + pick("dfa", "nfa", "enfa", "ε-nfa", "pda"))
		case 2:
			b.WriteString("alphabet a b " + symbol())
		case 3:
			b.WriteString("tag " + state() + " " + pick("0", "7", "+3", "-1", "-0", "007", "1.5", "x"))
		case 4:
			for range r.IntN(5) {
				b.WriteString(pick("start", "states", "accept", "->", "# tail", "p", "q", "a", `"a"`, "\u0001", "\u00a0") + " ")
			}
		default:
			b.WriteString(state() + pick(" ", "\t", "\u00a0") + symbol() + " -> " + state())
			if r.IntN(3) == 0 {
				b.WriteString(" " + state())
			}
		}
		b.WriteString(pick("\n", "\n", "\r\n", " # note\n"))
	}
	return b.String()
}

func answers(t *testing.T) (files, exprs []answer) {
	read := func(a answer) (*NFA, answer) {
		n, kind, err := Parse(a.Text)
		if err != nil {
			a.Error = err.Error()
			return nil, a
		}
		a.Kind, a.Format = kind.String(), n.Format()
		return n, a
	}

	names, err := filepath.Glob("examples/*.fa")
	if err != nil || len(names) == 0 {
		t.Fatalf("no sample automata: %v", err)
	}
	slices.Sort(names)
	for i, name := range names {
		data, err := os.ReadFile(name)
		if err != nil {
			t.Fatal(err)
		}
		text := strings.ReplaceAll(string(data), "\r\n", "\n")
		n, a := read(answer{Text: text})
		a.File, a.Text = filepath.Base(name), ""
		a.convert(n)
		a.Runs = runsOf(n, drawWords(rand.New(rand.NewPCG(uint64(i), 20)), n.Alphabet, 40))
		files = append(files, a)
	}

	for _, text := range []string{
		"", "# only a comment\n", "a x -> b\n", "start a\nkind dfa\na x -> b c\n", "start a\nkind nfa\na ε -> b\n",
		"start a\nkind dfa\na eps -> b\n", "kind enfa\nstart a\n", "kind\nstart a\n", "kind zfa\nstart a\n",
		"start a\nalphabet x\na y -> b\n", "start a\nalphabet x ε\n", "alphabet\nstart a\na x -> a\n",
		"start a\na xy -> b\n", "start a\na \\x -> b\n", "start a\nfinal a\n", "start a\na x ->\n", "start a b\n", "start\n",
		"start a\nstart b\n", "start a\ntag a 1\n", "start a\naccept a\ntag a -1\n", "start a\naccept a\ntag a\n",
		"start a\nstates a\n", "states a b a\nstart a\n", "states\nstates a\nstart a\n", "accept\nstart a\n",
		"start a\na \\s -> b\na \\t -> b\na \\n -> b\na \\# -> b\na \\ε -> b\na \\\\ -> b\na eps -> b\n",
		"start a\na \U0001F63A -> b\na \uff5e -> b\na \\ε -> b\na z -> b\n", // sorted by code point
		"start a\n\"q\\\"\t\"\n", "start a\n\u0007\u007f\u200b\ufeff\U0001F63A\u0301\n", "start a\na \"\\\" -> b\n",
		"start __proto__\naccept constructor\n__proto__ a -> constructor toString\n",
		"start <img/src=x/onerror=alert(1)>\naccept <b>\n<img/src=x/onerror=alert(1)> < -> <b>\n<b> & -> <b>\n",
		"start start\naccept accept\nstart accept -> accept\n", "start start\naccept accept\nstart a -> accept\naccept a -> start\n",
		"start a\u0085accept a\u3000b\n", "start a\raccept a\n", "start a\r\naccept a", "start a#b\naccept a#b #c\n",
	} {
		n, a := read(answer{Text: text})
		if n != nil {
			a.convert(n)
			a.Runs = runsOf(n, drawWords(rand.New(rand.NewPCG(1, 21)), n.Alphabet, 6))
		}
		files = append(files, a)
	}
	for seed := range uint64(150) {
		_, a := read(answer{Text: drawText(rand.New(rand.NewPCG(seed, 22)))})
		files = append(files, a)
	}
	for seed := range uint64(40) {
		r := rand.New(rand.NewPCG(seed, 23))
		n := randomNFA(r, []rune("abc")[:1+r.IntN(3)])
		for q := range n.Accept {
			if n.Accept[q] && r.IntN(4) == 0 {
				n.Tags[q] = r.IntN(3)
			}
		}
		_, a := read(answer{Text: n.Format()})
		a.convert(n)
		a.Runs = runsOf(n, drawWords(r, n.Alphabet, 10))
		files = append(files, a)
	}

	type expression struct{ expr, alphabet string }
	list := []expression{
		{"[^a]", "abc"}, {"[^a]", ""}, {".", ""}, {".+x", "xyz"}, {"ab", "xyz"}, {"", "ab"},
	}
	for _, expr := range []string{
		"", "a", "(a|b)*abb", "a|b*", "ab|c", "a?b+c*", "a**", "(a?)+", "()", "ε", "∅", "∅*a", "a|", "|", "a|b|c|", "[+\\-]?[01]+(\\.[01]+)?",
		"[a-e]x", "[a-]", "[-a]", "[]a]", "[^]a]", "[a^]", "[\\]\\-]", "[\\n-\\r]", "\\*\\(\\\\", "\\é", "\\ ", "a b", "[😺-😼]",
		"(ab", "ab)", "((a)", "*a", "a|+", "?", "[ab", "[^", "[", "[]", "[^]", "[z-a]", "[a-", `a\`, `\d`, `[\d]`, `[a-\`, "]", "a]", "a)b|*", "(*)",
	} {
		list = append(list, expression{expr: expr})
	}
	for seed := range uint64(60) {
		// Any string of these characters: a few are expressions, and most have a mistake somewhere.
		r := rand.New(rand.NewPCG(seed, 24))
		var b strings.Builder
		for range 2 + r.IntN(9) {
			b.WriteRune([]rune(`aabb01()|*+?[]^-\.ε`)[r.IntN(19)])
		}
		list = append(list, expression{expr: b.String()})
	}
	for i, e := range list {
		a := answer{Expr: &e.expr, Alphabet: e.alphabet}
		re, err := ParseRegex(e.expr)
		if err != nil {
			a.Error = err.Error()
		} else {
			n := Thompson(re, []rune(e.alphabet))
			a.Kind, a.Format = n.Kind().String(), n.Format()
			a.convert(n)
			a.Runs = runsOf(n, drawWords(rand.New(rand.NewPCG(uint64(i), 25)), n.Alphabet, 6))
		}
		exprs = append(exprs, a)
	}
	return files, exprs
}

// writeAnswers writes one field and one run per line, so that a difference is easy to read.
func writeAnswers(b *bytes.Buffer, name string, list []answer) error {
	marshal := func(v any) (string, error) {
		var out bytes.Buffer
		enc := json.NewEncoder(&out)
		enc.SetEscapeHTML(false)
		err := enc.Encode(v)
		return strings.TrimSpace(out.String()), err
	}
	b.WriteString("  \"" + name + "\": [\n")
	for i, a := range list {
		var fields []string
		field := func(name string, value any, present bool) error {
			if !present {
				return nil
			}
			line, err := marshal(value)
			fields = append(fields, fmt.Sprintf("      %q: %s", name, line))
			return err
		}
		if err := errors.Join(
			field("file", a.File, a.File != ""),
			field("text", a.Text, a.File == "" && a.Expr == nil),
			field("expr", a.Expr, a.Expr != nil),
			field("alphabet", a.Alphabet, a.Alphabet != ""),
			field("error", a.Error, a.Error != ""),
			field("kind", a.Kind, a.Kind != ""),
			field("format", a.Format, a.Format != ""),
			field("dfa", a.Dfa, a.Dfa != ""),
			field("min", a.Min, a.Min != ""),
		); err != nil {
			return err
		}
		b.WriteString("    {\n" + strings.Join(fields, ",\n"))
		if len(a.Runs) > 0 {
			b.WriteString(",\n      \"runs\": [\n")
			for j, run := range a.Runs {
				line, err := marshal(run)
				if err != nil {
					return err
				}
				b.WriteString("        " + line)
				if j < len(a.Runs)-1 {
					b.WriteString(",")
				}
				b.WriteString("\n")
			}
			b.WriteString("      ]")
		}
		b.WriteString("\n    }")
		if i < len(list)-1 {
			b.WriteString(",")
		}
		b.WriteString("\n")
	}
	b.WriteString("  ]")
	return nil
}

func TestAnswersForOtherLanguagesAreCurrent(t *testing.T) {
	files, exprs := answers(t)
	var b bytes.Buffer
	b.WriteString("{\n")
	if err := writeAnswers(&b, "files", files); err != nil {
		t.Fatal(err)
	}
	b.WriteString(",\n")
	if err := writeAnswers(&b, "expressions", exprs); err != nil {
		t.Fatal(err)
	}
	b.WriteString("\n}\n")
	if !json.Valid(b.Bytes()) {
		t.Fatal("the answers are not valid JSON")
	}

	path := filepath.Join("testdata", "answers.json")
	if *update {
		if err := os.MkdirAll("testdata", 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(path, b.Bytes(), 0o644); err != nil {
			t.Fatal(err)
		}
		return
	}
	want, err := os.ReadFile(path)
	if err != nil {
		t.Fatalf("%v (run go test . -update to write it)", err)
	}
	got, saved := strings.Split(b.String(), "\n"), strings.Split(string(want), "\n")
	for i := range max(len(got), len(saved)) {
		if i >= len(got) || i >= len(saved) || got[i] != saved[i] {
			t.Fatalf("%s is not what the package answers, from line %d on: check the change, then run go test . -update", path, i+1)
		}
	}
}
