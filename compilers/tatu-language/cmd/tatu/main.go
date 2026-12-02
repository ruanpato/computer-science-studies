// Command tatu compiles and runs programs of Tatu, the language of the compiler of this repository, checks
// its sample programs, and compares them with the same routines written by hand in RISC-V assembly.
package main

import (
	"os"

	"github.com/ruanpato/computer-science-studies/compilers/tatu-language/internal/cli"
)

func main() {
	info, err := os.Stdout.Stat()
	terminal := err == nil && info.Mode()&os.ModeCharDevice != 0
	os.Exit(cli.Main(os.Args[1:], cli.Env{Stdin: os.Stdin, Stdout: os.Stdout, Stderr: os.Stderr, Color: terminal}))
}
