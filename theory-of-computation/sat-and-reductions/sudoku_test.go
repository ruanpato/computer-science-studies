package sat

import (
	"errors"
	"reflect"
	"strings"
	"testing"
)

// Puzzles that the generator draws have one solution, which the solver finds and the check accepts; a puzzle
// without a solution and one with several are recognised.
func TestSudoku(t *testing.T) {
	for seed := range uint64(5) {
		for side := 2; side <= 3 && int(seed) < 7-2*side; side++ {
			s := RandomSudoku(NewRand(seed), side)
			again, err := ParseSudoku(s.String())
			if err != nil || !reflect.DeepEqual(again, s) {
				t.Fatalf("drawn and read again: %v\n%s", err, s)
			}
			solution, only, _ := s.Solve(Options{})
			if solution == nil || !only || s.Check(solution) != nil {
				t.Errorf("seed %d: %v, only %v\n%s", seed, solution, only, s)
			}
		}
	}
	empty := NewSudoku(2)
	if solution, only, _ := empty.Solve(Options{}); solution == nil || only || empty.Check(solution) != nil {
		t.Errorf("the empty puzzle has many solutions: %v %v", solution, only)
	}
	wrong, _ := ParseSudoku("11.. .... .... ....")
	if solution, _, r := wrong.Solve(Options{}); solution != nil || r.Status != Unsatisfiable {
		t.Errorf("two ones in a row: %v", solution)
	}
}

// A puzzle that cannot be read is named with the line of the mistake, and a wrong solution is refused.
func TestSudokuMistakes(t *testing.T) {
	for _, c := range []struct {
		text string
		line int
		want string
	}{
		{"1234\n12x4", 2, "'x' is not a cell"},
		{"1234\n", 1, "the puzzle has 4 cells"},
		{"# four\n1234 3412\n2143 4325", 3, "the number 5 does not fit in a puzzle of 4×4"},
	} {
		_, err := ParseSudoku(c.text)
		var at *ParseError
		if !errors.As(err, &at) || at.Line != c.line || !strings.Contains(at.Msg, c.want) {
			t.Errorf("%q: %v, want line %d and %q", c.text, err, c.line, c.want)
		}
	}
	s, _ := ParseSudoku("1... .... .... ....")
	for text, want := range map[string]string{
		"1234 3412 2143 4321": "",
		"2134 3412 1243 4321": "row 1, column 1 has 2 and not the given 1",
		"1234 3412 2143 4312": "misses a number",
		"1... .... .... ....": "misses a number",
	} {
		solution, _ := ParseSudoku(text)
		if err := s.Check(solution); (err == nil) != (want == "") || (err != nil && !strings.Contains(err.Error(), want)) {
			t.Errorf("%s: %v, want %q", text, err, want)
		}
	}
}
