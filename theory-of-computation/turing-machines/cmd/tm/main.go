// Command tm runs Turing machines, shows their steps, and encodes them for a universal machine. Run tm help for
// the commands.
package main

import (
	"os"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines/internal/cli"
)

func main() {
	terminal := isTerminal(os.Stdout)
	env := cli.Env{Stdout: os.Stdout, Stderr: os.Stderr, Color: terminal, Terminal: terminal}
	os.Exit(cli.Main(os.Args[1:], env))
}

func isTerminal(f *os.File) bool {
	info, err := f.Stat()
	return err == nil && info.Mode()&os.ModeCharDevice != 0
}
