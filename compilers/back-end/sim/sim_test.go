package sim

import (
	"strings"
	"testing"
)

// The format of the cache simulator: kinds in either case, addresses in hexadecimal or decimal, the
// size optional, comments and blank lines skipped.
func TestParseTrace(t *testing.T) {
	text := `# the armadillo's snack drawer
I 0x00400000 4
r 0x10010000
W 268500996 2   # decimal address, two bytes

R 0x7fffeffc 4
`
	got, err := ParseTrace(strings.NewReader(text))
	if err != nil {
		t.Fatal(err)
	}
	want := []Access{{'I', 0x00400000, 4}, {'R', 0x10010000, 4}, {'W', 268500996, 2}, {'R', 0x7fffeffc, 4}}
	if len(got) != len(want) {
		t.Fatalf("got %v", got)
	}
	for i := range want {
		if got[i] != want[i] {
			t.Errorf("line %d: %v, want %v", i, got[i], want[i])
		}
	}
	for _, bad := range []struct{ text, message string }{
		{"X 0x10", `line 1: the kind "X" is not I, R or W`},
		{"R zebra", `line 1: the address "zebra" is not a number of 32 bits`},
		{"\nW 0x10 0", `line 2: the size "0" is not a positive number`},
		{"R 0x10 4 extra", "line 1: 4 fields"},
		{"R 0x100000000", "not a number of 32 bits"},
	} {
		if _, err := ParseTrace(strings.NewReader(bad.text)); err == nil || !strings.Contains(err.Error(), bad.message) {
			t.Errorf("%q: %v", bad.text, err)
		}
	}
}

// The counts of a trace: fetches apart, reads and writes split between the stack and the rest, and how
// far the stack went down, from the first value of sp in RARS.
func TestCount(t *testing.T) {
	accesses := []Access{
		{'I', 0x00400000, 4}, {'I', 0x00400004, 4},
		{'W', 0x7fffeff8, 4}, {'W', 0x7fffefe8, 4}, {'R', 0x7fffeff8, 4},
		{'R', 0x10010000, 4}, {'W', 0x10010000, 4},
	}
	c := Count(accesses)
	want := Counts{Fetches: 2, Reads: 2, Writes: 3, StackReads: 1, StackWrites: 2, StackBytes: 0x7fffeffc - 0x7fffefe8}
	if c != want {
		t.Errorf("got %+v, want %+v", c, want)
	}
}

// The lines RARS writes at the end of a run are dropped; what the program wrote stays.
func TestCleanMessages(t *testing.T) {
	got := cleanMessages("3:19: runtime error: division by zero\n\nProgram terminated by calling exit\n")
	if got != "3:19: runtime error: division by zero\n" {
		t.Errorf("got %q", got)
	}
}
