// Command sat solves formulas and turns instances of NP-complete problems into each other. Run sat help for the
// commands.
package main

import (
	"os"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/sat-and-reductions/internal/cli"
)

func main() {
	info, err := os.Stdout.Stat()
	color := err == nil && info.Mode()&os.ModeCharDevice != 0
	os.Exit(cli.Main(os.Args[1:], cli.Env{Stdin: os.Stdin, Stdout: os.Stdout, Stderr: os.Stderr, Color: color}))
}
