// Command clocks simulates processes that only talk by messages, with logical clocks and elections. Run clocks help for
// the commands.
package main

import (
	"os"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/internal/cli"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/term"
)

func main() { os.Exit(cli.App.Main(os.Args[1:], term.System())) }
