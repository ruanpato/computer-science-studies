// Command cfg transforms context-free grammars, decides which words they generate and runs pushdown
// automata. Run cfg help for the commands.
package main

import (
	"os"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars/internal/cli"
)

func main() {
	env := cli.Env{Stdout: os.Stdout, Stderr: os.Stderr, Color: isTerminal(os.Stdout)}
	os.Exit(cli.Main(os.Args[1:], env))
}

func isTerminal(f *os.File) bool {
	info, err := f.Stat()
	return err == nil && info.Mode()&os.ModeCharDevice != 0
}
