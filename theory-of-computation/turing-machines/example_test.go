package turing_test

import (
	"fmt"

	turing "github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines"
)

func Example() {
	m, err := turing.Parse(`
alphabet 1
start    find
accept   done
find 1 -> find 1 R
find _ -> done 1 S`)
	if err != nil {
		panic(err)
	}
	word, err := m.Word("111")
	if err != nil {
		panic(err)
	}
	r := m.Run(word, turing.DefaultLimit, func(c turing.Config) {
		fmt.Println(m.States[c.State], turing.FormatTape(c.Tapes[0], m.Blank, 0, 3))
	})
	fmt.Println(r.Verdict, r.Steps, r.Output(m))
	// Output:
	// find [1]1 1 _
	// find  1[1]1 _
	// find  1 1[1]_
	// find  1 1 1[_]
	// done  1 1 1[1]
	// accepted 4 1111
}
