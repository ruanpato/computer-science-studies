package cfg_test

import (
	"fmt"

	cfg "github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars"
)

func Example() {
	g, err := cfg.Parse("sums", `E -> E "+" x | x`)
	if err != nil {
		panic(err)
	}
	ll, _ := cfg.RemoveLeftRecursion(g)
	fmt.Print(ll.Format())

	word, err := g.Tokenize("x+x")
	if err != nil {
		panic(err)
	}
	fmt.Println(cfg.Accepts(g, word))
	fmt.Print(cfg.NewChart(g, word).Trees()[0].Draw())
	// Output:
	// E  -> x E'
	// E' -> "+" x E'
	//     | ε
	// true
	// E
	// ├── E
	// │   └── x
	// ├── "+"
	// └── x
}

func ExamplePDA() {
	p, err := cfg.ParsePDA(`
start  open
bottom Z
open a Z -> open A
open a A -> open A A
open b A -> shut ε
shut b A -> shut ε`)
	if err != nil {
		panic(err)
	}
	for _, text := range []string{"aabb", "aab"} {
		word, err := p.Tokenize(text)
		if err != nil {
			panic(err)
		}
		fmt.Println(text, p.Run(word, p.Mode, cfg.DefaultLimit).Verdict)
	}
	// Output:
	// aabb accepted
	// aab rejected
}
