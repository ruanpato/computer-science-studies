// Command chord simulates a distributed hash table of the Chord kind. Run chord help for the commands.
package main

import (
	"os"

	"github.com/ruanpato/computer-science-studies/distributed-systems/chord/internal/cli"
)

func main() {
	info, err := os.Stdout.Stat()
	terminal := err == nil && info.Mode()&os.ModeCharDevice != 0
	os.Exit(cli.Main(os.Args[1:], cli.Env{Stdout: os.Stdout, Stderr: os.Stderr, Getenv: os.Getenv, WriteFile: cli.WriteFile, Color: terminal}))
}
