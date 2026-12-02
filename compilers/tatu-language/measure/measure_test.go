package measure

import (
	"fmt"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/sim"
)

func needTools(t *testing.T) {
	t.Helper()
	if Available() {
		return
	}
	if os.Getenv("TATU_REQUIRE_RARS") != "" {
		t.Fatal("rars, rars-trace or python3 is not on the PATH")
	}
	t.Skip("rars, rars-trace and python3 are not on the PATH")
}

// A program of nine instructions by hand: main at 0x400000, with four, and twice, with five.
func image() *Image {
	return &Image{
		Symbols: []Symbol{{"main", textStart}, {"twice", textStart + 16}},
		Text: []uint32{
			0x00300513, 0x00c000ef, 0x00a00893, 0x00000073, // li a0, 3; jal twice; li a7, 10; ecall
			0xff010113, 0x00112623, 0x00151513, 0x01010113, 0x00008067, // addi sp, sp, -16; sw ra; slli; addi sp, sp, 16; ret
		},
	}
}

// A routine goes from its label to the next one, and the last to the end of the text. Its frame is read in
// the machine code, where addi sp, sp, -16 is 0xff010113.
func TestImage(t *testing.T) {
	m := image()
	for _, c := range []struct {
		name            string
		from, to, frame int
	}{{"main", 0, 16, 0}, {"twice", 16, 36, 16}} {
		from, to, err := m.Range(c.name)
		if err != nil || from != textStart+uint32(c.from) || to != textStart+uint32(c.to) {
			t.Errorf("%s: %#x to %#x, %v", c.name, from, to, err)
		}
		if frame, err := m.Frame(c.name); err != nil || frame != c.frame {
			t.Errorf("%s: a frame of %d, %v", c.name, frame, err)
		}
	}
	if _, _, err := m.Range("thrice"); err == nil {
		t.Error("a routine that does not exist has a range")
	}
}

// A data access belongs to the routine of the instruction fetched before it.
func TestRoutines(t *testing.T) {
	at := func(i int) sim.Access { return sim.Access{Kind: 'I', Address: textStart + uint32(4*i), Size: 4} }
	stack := sim.Access{Kind: 'W', Address: 0x7fffeff8, Size: 4}
	global := sim.Access{Kind: 'R', Address: dataStart, Size: 4}
	trace := []sim.Access{at(0), global, at(1), at(4), at(5), stack, at(6), at(7), at(8), at(2), at(3)}
	got, err := image().Routines(trace, "twice")
	if want := (Cost{Written: 5, Calls: 1, Run: 5, Stores: 1}); err != nil || got != want {
		t.Errorf("got %+v, %v, want %+v", got, err, want)
	}
	got, err = image().Routines(trace, "main", "twice")
	if want := (Cost{Written: 9, Calls: 1, Run: 9, Loads: 1, Stores: 1}); err != nil || got != want {
		t.Errorf("got %+v, %v, want %+v", got, err, want)
	}
}

// The addresses that RARS gives to the labels of two files, and the instructions between them: la takes
// two, and li one when the number fits in 12 bits.
func TestAssemble(t *testing.T) {
	needTools(t)
	dir := t.TempDir()
	write := func(name, text string) string {
		file := filepath.Join(dir, name)
		if err := os.WriteFile(file, []byte(text), 0o644); err != nil {
			t.Fatal(err)
		}
		return file
	}
	files := []string{
		write("main.s", ".data\nsnacks: .word 7\n.byte 1\n.text\n.globl main\nmain:\nla t0, snacks\njal dig\nli a7, 10\necall\n"),
		write("dig.s", ".data\n.globl depth\ndepth: .word 1\n.text\n.globl dig\ndig:\naddi sp, sp, -32\naddi sp, sp, 32\nret\n"),
	}
	m, err := Assemble(files, []string{"dig", "main", "depth"})
	if err != nil {
		t.Fatal(err)
	}
	if want := "[{main 4194304} {dig 4194324}]"; fmt.Sprint(m.Symbols) != want {
		t.Errorf("the symbols are %v, want %s", m.Symbols, want)
	}
	if len(m.Text) != 8 {
		t.Errorf("the text has %d instructions, want 8", len(m.Text))
	}
	if frame, err := m.Frame("dig"); frame != 32 || err != nil {
		t.Errorf("the frame of dig is %d, %v", frame, err)
	}
	bad := write("bad.s", ".text\nmain:\ndance t0\n")
	if _, err := Assemble([]string{bad}, []string{"main"}); err == nil || !strings.Contains(err.Error(), "RARS did not assemble") {
		t.Errorf("dance t0 gave %v", err)
	}
}

func TestParseReplay(t *testing.T) {
	text := `Accesses
  access       count  hits  misses  hit rate  miss rate
  fetches (I)      4     3       1   75.00 %    25.00 %
  reads (R)        2     1       1   50.00 %    50.00 %
  writes (W)       0     0       0         -          -
  total            6     4       2   66.67 %    33.33 %
`
	got, err := parseReplay(text, 64)
	want := CacheRun{Size: 64, Fetches: Hits{4, 3}, Data: Hits{2, 1}, Total: Hits{6, 4}}
	if err != nil || got != want {
		t.Errorf("got %+v, %v", got, err)
	}
	if got.Total.Rate() != "66.67 %" || got.Total.Misses() != 2 || (Hits{}).Rate() != "-" {
		t.Errorf("%s, %d misses", got.Total.Rate(), got.Total.Misses())
	}
	if _, err := parseReplay("Traceback", 64); err == nil {
		t.Error("the output of another program was accepted")
	}
}

func TestListing(t *testing.T) {
	asm := "# dig: digs\n        .globl dig\ndig:\n        li      t0, 1   # one\nloop:\n        j loop\n\n# nap: naps\nnap:\n        ret\n"
	if got := strings.Join(Listing(asm, "dig"), "\n"); got != "dig:\n    li    t0, 1\nloop:\n    j     loop" {
		t.Errorf("got\n%s", got)
	}
	if got := Listing(asm, "dance"); got != nil {
		t.Errorf("got %q", got)
	}
}

// The size of a sample changes in one place, and stops where the numbers stop fitting in an int.
func TestSource(t *testing.T) {
	for _, c := range Comparisons() {
		original, size, err := c.Source(0)
		if err != nil || size < 1 {
			t.Fatalf("%s: size %d, %v", c.Name, size, err)
		}
		changed, size, err := c.Source(3)
		if err != nil || size != 3 || !strings.Contains(changed, "int "+c.Variable+" = 3;") {
			t.Errorf("%s: size %d, %v", c.Name, size, err)
		}
		if a, b := strings.Split(original, "\n"), strings.Split(changed, "\n"); len(a) != len(b) {
			t.Errorf("%s: the other size changed the number of lines", c.Name)
		}
		if _, _, err := c.Source(c.Max + 1); err == nil {
			t.Errorf("%s: size %d was accepted", c.Name, c.Max+1)
		}
	}
}

// Every version of a comparison prints the same at several sizes, the calls are the ones that arithmetic
// gives, the program written by hand costs what the Stirling triangles recorded, and the cache simulator
// replays every access.
func TestCompare(t *testing.T) {
	needTools(t)
	root, err := Root()
	if err != nil {
		t.Fatal(err)
	}
	recorded := wordsCounts(t, root)
	for _, c := range Comparisons() {
		for _, size := range []int{1, 4, 8} {
			t.Run(fmt.Sprintf("%s-%d", c.Name, size), func(t *testing.T) {
				results, err := c.Run(root, t.TempDir(), size)
				if err != nil {
					t.Fatal(err)
				}
				calls := 0
				if c.Name == "factorial" {
					calls = 1 // 0! takes one call, and n! takes n
					for n := 1; n <= size; n++ {
						calls += n
					}
				} else {
					for n := 1; n <= size; n++ { // the number (n, k) takes 2 C(n, k) - 1 calls
						calls += 2*(1<<n-1) - n
					}
				}
				for _, r := range results {
					if r.Output != results[0].Output || r.Output == "" {
						t.Errorf("%s printed\n%sand %s\n%s", r.Version, r.Output, results[0].Version, results[0].Output)
					}
					if r.Routine.Calls != calls {
						t.Errorf("%s: %d calls, want %d", r.Version, r.Routine.Calls, calls)
					}
					if r.Routine.Run > r.Whole.Fetches || r.Routine.Run < r.Routine.Calls || r.Routine.Written < 10 {
						t.Errorf("%s: %+v in a program of %+v", r.Version, r.Routine, r.Whole)
					}
					if len(r.Cache) != len(CacheSizes) || r.Cache[0].Fetches.Accesses != r.Whole.Fetches {
						t.Errorf("%s: the cache saw %+v", r.Version, r.Cache)
					}
				}
				if strings.HasPrefix(c.Name, "stirling") {
					want, ok := recorded[fmt.Sprintf("words-%s %d", strings.TrimPrefix(c.Name, "stirling-"), size)]
					r := results[0]
					got := [4]int{r.Whole.Fetches, r.Whole.Reads, r.Whole.Writes, r.Stack}
					if ok != (size > 1) || ok && got != want {
						t.Errorf("by hand, %d rows: %v, and the Stirling triangles recorded %v", size, got, want)
					}
				}
			})
		}
	}
}

// wordsCounts reads the counts of the program words that computer-organization/stirling-triangles records:
// instructions, data reads, data writes and stack.
func wordsCounts(t *testing.T, root string) map[string][4]int {
	t.Helper()
	data, err := os.ReadFile(filepath.Join(root, filepath.FromSlash(stirlingFolder), "tests", "expected", "counts.txt"))
	if err != nil {
		t.Fatal(err)
	}
	out := map[string][4]int{}
	for line := range strings.Lines(string(data)) {
		f := strings.Fields(line)
		if len(f) < 6 || !strings.HasPrefix(f[0], "words-") {
			continue
		}
		var v [4]int
		for i := range v {
			if v[i], err = strconv.Atoi(f[2+i]); err != nil {
				t.Fatal(err)
			}
		}
		out[f[0]+" "+f[1]] = v
	}
	return out
}

// The instructions of each kind of call, counted in the listings by hand in the concept note, add up to what
// the traces say: a call with k = n, one with k = 0 and one that calls again; or, for the factorial, the last
// call and the others.
func TestCountByHand(t *testing.T) {
	needTools(t)
	root, err := Root()
	if err != nil {
		t.Fatal(err)
	}
	for _, rows := range []int{3, 7, 11} {
		equal := 1<<rows - 1                              // calls with k = n, over the whole triangle
		zero := 1<<rows - 1 - rows                        // calls with k = 0
		again := 1<<(rows+1) - 2 - rows - rows*(rows+1)/2 // calls with 0 < k < n
		c, _ := Find("stirling-second")
		results, err := c.Run(root, t.TempDir(), rows)
		if err != nil {
			t.Fatal(err)
		}
		hand, compiled := results[0], results[1]
		if want := 3*equal + 4*zero + 23*again; hand.Routine.Run != want {
			t.Errorf("%d rows by hand: %d instructions, want %d", rows, hand.Routine.Run, want)
		}
		if want := 19*equal + 20*zero + 32*again; compiled.Routine.Run != want {
			t.Errorf("%d rows compiled: %d instructions, want %d", rows, compiled.Routine.Run, want)
		}
		if hand.Routine.Loads != 4*again || compiled.Routine.Loads != 5*(equal+zero+again) {
			t.Errorf("%d rows: %d and %d loads", rows, hand.Routine.Loads, compiled.Routine.Loads)
		}
	}
	const last = 12
	c, _ := Find("factorial")
	results, err := c.Run(root, t.TempDir(), last)
	if err != nil {
		t.Fatal(err)
	}
	ends, again := last+1, last*(last-1)/2
	if want := 4*ends + 13*again; results[1].Routine.Run != want {
		t.Errorf("%s: %d instructions, want %d", results[1].Version, results[1].Routine.Run, want)
	}
	if want := 15*ends + 19*again; results[2].Routine.Run != want {
		t.Errorf("%s: %d instructions, want %d", results[2].Version, results[2].Routine.Run, want)
	}
}
