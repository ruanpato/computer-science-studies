// Package clock has the logical clocks of Lamport and the vector clocks, which give each event of a distributed run a
// value without a clock on the wall, and the happened-before relation that they are about. The relation is worked out
// from the log alone, without any clock, so that the clocks can be checked against it.
package clock

import "github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"

// Relation is how two events lie to each other.
type Relation int

// The relations. Two different events are Before, After or Concurrent.
const (
	Same Relation = iota
	Before
	After
	Concurrent
)

func (r Relation) String() string {
	return [...]string{"the same", "before", "after", "concurrent"}[r]
}

// Lamport is the value of a Lamport clock: one number.
type Lamport int

// Tick gives the value of the next event of a process.
func (l Lamport) Tick() Lamport { return l + 1 }

// Merge gives the value of the receipt of a message that carries the value sent.
func (l Lamport) Merge(sent Lamport) Lamport { return max(l, sent) + 1 }

// Vector is the value of a vector clock: for each process, how many of its events have had an influence so far.
type Vector []int

// Tick gives the value of the next event of process p.
func (v Vector) Tick(p int) Vector {
	next := append(Vector(nil), v...)
	next[p]++
	return next
}

// Merge gives the value of the receipt, by process p, of a message that carries the value sent.
func (v Vector) Merge(p int, sent Vector) Vector {
	next := v.Tick(p)
	for i := range next {
		next[i] = max(next[i], sent[i])
	}
	return next
}

// Compare tells how the event of v lies to the event of u. One is before the other when no entry of it is larger and
// one is smaller.
func (v Vector) Compare(u Vector) Relation {
	less, more := false, false
	for i := range v {
		less = less || v[i] < u[i]
		more = more || v[i] > u[i]
	}
	switch {
	case less && more:
		return Concurrent
	case less:
		return Before
	case more:
		return After
	}
	return Same
}

// Stamp has the values of both clocks at an event.
type Stamp struct {
	Lamport Lamport
	Vector  Vector
}

// Clocks keeps both clocks of every process. Each process has only its own, and what comes with its messages.
type Clocks struct {
	// Forgetful processes lose their clocks in a crash. The others have them on the disk, which a clock needs to be
	// right after a crash.
	Forgetful bool

	now []Stamp
}

// New makes the clocks of n processes, all at zero.
func New(n int) *Clocks {
	c := &Clocks{now: make([]Stamp, n)}
	for p := range c.now {
		c.now[p].Vector = make(Vector, n)
	}
	return c
}

// Stamp moves the clocks of the process of an event and gives their values, for simnet.Options.Stamp.
func (c *Clocks) Stamp(e simnet.Event) any {
	p := int(e.Node)
	if e.Kind == simnet.Restart && c.Forgetful {
		c.now[p] = Stamp{Vector: make(Vector, len(c.now))}
	}
	now := c.now[p]
	if sent, ok := e.Message.Stamp.(Stamp); ok && e.Kind == simnet.Receive {
		c.now[p] = Stamp{now.Lamport.Merge(sent.Lamport), now.Vector.Merge(p, sent.Vector)}
	} else {
		c.now[p] = Stamp{now.Lamport.Tick(), now.Vector.Tick(p)}
	}
	return c.now[p]
}
