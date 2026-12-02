// Command pubsub is an MQTT 3.1.1 broker, with simulated sensors, an edge node, a dashboard and a benchmark.
// Run pubsub help for the commands.
package main

import (
	"context"
	"os"
	"os/signal"
	"syscall"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/internal/cli"
)

func main() {
	if os.Getenv("PUBSUB_CHILD") != "" {
		signal.Ignore(os.Interrupt) // Ctrl+C reaches every process, and pubsub up stops its own in order
	}
	ctx, stop := signal.NotifyContext(context.Background(), interrupts()...)
	defer stop()
	terminal := isTerminal(os.Stdout)
	env := cli.Env{Stdin: os.Stdin, Stdout: os.Stdout, Stderr: os.Stderr, Getenv: os.Getenv, Color: terminal, Terminal: terminal}
	os.Exit(cli.Main(ctx, os.Args[1:], env))
}

func isTerminal(f *os.File) bool {
	info, err := f.Stat()
	return err == nil && info.Mode()&os.ModeCharDevice != 0
}

// interrupts are the signals that stop the command.
func interrupts() []os.Signal {
	if os.Getenv("PUBSUB_CHILD") != "" {
		return []os.Signal{syscall.SIGTERM}
	}
	return []os.Signal{os.Interrupt, syscall.SIGTERM}
}
