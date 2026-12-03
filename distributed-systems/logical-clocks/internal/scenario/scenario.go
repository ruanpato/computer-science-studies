// Package scenario has the processes of the runs that the program shows and the tests check: some chat at random, and some
// only do what a script says.
package scenario

import "github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"

// Names has processes for the random runs. Each begins with a letter of its own.
var Names = []string{"otter", "wombat", "tapir", "badger", "quokka", "marmot", "capybara", "llama"}

var (
	deeds = []string{"takes a nap", "counts the teapots", "sharpens a spoon", "hums", "hides a biscuit", "waters the cactus"}
	mail  = []string{"soup", "a riddle", "a sock", "gossip", "a receipt", "an invitation"}
)

// chatter does something on its own or sends something to somebody, again and again.
type chatter struct {
	*simnet.Node
	pace int64
}

// Chatter makes a process that does something about every pace ticks.
func Chatter(pace simnet.Time) func(*simnet.Node) simnet.Process {
	return func(n *simnet.Node) simnet.Process {
		c := &chatter{n, int64(pace)}
		c.rest()
		return c
	}
}

func (c *chatter) rest() { c.After(simnet.Time(1+c.Rand().Int64N(2*c.pace)), c.act) }

func (c *chatter) act() {
	if r := c.Rand(); c.Len() > 1 && r.IntN(3) > 0 {
		to := simnet.ID(r.IntN(c.Len() - 1))
		if to >= c.ID() {
			to++
		}
		c.Send(to, mail[r.IntN(len(mail))], nil)
	} else {
		c.Do(deeds[r.IntN(len(deeds))], nil)
	}
	c.rest()
}

// Receive does nothing more: that a message came is an event already.
func (c *chatter) Receive(simnet.Message) {}

// Still is a process that only does what a script says.
func Still(*simnet.Node) simnet.Process { return still{} }

type still struct{}

func (still) Receive(simnet.Message) {}

// Trouble adds random crashes and restarts to a network, of any processes and at any moment before end.
func Trouble(w *simnet.Network, random func(n int) int, count int, end simnet.Time) {
	for range count {
		id, at := simnet.ID(random(w.Len())), simnet.Time(random(int(end)))
		w.At(at, func() {
			if w.Up(id) {
				w.Crash(id)
			} else {
				w.Restart(id)
			}
		})
	}
}
