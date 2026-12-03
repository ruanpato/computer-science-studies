// Package simnet simulates processes that only talk by messages. Time is a number that the simulation moves from one
// event to the next, the delay of each message comes from a seed, and nothing runs at the same time as anything else, so
// the same seed and the same program give the same run, event by event.
//
// A process may crash, which takes its memory and its timers away, and start again. Messages may get lost, and a
// partition keeps groups of processes apart. The log has all that happened, and no process can read it.
package simnet

import (
	"container/heap"
	"fmt"
	"math/rand/v2"
)

// Time is a moment or a duration of the simulation, in ticks.
type Time int64

// ID is the number of a process, from 0.
type ID int

// Message is what a process sends to another one.
type Message struct {
	Number   int // from 1, in the order of sending
	From, To ID
	Kind     string
	Body     any
	Sent     Time
	// Stamp is the stamp of the event that sent the message, or nil when the network has no Options.Stamp.
	Stamp any
}

// Process is the program that a node runs.
type Process interface {
	Receive(m Message)
}

// Kind is what happened.
type Kind int

// The kinds of events. The process itself notices the first four. The others happen to it, or to a message.
const (
	Local   Kind = iota // a process did something on its own
	Send                // a process sent a message
	Receive             // a process received a message
	Restart             // a process is up again, with an empty memory
	Crash               // a process stopped without a word
	Drop                // a message did not arrive; Text says why
	Split               // the network fell apart; Text has the groups
	Heal                // the network is whole again
)

// Noticed says whether the process itself knows about an event of this kind.
func (k Kind) Noticed() bool { return k <= Restart }

// Event is an entry of the log.
type Event struct {
	Time    Time
	Kind    Kind
	Node    ID // the process that it happened to; -1 for Split and Heal
	Text    string
	Data    any     // what the process gave to Do
	Message Message // for Send, Receive and Drop
	Stamp   any     // what Options.Stamp gave
}

// Options describes a network.
type Options struct {
	Seed uint64
	// MinDelay and MaxDelay are the limits of the delay of a message, both possible. The least is 1.
	MinDelay, MaxDelay Time
	// Loss is the probability that a message gets lost.
	Loss float64
	// Route, if it is there, may change the delay of a message or lose it, for a run that follows a script. It gets the
	// delay that the seed gave.
	Route func(m Message, delay Time) (Time, bool)
	// Stamp, if it is there, gives a stamp to each event that a process notices. The event of a Receive has the message,
	// with the stamp of its Send. This is the place for clocks: they see what the process sees, and nothing else.
	Stamp func(e Event) any
}

// Network is the simulation.
type Network struct {
	Log []Event

	o       Options
	now     Time
	nodes   []*Node
	queue   queue
	order   int
	sent    int
	random  *rand.Rand
	group   []int // of each node, or nil when the network is whole
	started bool
}

// New makes a network without processes.
func New(o Options) *Network {
	o.MinDelay = max(o.MinDelay, 1)
	o.MaxDelay = max(o.MaxDelay, o.MinDelay)
	return &Network{o: o, random: rand.New(rand.NewPCG(o.Seed, 0))}
}

// Node is a process and its place in the network.
type Node struct {
	id      ID
	name    string
	net     *Network
	boot    func(*Node) Process
	process Process
	up      bool
	life    int // counts the crashes, so that the timers of an earlier life do nothing
	random  *rand.Rand
}

// Add puts a process into the network. boot makes it, at the start and again after each crash. What boot itself keeps
// outside of the process that it makes is the disk of the process, which survives a crash.
func (w *Network) Add(name string, boot func(*Node) Process) ID {
	if w.started {
		panic("simnet: the network is running already")
	}
	id := ID(len(w.nodes))
	w.nodes = append(w.nodes, &Node{id: id, name: name, net: w, boot: boot, random: rand.New(rand.NewPCG(w.o.Seed, uint64(id)+1))})
	return id
}

// Len is the number of processes.
func (w *Network) Len() int { return len(w.nodes) }

// Node gives a process, for a script that makes it do something.
func (w *Network) Node(id ID) *Node { return w.nodes[id] }

// Name is the name of a process.
func (w *Network) Name(id ID) string { return w.nodes[id].name }

// Names has the names of all the processes.
func (w *Network) Names() []string {
	names := make([]string, len(w.nodes))
	for i, n := range w.nodes {
		names[i] = n.name
	}
	return names
}

// Up says whether a process is running.
func (w *Network) Up(id ID) bool { return w.nodes[id].up }

// Now is the time of the simulation.
func (w *Network) Now() Time { return w.now }

// At does something at a moment: the script of a run crashes processes with it, for example. A moment that is over
// means now.
func (w *Network) At(t Time, do func()) { w.push(max(t, w.now), do) }

// Run moves the time to the given moment, and does all that happens until then and in it. It says whether anything is
// still to come.
func (w *Network) Run(until Time) bool {
	if !w.started {
		w.started = true
		for _, n := range w.nodes {
			n.up = true
			n.process = n.boot(n)
		}
	}
	for len(w.queue) > 0 && w.queue[0].time <= until {
		next := heap.Pop(&w.queue).(item)
		w.now = next.time
		next.do()
	}
	w.now = max(w.now, until)
	return len(w.queue) > 0
}

// Crash stops a process. Messages that it has sent still arrive.
func (w *Network) Crash(id ID) {
	n := w.nodes[id]
	if !n.up {
		return
	}
	n.up, n.process = false, nil
	n.life++
	w.log(Event{Kind: Crash, Node: id})
}

// Restart starts a process that has crashed. A message that was on its way to it all the time arrives.
func (w *Network) Restart(id ID) {
	n := w.nodes[id]
	if n.up || !w.started {
		return
	}
	n.up = true
	w.log(Event{Kind: Restart, Node: id})
	n.process = n.boot(n)
}

// Split takes the network apart: no message passes from one group to another. Processes in no group are alone. A message
// that is on its way between two groups is lost, unless they are together again when it arrives.
func (w *Network) Split(groups ...[]ID) {
	w.group = make([]int, len(w.nodes))
	for i := range w.group {
		w.group[i] = -1 - i
	}
	text := ""
	for g, ids := range groups {
		if g > 0 {
			text += " | "
		}
		for i, id := range ids {
			w.group[id] = g
			if i > 0 {
				text += " "
			}
			text += w.nodes[id].name
		}
	}
	w.log(Event{Kind: Split, Node: -1, Text: text})
}

// Heal puts the network together again.
func (w *Network) Heal() {
	if w.group != nil {
		w.group = nil
		w.log(Event{Kind: Heal, Node: -1})
	}
}

// Reachable says whether a message passes between two processes now.
func (w *Network) Reachable(a, b ID) bool { return w.group == nil || w.group[a] == w.group[b] }

func (w *Network) log(e Event) any {
	e.Time = w.now
	if w.o.Stamp != nil && e.Kind.Noticed() {
		e.Stamp = w.o.Stamp(e)
		if e.Kind == Send {
			e.Message.Stamp = e.Stamp
		}
	}
	w.Log = append(w.Log, e)
	return e.Stamp
}

// ID is the number of the process.
func (n *Node) ID() ID { return n.id }

// Name is the name of the process.
func (n *Node) Name() string { return n.name }

// NameOf is the name of another process. They all know each other.
func (n *Node) NameOf(id ID) string { return n.net.Name(id) }

// Len is the number of processes in the network, which they all know.
func (n *Node) Len() int { return len(n.net.nodes) }

// Now is the time of the simulation. A protocol may take the difference of two of them, like a stopwatch. Comparing the
// times of two processes would be cheating: their clocks would have to agree.
func (n *Node) Now() Time { return n.net.now }

// Rand gives random numbers that no other process uses.
func (n *Node) Rand() *rand.Rand { return n.random }

// Do writes something that the process does on its own into the log. data is for whoever checks the log.
func (n *Node) Do(what string, data any) {
	n.net.log(Event{Kind: Local, Node: n.id, Text: what, Data: data})
}

// Send sends a message. It says nothing about whether the message arrives.
func (n *Node) Send(to ID, kind string, body any) {
	w := n.net
	w.sent++
	m := Message{Number: w.sent, From: n.id, To: to, Kind: kind, Body: body, Sent: w.now}
	m.Stamp = w.log(Event{Kind: Send, Node: n.id, Message: m})

	// The numbers are drawn for each message, whatever happens to it, so that a script does not change the others.
	delay := w.o.MinDelay + Time(w.random.Int64N(int64(w.o.MaxDelay-w.o.MinDelay)+1))
	lost := w.random.Float64() < w.o.Loss
	if w.o.Route != nil {
		var arrives bool
		delay, arrives = w.o.Route(m, delay)
		lost = lost || !arrives
	}
	drop := func(why string) { w.log(Event{Kind: Drop, Node: to, Message: m, Text: why}) }
	if lost {
		drop("lost")
		return
	}
	if !w.Reachable(m.From, to) {
		drop("the network is split")
		return
	}
	w.push(w.now+max(delay, 1), func() {
		receiver := w.nodes[to]
		switch {
		case !w.Reachable(m.From, to):
			drop("the network is split")
		case !receiver.up:
			drop(receiver.name + " is down")
		default:
			w.log(Event{Kind: Receive, Node: to, Message: m})
			receiver.process.Receive(m)
		}
	})
}

// Timer is something that a process will do later.
type Timer struct{ stopped bool }

// Stop makes sure that nothing happens any more. Stopping a nil timer is fine.
func (t *Timer) Stop() {
	if t != nil {
		t.stopped = true
	}
}

// After does something after a while, unless the timer is stopped or the process crashes before.
func (n *Node) After(d Time, do func()) *Timer {
	t, life := &Timer{}, n.life
	n.net.push(n.net.now+max(d, 0), func() {
		if !t.stopped && n.life == life {
			do()
		}
	})
	return t
}

// The queue has what is still to happen, the earliest first, and what has the same time in the order in which it came.
type item struct {
	time  Time
	order int
	do    func()
}

type queue []item

func (q queue) Len() int { return len(q) }
func (q queue) Less(i, j int) bool {
	return q[i].time < q[j].time || q[i].time == q[j].time && q[i].order < q[j].order
}
func (q queue) Swap(i, j int) { q[i], q[j] = q[j], q[i] }
func (q *queue) Push(x any)   { *q = append(*q, x.(item)) }
func (q *queue) Pop() any {
	old := *q
	last := old[len(old)-1]
	*q = old[:len(old)-1]
	return last
}

func (w *Network) push(t Time, do func()) {
	w.order++
	heap.Push(&w.queue, item{t, w.order, do})
}

// String gives a line about the event, with the names of the processes.
func (w *Network) String(e Event) string {
	m := e.Message
	what := func() string {
		if s, ok := m.Body.(fmt.Stringer); ok {
			return m.Kind + " " + s.String()
		}
		return m.Kind
	}
	switch e.Kind {
	case Local:
		return e.Text
	case Send:
		return fmt.Sprintf("sends %s to %s", what(), w.Name(m.To))
	case Receive:
		return fmt.Sprintf("receives %s from %s", what(), w.Name(m.From))
	case Restart:
		return "starts again"
	case Crash:
		return "crashes"
	case Drop:
		return fmt.Sprintf("%s from %s to %s is lost: %s", what(), w.Name(m.From), w.Name(m.To), e.Text)
	case Split:
		return "the network splits: " + e.Text
	case Heal:
		return "the network is whole again"
	}
	return "?"
}
