package chord

import (
	"errors"
	"fmt"
	"hash/fnv"
	"maps"
	"math/rand/v2"
	"slices"
)

// Options are the sizes of a network. A zero value stands for the default.
type Options struct {
	Bits       uint // of the identifiers. Default: 32
	Successors int  // that each node knows. Default: 4
	// Copies is how many nodes have each key: its owner and those that follow it. 1 makes no copy. It is at
	// most Successors + 1. Default: 3
	Copies int
}

func (o Options) withDefaults() (Options, error) {
	if o.Bits == 0 {
		o.Bits = 32
	}
	if o.Successors == 0 {
		o.Successors = 4
	}
	if o.Copies == 0 {
		o.Copies = min(3, o.Successors+1)
	}
	if err := CheckBits(o.Bits); err != nil {
		return o, err
	}
	if o.Successors < 1 || o.Copies < 1 || o.Copies > o.Successors+1 {
		return o, fmt.Errorf("%d successors and %d copies: a node needs 1 successor at least, and a key has from 1 copy to one more than the successors",
			o.Successors, o.Copies)
	}
	return o, nil
}

// Network is the nodes that are there, and all that passes between them.
type Network struct {
	Space
	opts  Options
	nodes map[ID]*Node
	round int
	rng   *rand.Rand

	Messages int // questions from a node to another
	Timeouts int // and how many of them went to a node that was gone
	Moved    int // keys that went from one owner to another
}

// The reasons for a node not to join, or not to be found.
var (
	ErrTaken  = errors.New("the identifier is taken")
	ErrEmpty  = errors.New("the network has no nodes")
	ErrAbsent = errors.New("the node is not in the network")
)

// NewNetwork makes a network without nodes. The seed decides the order in which the nodes do their rounds.
func NewNetwork(opts Options, seed uint64) (*Network, error) {
	opts, err := opts.withDefaults()
	if err != nil {
		return nil, err
	}
	return &Network{Space: Space{opts.Bits}, opts: opts, nodes: map[ID]*Node{}, rng: rand.New(rand.NewPCG(seed, 1))}, nil
}

// Options gives the sizes, with the defaults filled in.
func (w *Network) Options() Options { return w.opts }

// Len is the number of nodes.
func (w *Network) Len() int { return len(w.nodes) }

// IDs are the identifiers of the nodes, in order.
func (w *Network) IDs() []ID { return slices.Sorted(maps.Keys(w.nodes)) }

// Node gives a node that is there, or nil.
func (w *Network) Node(id ID) *Node { return w.nodes[id] }

// Ring gives the list of all the nodes, which no node has.
func (w *Network) Ring() Ring { return Ring{w.Space, w.IDs()} }

// ask is a question from one node to another. It gives nil when the other is gone.
func (w *Network) ask(from *Node, to ID) *Node {
	if from.ID == to {
		return from
	}
	w.Messages++
	n := w.nodes[to]
	if n == nil {
		w.Timeouts++
	}
	return n
}

// Route is the way of a lookup.
type Route struct {
	Owner    ID
	Path     []ID // the nodes that were asked, from the first one, which asks itself, to the owner
	Timeouts int  // nodes on the way that were gone
}

// Hops is the number of nodes that were asked, without the one that looks.
func (r Route) Hops() int { return len(r.Path) - 1 }

// Find looks for the owner of an identifier, from a node.
func (w *Network) Find(from, id ID) (Route, error) {
	n := w.nodes[from]
	if n == nil {
		return Route{}, fmt.Errorf("%w: %d", ErrAbsent, from)
	}
	return w.find(n, id%w.Size()), nil
}

// find is an iterative lookup: the node that looks asks each node on the way itself. A node that is gone is
// remembered, and the last one that answered is asked for another.
func (w *Network) find(from *Node, id ID) Route {
	route := Route{Path: []ID{from.ID}}
	dead := map[ID]bool{}
	at := from
	for {
		next, found := at.step(id, dead)
		n := at
		if next != at.ID {
			n = w.ask(from, next)
		}
		if n == nil {
			route.Timeouts++
			dead[next] = true
			continue
		}
		if next != at.ID && next != from.ID {
			route.Path = append(route.Path, next)
		}
		if !found {
			at = n
			continue
		}
		// This should be the owner. But nodes may have joined before it since the last round, and it knows them.
		for !n.owns(id) && n.predecessor != nil && !dead[*n.predecessor] {
			before := w.ask(from, *n.predecessor)
			if before == nil {
				route.Timeouts++
				dead[*n.predecessor] = true
				break
			}
			n = before
			route.Path = append(route.Path, n.ID)
		}
		route.Owner = n.ID
		return route
	}
}

// Join adds a node with the identifier of its name. via is any node that is there; the first node of a network
// needs none. The keys that are now its own move to it at once; the others learn about it in their next round.
func (w *Network) Join(name string, via ID) (*Node, error) { return w.JoinAt(name, w.Hash(name), via) }

// JoinAt is Join with a chosen identifier.
func (w *Network) JoinAt(name string, id, via ID) (*Node, error) {
	if id >= w.Size() {
		return nil, fmt.Errorf("the identifier %d does not fit on a ring of %d bits", id, w.Bits)
	}
	n := &Node{ID: id, Name: name, net: w, own: map[string]string{}, copies: map[ID]*copySet{}}
	n.successors, n.fingers = []ID{id}, slices.Repeat([]ID{id}, int(w.Bits))
	if len(w.nodes) == 0 {
		w.nodes[id] = n
		return n, nil
	}
	door := w.nodes[via]
	if door == nil {
		return nil, fmt.Errorf("%w: %d", ErrAbsent, via)
	}
	w.Messages++ // to the node that it knows
	successor := w.nodes[w.find(door, id).Owner]
	if successor.ID == id {
		return nil, fmt.Errorf("%w: %d, by %s", ErrTaken, id, successor.Name)
	}
	successor.checkNeighbours() // before the new node can be reached: it may have the place of one that is gone
	w.nodes[id] = n
	w.Messages++
	n.follow(successor)
	first := successor.alone() && successor.predecessor == nil
	n.predecessor = successor.notify(n)
	if first { // two nodes are the neighbours of each other on both sides
		n.predecessor = &successor.ID
		successor.follow(n)
		successor.replicate()
	}
	n.replicate()
	n.fixFingers()
	return n, nil
}

// Leave takes a node away that says goodbye. Its successor gets all that it has, and the nodes before it that have
// it in their lists put its successor there: one after the other passes the word back.
func (w *Network) Leave(id ID) error {
	n := w.nodes[id]
	if n == nil {
		return fmt.Errorf("%w: %d", ErrAbsent, id)
	}
	next := n.checkNeighbours() // also one that has just joined, or the keys would go past it
	if next == nil {
		delete(w.nodes, id) // the last one takes the keys with it
		return nil
	}
	var before *Node
	if n.predecessor != nil {
		before = w.ask(n, *n.predecessor)
	}
	delete(w.nodes, id)
	w.Messages++
	for _, k := range n.Keys() {
		next.put(k, n.own[k])
		w.Moved++
	}
	next.take(n.copies)
	if next.predecessor != nil && *next.predecessor == id {
		next.predecessor = nil
		if before != nil && before != next {
			next.predecessor = &before.ID
		}
	}
	next.replicate()
	next.replace(id, next.ID)
	for before != nil && before != next && slices.Contains(before.successors, id) {
		before.replace(id, next.ID)
		if before.predecessor == nil {
			break
		}
		before = w.ask(before, *before.predecessor)
	}
	return nil
}

// Bootstrap makes a network whose nodes already know all that enough rounds would teach them. It is where the
// experiments start.
func Bootstrap(opts Options, seed uint64, names []string) (*Network, error) {
	w, err := NewNetwork(opts, seed)
	if err != nil {
		return nil, err
	}
	for _, name := range names {
		id := w.Hash(name)
		if other := w.nodes[id]; other != nil {
			return nil, fmt.Errorf("%w: %d, by %s and %s; use more bits or another name", ErrTaken, id, other.Name, name)
		}
		w.nodes[id] = &Node{ID: id, Name: name, net: w, own: map[string]string{}, copies: map[ID]*copySet{}}
	}
	ring := w.Ring()
	for _, id := range ring.IDs {
		n := w.nodes[id]
		n.successors = ring.Next(id, w.opts.Successors)
		if before := ring.Previous(id); before != id {
			n.predecessor = &before
		} else {
			n.successors = []ID{id}
		}
		for i := range w.Bits {
			n.fingers = append(n.fingers, ring.Successor(w.Add(id, 1<<i)))
		}
	}
	for _, id := range ring.IDs {
		w.nodes[id].replicate()
	}
	w.Messages = 0
	return w, nil
}

// Fail takes a node away without a word. Its keys are gone, but for the copies.
func (w *Network) Fail(id ID) error {
	if w.nodes[id] == nil {
		return fmt.Errorf("%w: %d", ErrAbsent, id)
	}
	delete(w.nodes, id)
	return nil
}

// Put stores a value under a key, from a node.
func (w *Network) Put(from ID, key, value string) (Route, error) {
	route, err := w.Find(from, w.Hash(key))
	if err != nil {
		return route, err
	}
	owner := w.nodes[route.Owner]
	owner.put(key, value)
	owner.replicate()
	return route, nil
}

// Get looks for the value of a key, from a node. When the owner has not got it yet, the nodes after it may have
// a copy.
func (w *Network) Get(from ID, key string) (value string, found bool, route Route, err error) {
	route, err = w.Find(from, w.Hash(key))
	if err != nil {
		return "", false, route, err
	}
	owner := w.nodes[route.Owner]
	if value, found = owner.lookHere(key); found {
		return value, true, route, nil
	}
	for i := range min(w.opts.Copies-1, len(owner.successors)) {
		if n := w.ask(w.nodes[from], owner.successors[i]); n != nil {
			if value, found = n.lookHere(key); found {
				return value, true, route, nil
			}
		}
	}
	return "", false, route, nil
}

// Round lets each node do its maintenance once, in an order that the seed decides.
func (w *Network) Round() {
	w.round++
	ids := w.IDs()
	w.rng.Shuffle(len(ids), func(i, j int) { ids[i], ids[j] = ids[j], ids[i] })
	for _, id := range ids {
		w.nodes[id].stabilise()
	}
}

// Settle does rounds until three in a row change nothing, or until limit, and tells how many it took for the
// last change.
func (w *Network) Settle(limit int) (rounds int, settled bool) {
	last, quiet := w.state(), 0
	for i := 1; i <= limit; i++ {
		w.Round()
		now := w.state()
		if now != last {
			last, quiet, rounds = now, 0, i
			continue
		}
		if quiet++; quiet == 3 { // copies that nobody needs are dropped after two
			return rounds, true
		}
	}
	return rounds, false
}

// state is a hash of what all the nodes know.
func (w *Network) state() uint64 {
	h := fnv.New64a()
	for _, id := range w.IDs() {
		n := w.nodes[id]
		p, ok := n.Predecessor()
		fmt.Fprintln(h, id, n.successors, p, ok, n.fingers, len(n.own), n.change, slices.Sorted(maps.Keys(n.copies)), n.Copies())
	}
	return h.Sum64()
}
