// Command tatuc is the back end of the Tatu compiler: it turns a program into three-address code,
// optimises it, allocates registers and writes RISC-V assembly, and runs the result in RARS. Run
// tatuc help for the commands.
package main

import (
	"os"

	"github.com/ruanpato/computer-science-studies/compilers/back-end/internal/cli"
)

func main() {
	env := cli.Env{Stdout: os.Stdout, Stderr: os.Stderr, Color: isTerminal(os.Stdout)}
	os.Exit(cli.Main(os.Args[1:], env))
}

func isTerminal(f *os.File) bool {
	info, err := f.Stat()
	return err == nil && info.Mode()&os.ModeCharDevice != 0
}
