// Command replicas simulates a replicated key-value store with failures, and checks what its clients saw. Run replicas
// help for the commands.
package main

import (
	"os"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/term"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/internal/cli"
)

func main() { os.Exit(cli.App.Main(os.Args[1:], term.System())) }
