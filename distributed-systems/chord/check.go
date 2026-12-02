package chord

import (
	"fmt"
	"maps"
	"slices"
)

// Check compares what every node knows with the list of all the nodes, and gives one line for each thing that is
// wrong. Right after nodes joined or left there are some; after enough rounds there must be none.
func (w *Network) Check() []string {
	if len(w.nodes) == 0 {
		return nil
	}
	ring := w.Ring()
	var wrong []string
	say := func(format string, args ...any) { wrong = append(wrong, fmt.Sprintf(format, args...)) }
	for _, id := range ring.IDs {
		n := w.nodes[id]
		next := ring.Next(id, w.opts.Successors)
		if len(next) == 0 {
			next = []ID{id}
		}
		if !slices.Equal(n.successors, next) {
			say("node %d has the successors %v, and they are %v", id, n.successors, next)
		}
		before := ring.Previous(id)
		if p, ok := n.Predecessor(); ok != (before != id) || ok && p != before {
			say("node %d has the predecessor %d (%v), and it is %d", id, p, ok, before)
		}
		for i, f := range n.fingers {
			if want := ring.Successor(w.Add(id, 1<<i)); f != want {
				say("finger %d of node %d is %d, and should be %d", i, id, f, want)
			}
		}
		for _, k := range n.Keys() {
			if owner := ring.Successor(w.Hash(k)); owner != id {
				say("node %d owns the key %q, which belongs to node %d", id, k, owner)
			}
		}
		// Each of the nodes after it has a copy of all its keys, and nobody else has one.
		holders := ring.Next(id, w.opts.Copies-1)
		for _, other := range ring.IDs {
			c := w.nodes[other].copies[id]
			switch holds := slices.Contains(holders, other); {
			case holds && c == nil:
				say("node %d has no copy of node %d", other, id)
			case holds && !maps.Equal(c.keys, n.own):
				say("the copy of node %d at node %d has %d keys, and they are %d", id, other, len(c.keys), len(n.own))
			case !holds && c != nil:
				say("node %d keeps a copy of node %d, and should not", other, id)
			}
		}
	}
	return wrong
}
