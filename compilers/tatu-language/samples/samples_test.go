package samples

import (
	"bufio"
	"fmt"
	"math/big"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func sample(t *testing.T, name string) Sample {
	t.Helper()
	s, ok := Find(name)
	if !ok {
		t.Fatalf("no sample %s", name)
	}
	return s
}

// Each sample has a first comment that says what it is, and an expected text.
func TestAll(t *testing.T) {
	var names []string
	for _, s := range All() {
		names = append(names, s.Name)
		if !strings.HasPrefix(s.Source, "// ") || len(s.About) < 20 || strings.HasPrefix(s.About, "/") {
			t.Errorf("%s starts with %q", s.Name, s.About)
		}
		if s.Expected == "" || !strings.HasSuffix(s.Expected, "\n") {
			t.Errorf("%s has the expected text %q", s.Name, s.Expected)
		}
	}
	if got := strings.Join(names, " "); got != "factorial fibonacci gcd stirling-first stirling-second" {
		t.Errorf("the samples are %s", got)
	}
	for _, name := range []string{"gcd", "gcd.tatu", "samples/gcd.tatu"} {
		if s, ok := Find(name); !ok || s.Name != "gcd" {
			t.Errorf("Find(%q) found %v %q", name, ok, s.Name)
		}
	}
}

// The expected texts are what the definitions give, computed here with the integers of math/big and not
// by a compiled program.
func TestExpectedFactorial(t *testing.T) {
	var want strings.Builder
	for n := int64(0); n <= 12; n++ {
		fmt.Fprintln(&want, new(big.Int).MulRange(1, n))
	}
	if got := sample(t, "factorial").Expected; got != want.String() {
		t.Errorf("got\n%swant\n%s", got, want.String())
	}
}

func TestExpectedFibonacci(t *testing.T) {
	// fib(n) is an entry of the matrix [[1 1] [1 0]] to the power n.
	fib := func(n int) int {
		a, b, c, d := 1, 0, 0, 1
		for range n {
			a, b, c, d = a+b, a, c+d, c
		}
		return b
	}
	var want strings.Builder
	for n := 0; n <= 15; n++ {
		fmt.Fprintln(&want, n, fib(n), 2*fib(n+1)-1) // the calls of the plain recursion
	}
	fmt.Fprintln(&want, 40, fib(40))
	if got := sample(t, "fibonacci").Expected; got != want.String() {
		t.Errorf("got\n%swant\n%s", got, want.String())
	}
}

func TestExpectedGCD(t *testing.T) {
	var want strings.Builder
	for _, p := range [][2]int64{{48, 36}, {1071, 462}, {610, 377}, {1000, 1}, {252, 252}} {
		side := new(big.Int).GCD(nil, nil, big.NewInt(p[0]), big.NewInt(p[1])).Int64()
		calls := 1
		for a, b := p[0], p[1]; b != 0; a, b = b, a%b {
			calls++
		}
		fmt.Fprintln(&want, p[0], p[1], side, p[0]/side*(p[1]/side), calls)
	}
	fmt.Fprintln(&want, 12) // Euler's totient of 36: 36 (1 - 1/2) (1 - 1/3)
	if got := sample(t, "gcd").Expected; got != want.String() {
		t.Errorf("got\n%swant\n%s", got, want.String())
	}
}

// The rows of the first kind are the coefficients of x (x + 1) ... (x + n - 1), and the numbers of the
// second kind are an alternating sum divided by k!; neither uses the recurrence of the samples.
func TestExpectedStirling(t *testing.T) {
	var first, second strings.Builder
	row := []*big.Int{big.NewInt(1)} // the coefficients of the product so far, from x^0
	for n := int64(1); n <= 8; n++ {
		next := make([]*big.Int, len(row)+1)
		for i := range next {
			next[i] = new(big.Int)
		}
		for i, c := range row {
			next[i].Add(next[i], new(big.Int).Mul(c, big.NewInt(n-1)))
			next[i+1].Add(next[i+1], c)
		}
		row = next
		for k := int64(1); k <= n; k++ {
			fmt.Fprintln(&first, row[k])
			sum := new(big.Int)
			for j := int64(0); j <= k; j++ {
				term := new(big.Int).Exp(big.NewInt(k-j), big.NewInt(n), nil)
				term.Mul(term, new(big.Int).Binomial(k, j))
				if j%2 == 1 {
					term.Neg(term)
				}
				sum.Add(sum, term)
			}
			fmt.Fprintln(&second, sum.Quo(sum, new(big.Int).MulRange(1, k)))
		}
	}
	if got := sample(t, "stirling-first").Expected; got != first.String() {
		t.Errorf("first kind: got\n%swant\n%s", got, first.String())
	}
	if got := sample(t, "stirling-second").Expected; got != second.String() {
		t.Errorf("second kind: got\n%swant\n%s", got, second.String())
	}
}

// What the samples print is what the programs written by hand were recorded printing.
func TestSameAsWords(t *testing.T) {
	folder := filepath.Join("..", "..", "..", "computer-organization", "stirling-triangles", "tests", "expected")
	for name, file := range map[string]string{"stirling-first": "words.first.txt", "stirling-second": "words.second.txt"} {
		data, err := os.ReadFile(filepath.Join(folder, file))
		if err != nil {
			t.Fatal(err)
		}
		if string(data) != sample(t, name).Expected {
			t.Errorf("samples/expected/%s.txt is not %s", name, file)
		}
	}
}

// No line of a sample is longer than the 120 columns of the other files of the work.
func TestLineLength(t *testing.T) {
	for _, s := range All() {
		lines := bufio.NewScanner(strings.NewReader(s.Source))
		for n := 1; lines.Scan(); n++ {
			if len(lines.Text()) > 120 {
				t.Errorf("%s.tatu:%d has %d columns", s.Name, n, len(lines.Text()))
			}
		}
	}
}
