package chord

import "slices"

// Ring is the list of all the nodes, in order. No node of a distributed hash table has it: it answers by brute
// force what the nodes have to find out by asking one another, and the tests compare the two. It is also all
// that consistent hashing needs when the list is known, and the load experiments use it for that.
type Ring struct {
	Space
	IDs []ID // in increasing order
}

// NewRing sorts the identifiers.
func NewRing(s Space, ids []ID) Ring {
	ids = slices.Clone(ids)
	slices.Sort(ids)
	return Ring{s, slices.Compact(ids)}
}

// Successor gives the first node at id or after it: the owner of the keys there. The ring must not be empty.
func (r Ring) Successor(id ID) ID { return r.IDs[r.index(id)] }

// index is the place of the successor in the list; after the last node comes the first.
func (r Ring) index(id ID) int {
	i, _ := slices.BinarySearch(r.IDs, id)
	return i % len(r.IDs)
}

// Next gives the n nodes that follow node id, or all the others when there are fewer.
func (r Ring) Next(id ID, n int) []ID {
	i := r.index(id)
	var out []ID
	for k := 1; k <= n && k < len(r.IDs); k++ {
		out = append(out, r.IDs[(i+k)%len(r.IDs)])
	}
	return out
}

// Previous gives the node before node id, which is id itself when it is alone.
func (r Ring) Previous(id ID) ID {
	n := len(r.IDs)
	return r.IDs[(r.index(id)+n-1)%n]
}
