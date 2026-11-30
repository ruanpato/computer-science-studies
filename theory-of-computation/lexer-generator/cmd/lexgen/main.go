// Command lexgen builds lexical analysers from token specifications, runs them on inputs, and writes
// them out as Go code or JSON. Run lexgen help for the commands.
package main

import (
	"os"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/internal/cli"
)

func main() {
	env := cli.Env{Stdout: os.Stdout, Stderr: os.Stderr, Color: isTerminal(os.Stdout)}
	os.Exit(cli.Main(os.Args[1:], env))
}

func isTerminal(f *os.File) bool {
	info, err := f.Stat()
	return err == nil && info.Mode()&os.ModeCharDevice != 0
}
