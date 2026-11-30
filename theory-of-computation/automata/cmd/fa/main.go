// Command fa runs, converts, combines and draws finite automata. Run fa help for the commands.
package main

import (
	"os"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata/internal/cli"
)

func main() {
	env := cli.Env{Stdout: os.Stdout, Stderr: os.Stderr, Color: isTerminal(os.Stdout)}
	os.Exit(cli.Main(os.Args[1:], env))
}

func isTerminal(f *os.File) bool {
	info, err := f.Stat()
	return err == nil && info.Mode()&os.ModeCharDevice != 0
}
