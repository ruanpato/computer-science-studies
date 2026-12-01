// Command sema runs the semantic analysis of Tatu: it evaluates the translation scheme over the parse
// tree of a program, fills the symbol table, checks the types and prints the annotated syntax tree.
// Run sema help for the commands.
package main

import (
	"os"

	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/internal/cli"
)

func main() {
	env := cli.Env{Stdout: os.Stdout, Stderr: os.Stderr, Color: isTerminal(os.Stdout)}
	os.Exit(cli.Main(os.Args[1:], env))
}

func isTerminal(f *os.File) bool {
	info, err := f.Stat()
	return err == nil && info.Mode()&os.ModeCharDevice != 0
}
