package clock

import (
	"cmp"
	"slices"
	"strconv"
	"unicode"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

// Event is an event that a process noticed, with a label such as o2: the second event of the otter.
type Event struct {
	simnet.Event
	Label string
	// Previous is the index of the event of the same process before this one, and Cause that of the sending of the
	// message that this one receives. They are -1 when there is none.
	Previous, Cause int
}

// Stamp gives the values of the clocks at the event.
func (e Event) Stamp() Stamp { return e.Event.Stamp.(Stamp) }

// History is what the processes of a run noticed, in the order of the time of the simulation, which no process knows.
type History struct {
	Names  []string
	Events []Event
	// past has, for each event, the set of those that happened before it.
	past []set
}

// Tag gives a short name of a process: the number at its end, or its first letter.
func Tag(name string) string {
	digits := len(name)
	for digits > 0 && name[digits-1] >= '0' && name[digits-1] <= '9' {
		digits--
	}
	if digits < len(name) {
		return name[digits:]
	}
	for _, r := range name {
		return string(unicode.ToLower(r))
	}
	return "?"
}

// Read takes the history out of the log of a run.
//
// An event happened before another one when it is an earlier one of the same process, or the sending of a message that
// the other one received, or when there is a chain of such steps between the two. Each event comes after its causes in
// the log, so one pass is enough: the past of an event is the past of its direct causes, and these. No clock is looked at.
func Read(names []string, log []simnet.Event) *History {
	h := &History{Names: names}
	last := make([]int, len(names))
	count := make([]int, len(names))
	for p := range last {
		last[p] = -1
	}
	sent := map[int]int{}
	for _, e := range log {
		if !e.Kind.Noticed() {
			continue
		}
		p, i := int(e.Node), len(h.Events)
		count[p]++
		tag := Tag(names[p])
		if tag[0] >= '0' && tag[0] <= '9' {
			tag += "."
		}
		event := Event{Event: e, Label: tag + strconv.Itoa(count[p]), Previous: last[p], Cause: -1}
		last[p] = i
		switch e.Kind {
		case simnet.Send:
			sent[e.Message.Number] = i
		case simnet.Receive:
			event.Cause = sent[e.Message.Number]
		}
		var past set
		for _, cause := range []int{event.Previous, event.Cause} {
			if cause >= 0 {
				past = past.union(h.past[cause]).with(cause)
			}
		}
		h.Events = append(h.Events, event)
		h.past = append(h.past, past)
	}
	return h
}

// Relation tells how event a lies to event b, from the messages and the order of each process.
func (h *History) Relation(a, b int) Relation {
	switch {
	case a == b:
		return Same
	case h.past[b].has(a):
		return Before
	case h.past[a].has(b):
		return After
	}
	return Concurrent
}

// Path gives a shortest chain of causes from event a to event b, both among them, or nothing when there is none.
func (h *History) Path(a, b int) []int {
	if a == b {
		return []int{a}
	}
	next := map[int]int{b: -1}
	for queue := []int{b}; len(queue) > 0; queue = queue[1:] {
		e := h.Events[queue[0]]
		for _, cause := range []int{e.Previous, e.Cause} {
			if cause < 0 {
				continue
			}
			if _, seen := next[cause]; seen {
				continue
			}
			next[cause] = queue[0]
			if cause == a {
				var path []int
				for at := a; at >= 0; at = next[at] {
					path = append(path, at)
				}
				return path
			}
			queue = append(queue, cause)
		}
	}
	return nil
}

// Find gives the index of the event with a label, or -1.
func (h *History) Find(label string) int {
	return slices.IndexFunc(h.Events, func(e Event) bool { return e.Label == label })
}

// Total gives the events in the order of their Lamport values, and of the numbers of the processes where these are
// equal. All the processes can work out the same order, and no event comes before one of its causes.
func (h *History) Total() []int {
	order := make([]int, len(h.Events))
	for i := range order {
		order[i] = i
	}
	slices.SortStableFunc(order, func(a, b int) int {
		x, y := h.Events[a], h.Events[b]
		return cmp.Or(cmp.Compare(x.Stamp().Lamport, y.Stamp().Lamport), cmp.Compare(x.Node, y.Node))
	})
	return order
}

// Report is the result of comparing both clocks with the history, for each pair of events.
type Report struct {
	Pairs, Ordered, Concurrent int
	// LooksOrdered counts the concurrent pairs with different Lamport values, which the numbers alone cannot tell from
	// ordered ones.
	LooksOrdered int
	// WrongLamport has the pairs in which the first happened before the second without having the smaller value, and
	// WrongVector those of which the vectors say something else than the history.
	WrongLamport, WrongVector [][2]int
}

// Check compares the clocks with the history.
func (h *History) Check() Report {
	var r Report
	for b := range h.Events {
		for a := range b {
			r.Pairs++
			x, y := h.Events[a].Stamp(), h.Events[b].Stamp()
			relation := h.Relation(a, b)
			if relation == Concurrent {
				r.Concurrent++
				if x.Lamport != y.Lamport {
					r.LooksOrdered++
				}
			} else {
				r.Ordered++
				if x.Lamport >= y.Lamport {
					r.WrongLamport = append(r.WrongLamport, [2]int{a, b})
				}
			}
			if x.Vector.Compare(y.Vector) != relation {
				r.WrongVector = append(r.WrongVector, [2]int{a, b})
			}
		}
	}
	return r
}

// set is a set of events, one bit for each.
type set []uint64

func (s set) has(i int) bool { return i/64 < len(s) && s[i/64]>>(i%64)&1 == 1 }

func (s set) with(i int) set {
	for len(s) <= i/64 {
		s = append(s, 0)
	}
	s[i/64] |= 1 << (i % 64)
	return s
}

// union gives a new set with the elements of both.
func (s set) union(t set) set {
	if len(s) < len(t) {
		s, t = t, s
	}
	out := slices.Clone(s)
	for i := range t {
		out[i] |= t[i]
	}
	return out
}
