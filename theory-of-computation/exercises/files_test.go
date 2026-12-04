package exercises

import (
	"flag"
	"os"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata"
	cfg "github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars"
	turing "github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines"
)

var update = flag.Bool("update", false, "write the drawings, the files and the output of the commands in the texts again")

func read(t *testing.T, name string) []string {
	t.Helper()
	data, err := os.ReadFile(name)
	if err != nil {
		t.Fatal(err)
	}
	return strings.Split(string(data), "\n")
}

func automaton(t *testing.T, name string) *automata.NFA {
	t.Helper()
	n, _, err := automata.Parse(strings.Join(read(t, name), "\n"))
	if err != nil {
		t.Fatalf("%s: %v", name, err)
	}
	return n
}

func dfa(t *testing.T, name string) *automata.DFA {
	t.Helper()
	return automata.Determinize(automaton(t, name))
}

func grammar(t *testing.T, name string) *cfg.Grammar {
	t.Helper()
	g, err := cfg.Parse(name, strings.Join(read(t, name), "\n"))
	if err != nil {
		t.Fatal(err)
	}
	return g
}

func stack(t *testing.T, name string) *cfg.PDA {
	t.Helper()
	p, err := cfg.ParsePDA(strings.Join(read(t, name), "\n"))
	if err != nil {
		t.Fatalf("%s: %v", name, err)
	}
	return p
}

func machine(t *testing.T, name string) *turing.Machine {
	t.Helper()
	m, err := turing.Parse(strings.Join(read(t, name), "\n"))
	if err != nil {
		t.Fatalf("%s: %v", name, err)
	}
	return m
}
