package election

import (
	"fmt"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

// Count plays one election among n processes, of which the highest is down, and one notices it. There are no heartbeats,
// so that all the messages are those of the election.
func Count(o simnet.Options, algorithm Algorithm, n int, notices simnet.ID) Verdict {
	w := simnet.New(o)
	c := Config{Algorithm: algorithm, Limit: max(o.MaxDelay, o.MinDelay, 1)}
	members := make([]Member, n)
	for i := range n {
		w.Add(fmt.Sprintf("p%d", i+1), func(node *simnet.Node) simnet.Process {
			members[i] = New(node, c, nil) // and no Call: nobody does anything yet
			return members[i]
		})
	}
	w.At(0, func() { w.Crash(simnet.ID(n - 1)) })
	w.At(0, func() { members[notices].Call() })
	for w.Run(w.Now() + 1000) {
	}
	return Judge(w, c.Limit)
}

// Total is the number of messages of a run.
func Total(v Verdict) int {
	sum := 0
	for _, count := range v.Messages {
		sum += count
	}
	return sum
}
