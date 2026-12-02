package chord

import (
	"maps"
	"slices"
)

// Node is one member of the ring. It knows a few others by their identifiers, and reaches them only through
// the network.
type Node struct {
	ID   ID
	Name string

	net *Network

	// The nodes that follow, the nearest first. The first one is what a lookup needs to be right; the others
	// take its place when it fails. A node that knows nobody has only itself here.
	successors []ID
	// The node before, or none while it is not known.
	predecessor *ID
	// fingers[i] is the first node at ID + 2^i or after it. They only make lookups fast: a wrong finger
	// costs steps and not answers.
	fingers []ID

	own    map[string]string // the keys between the predecessor and this node
	change int               // counts the changes of own
	copies map[ID]*copySet   // the keys of nodes before this one, by owner
}

// copySet is what a node keeps for another one.
type copySet struct {
	keys   map[string]string
	change int // of the owner when the copy was made
	round  int // in which the owner last showed that it needs it
}

// Successor is the next node that this one knows.
func (n *Node) Successor() ID { return n.successors[0] }

// Successors are the next nodes that this one knows, the nearest first.
func (n *Node) Successors() []ID { return slices.Clone(n.successors) }

// Predecessor is the node before this one, if it is known.
func (n *Node) Predecessor() (ID, bool) {
	if n.predecessor == nil {
		return 0, false
	}
	return *n.predecessor, true
}

// Fingers is the finger table: entry i is for the place ID + 2^i.
func (n *Node) Fingers() []ID { return slices.Clone(n.fingers) }

// Keys are the keys that the node owns, sorted.
func (n *Node) Keys() []string { return slices.Sorted(maps.Keys(n.own)) }

// Copies is the number of keys that the node keeps for others.
func (n *Node) Copies() int {
	total := 0
	for _, c := range n.copies {
		total += len(c.keys)
	}
	return total
}

func (n *Node) alone() bool { return n.successors[0] == n.ID }

// owns tells whether the node takes an identifier for its own.
func (n *Node) owns(id ID) bool {
	if n.predecessor == nil {
		return n.alone() || id == n.ID
	}
	return n.net.Within(id, *n.predecessor, n.ID)
}

// step is what a node says to whoever looks for the owner of id: either the owner, or a node that is nearer.
// dead are the nodes that the one who asks found gone.
//
//   - The identifier is its own: the answer is the node itself.
//   - It is between the node and its successor: the successor owns it, or a node that joined between them and
//     that only the successor knows.
//   - Otherwise, the answer is the node that it knows nearest to the identifier, and before it.
func (n *Node) step(id ID, dead map[ID]bool) (next ID, found bool) {
	if n.owns(id) {
		return n.ID, true
	}
	successor, ok := n.firstSuccessor(dead)
	if !ok {
		return n.ID, true // as far as it knows, there is nobody else
	}
	if n.net.Within(id, n.ID, successor) {
		return successor, true
	}
	best := successor
	for _, known := range [][]ID{n.fingers, n.successors} {
		for _, k := range known {
			if !dead[k] && n.net.Between(k, n.ID, id) && n.net.Distance(n.ID, k) > n.net.Distance(n.ID, best) {
				best = k
			}
		}
	}
	return best, false
}

func (n *Node) firstSuccessor(dead map[ID]bool) (ID, bool) {
	for _, s := range n.successors {
		if s != n.ID && !dead[s] {
			return s, true
		}
	}
	return 0, false
}

// notify tells the node that candidate may be the one before it. If it is nearer than the one that the node
// knew, it takes that place and gets the keys up to it. The answer is the predecessor of before.
func (n *Node) notify(candidate *Node) *ID {
	old := n.predecessor
	if candidate.ID == n.ID || old != nil && candidate.ID == *old {
		return old
	}
	if old != nil && !n.net.Between(candidate.ID, *old, n.ID) {
		if n.net.ask(n, *old) != nil {
			return old
		}
		old = nil // the nearer one is gone, and this round need not wait for the next to notice
	}
	id := candidate.ID
	n.predecessor = &id
	moved := 0
	for _, k := range n.Keys() {
		if !n.owns(n.net.Hash(k)) {
			candidate.put(k, n.own[k])
			delete(n.own, k)
			moved++
		}
	}
	if moved > 0 {
		n.change++
		n.net.Moved += moved
	}
	if n.promote() {
		n.replicate()
	}
	return old
}

// put stores a key that the node owns.
func (n *Node) put(key, value string) {
	if old, ok := n.own[key]; !ok || old != value {
		n.own[key] = value
		n.change++
	}
}

// keepCopy makes the copy of the keys of another node the same as they are now.
func (n *Node) keepCopy(of *Node) {
	c := n.copies[of.ID]
	if c == nil || c.change != of.change {
		c = &copySet{keys: maps.Clone(of.own), change: of.change}
		n.copies[of.ID] = c
	}
	c.round = n.net.round
}

// take adds the copies that another node has to those of this one. Two copies of the same owner become one with the
// keys of both, which the owner replaces in its next round.
func (n *Node) take(copies map[ID]*copySet) {
	for owner, c := range copies {
		if owner == n.ID {
			continue
		}
		both := &copySet{keys: maps.Clone(c.keys), change: c.change, round: c.round}
		if mine := n.copies[owner]; mine != nil && mine.change != c.change {
			maps.Copy(both.keys, mine.keys)
			both.change, both.round = -1, max(mine.round, c.round)
		}
		n.copies[owner] = both
	}
}

// promote takes the copies that are now the node's own, because the node before it is gone, and tells whether there were any.
func (n *Node) promote() bool {
	before := n.change
	for _, owner := range slices.Sorted(maps.Keys(n.copies)) {
		for _, k := range slices.Sorted(maps.Keys(n.copies[owner].keys)) {
			if _, have := n.own[k]; !have && n.owns(n.net.Hash(k)) {
				n.put(k, n.copies[owner].keys[k])
			}
		}
	}
	return n.change != before
}

// lookHere gives the value of a key that the node owns or keeps for another.
func (n *Node) lookHere(key string) (string, bool) {
	if v, ok := n.own[key]; ok {
		return v, true
	}
	for _, owner := range slices.Sorted(maps.Keys(n.copies)) {
		if v, ok := n.copies[owner].keys[key]; ok {
			return v, true
		}
	}
	return "", false
}

// stabilise is one round of maintenance: it checks the neighbours, learns who joined between them, and brings
// the fingers and the copies up to date.
func (n *Node) stabilise() {
	successor := n.checkNeighbours()
	if successor != nil {
		successor.notify(n)
	}
	n.returnKeys()
	n.fixFingers()
	n.returnCopies()
	n.replicate()
}

// checkNeighbours forgets a predecessor that is gone and gives the successor.
func (n *Node) checkNeighbours() *Node {
	if n.predecessor != nil && n.net.ask(n, *n.predecessor) == nil {
		n.predecessor = nil
	}
	return n.refreshSuccessors()
}

// refreshSuccessors finds the nearest successor that is there, also if it joined after the last round, and
// takes its list. It gives nil when the node is alone.
func (n *Node) refreshSuccessors() *Node {
	// When all the successors are gone, a finger still leads into the ring, and so does the predecessor. The walk below goes
	// back from there.
	known := slices.Concat(n.successors, n.fingers)
	if n.predecessor != nil {
		known = append(known, *n.predecessor)
	}
	var next *Node
	asked := map[ID]bool{n.ID: true}
	for i := 0; next == nil && i < len(known); i++ {
		if !asked[known[i]] {
			asked[known[i]] = true
			next = n.net.ask(n, known[i])
		}
	}
	if next == nil {
		n.successors = []ID{n.ID}
		return nil
	}
	for next.predecessor != nil && n.net.Between(*next.predecessor, n.ID, next.ID) {
		nearer := n.net.ask(n, *next.predecessor)
		if nearer == nil {
			break
		}
		next = nearer
	}
	n.follow(next)
	return next
}

// follow makes next the successor, and the successors of next those that come after it.
func (n *Node) follow(next *Node) {
	list := []ID{next.ID}
	for _, s := range next.successors {
		if s == n.ID || len(list) == n.net.opts.Successors {
			break // the list has gone all the way round, or is full
		}
		if s != next.ID {
			list = append(list, s)
		}
	}
	n.successors = list
}

// replace puts another node where one that said goodbye was in the list. With nobody left in it, the node before this
// one is also somebody that comes after it, if one goes far enough.
func (n *Node) replace(gone, by ID) {
	var list []ID
	for _, s := range n.successors {
		if s == gone {
			s = by
		}
		if s != n.ID && !slices.Contains(list, s) {
			list = append(list, s)
		}
	}
	if len(list) == 0 {
		list = []ID{n.ID}
		if n.predecessor != nil {
			list[0] = *n.predecessor
		}
	}
	n.successors = list
}

// fixFingers looks every finger up. Near the node many fingers are the same one, and those need no question.
func (n *Node) fixFingers() {
	fingers := make([]ID, n.net.Bits)
	for i := range fingers {
		start := n.net.Add(n.ID, 1<<i)
		if i > 0 && n.net.Within(start, n.ID, fingers[i-1]) {
			fingers[i] = fingers[i-1]
			continue
		}
		fingers[i] = n.net.find(n, start).Owner
	}
	n.fingers = fingers
}

// replicate gives the next nodes a copy of the keys, or only shows them that the copy is still needed.
func (n *Node) replicate() {
	for i := range min(n.net.opts.Copies-1, len(n.successors)) {
		if n.successors[i] == n.ID {
			return
		}
		next := n.net.ask(n, n.successors[i])
		if next == nil {
			continue
		}
		next.keepCopy(n)
	}
}

// returnKeys gives the keys that the node took while it knew less than now, and that are not its own, to the nodes
// that own them.
func (n *Node) returnKeys() {
	if n.predecessor == nil {
		return
	}
	foreign := map[string]string{}
	for k, v := range n.own {
		if !n.owns(n.net.Hash(k)) {
			foreign[k] = v
		}
	}
	for _, k := range n.offer(foreign) {
		delete(n.own, k)
		n.change++
	}
}

// returnCopies drops the copies whose owner did not ask for them in the last two rounds: it is gone, or other
// nodes came between. Before that, each key is offered to the node that owns it now.
func (n *Node) returnCopies() {
	for _, owner := range slices.Sorted(maps.Keys(n.copies)) {
		if c := n.copies[owner]; n.net.round-c.round >= 2 {
			n.offer(c.keys)
			delete(n.copies, owner)
		}
	}
}

// offer looks for the owner of each key, and gives it the key if it has not got it. The answer is the keys that other
// nodes have now.
func (n *Node) offer(keys map[string]string) (theirs []string) {
	changed := map[ID]bool{}
	for _, k := range slices.Sorted(maps.Keys(keys)) {
		owner := n.net.nodes[n.net.find(n, n.net.Hash(k)).Owner]
		if owner != n {
			theirs = append(theirs, k)
		}
		if _, have := owner.own[k]; !have {
			owner.put(k, keys[k])
			n.net.Moved++
			changed[owner.ID] = true
		}
	}
	for _, id := range slices.Sorted(maps.Keys(changed)) {
		n.net.nodes[id].replicate()
	}
	return theirs
}
