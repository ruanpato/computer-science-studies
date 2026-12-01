// Command slr builds the LR(0) automaton and the SLR(1) table of a grammar, reports its conflicts, and
// parses inputs into syntax trees: with the lexer of Tatu, the parser of the compiler's front end. Run
// slr help for the commands.
package main

import (
	"os"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/internal/cli"
)

func main() {
	env := cli.Env{Stdout: os.Stdout, Stderr: os.Stderr, Color: isTerminal(os.Stdout)}
	os.Exit(cli.Main(os.Args[1:], env))
}

func isTerminal(f *os.File) bool {
	info, err := f.Stat()
	return err == nil && info.Mode()&os.ModeCharDevice != 0
}
