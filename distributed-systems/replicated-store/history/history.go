// Package history has what the clients of a store did and what they saw, and checks it. It knows nothing of replicas,
// versions or messages: whatever the store does inside, its clients can only judge it by their own operations.
//
// Each key is a register, which a write sets and a read gives back.
package history

import (
	"fmt"
	"slices"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

// Forever is the end of an operation without an answer.
const Forever simnet.Time = 1 << 62

// Outcome is what a client knows about its operation.
type Outcome int

// The outcomes.
const (
	Unknown Outcome = iota // no answer: a write may have happened, may still happen, or may never happen
	OK
	Failed // it certainly did nothing
)

// Op is an operation of a client. Its effect is somewhere between Start and End.
type Op struct {
	Client     string
	Write      bool
	Key, Value string // the value is empty when a read found nothing
	Start, End simnet.Time
	Outcome    Outcome
	// Final marks a read after the end of the run, in which all the replicas were asked.
	Final bool
}

func (o Op) String() string {
	what, answer := "read "+o.Key, "no answer"
	if o.Write {
		what = "wrote " + o.Key + "=" + o.Value
	} else if o.Outcome == OK {
		what += ": " + Show(o.Value)
	}
	if o.Outcome == OK {
		return fmt.Sprintf("%s %s (%d to %d)", o.Client, what, o.Start, o.End)
	}
	if o.Outcome == Failed {
		answer = "gave up"
	}
	return fmt.Sprintf("%s %s (from %d, %s)", o.Client, what, o.Start, answer)
}

// Show gives a value for a text, where "nothing" stands for no value.
func Show(value string) string {
	if value == "" {
		return "nothing"
	}
	return value
}

// before says whether an operation was over when another one began. When the two happen in the same tick, nobody knows.
func (o Op) before(p Op) bool { return o.End < p.Start }

// Call and Return are what the clients write into the log of the network. Only the operation with the same number of the
// same client belongs to a Return.
type (
	Call struct {
		Number     int
		Write      bool
		Key, Value string
		Final      bool
	}
	Return struct {
		Number  int
		Value   string
		Outcome Outcome
	}
)

// Read takes the operations out of the log of a network, in the order in which they began.
func Read(w *simnet.Network) []Op {
	type id struct {
		client simnet.ID
		number int
	}
	var ops []Op
	at := map[id]int{}
	for _, e := range w.Log {
		switch d := e.Data.(type) {
		case Call:
			at[id{e.Node, d.Number}] = len(ops)
			ops = append(ops, Op{Client: w.Name(e.Node), Write: d.Write, Key: d.Key, Value: d.Value, Start: e.Time, End: Forever, Final: d.Final})
		case Return:
			o := &ops[at[id{e.Node, d.Number}]]
			o.Outcome = d.Outcome
			if d.Outcome != Unknown {
				o.End = e.Time
			}
			if !o.Write {
				o.Value = d.Value
			}
		}
	}
	return ops
}

// Parse reads an operation as in alice:x=soup@3-9, a write, or bob:x?soup@12-15, a read. A read that found nothing has no
// value, and an operation without an answer has no end.
func Parse(text string) (Op, error) {
	what, when, ok := cutLast(text, "@")
	client, what, ok2 := strings.Cut(what, ":")
	mark := strings.IndexAny(what, "=?")
	if !ok || !ok2 || client == "" || mark < 1 {
		return Op{}, fmt.Errorf("%s: an operation is like alice:x=soup@3-9 or bob:x?soup@12-15", text)
	}
	o := Op{Client: client, Write: what[mark] == '=', Key: what[:mark], Value: what[mark+1:], End: Forever}
	if o.Write && o.Value == "" {
		return Op{}, fmt.Errorf("%s: a write needs a value", text)
	}
	start, end, _ := strings.Cut(when, "-")
	var err error
	number := func(s string) simnet.Time {
		n, e := strconv.ParseInt(s, 10, 32)
		if e != nil || n < 0 {
			err = fmt.Errorf("%s: %q is not a time; it is a number from 0", text, s)
		}
		return simnet.Time(n)
	}
	o.Start = number(start)
	if end != "" {
		o.End, o.Outcome = number(end), OK
	}
	if err == nil && o.End < o.Start {
		err = fmt.Errorf("%s: it ends before it starts", text)
	}
	return o, err
}

func cutLast(s, sep string) (string, string, bool) {
	if i := strings.LastIndex(s, sep); i >= 0 {
		return s[:i], s[i+len(sep):], true
	}
	return s, "", false
}

// Keys gives the keys of a history in order.
func Keys(ops []Op) []string {
	var keys []string
	for _, o := range ops {
		if !slices.Contains(keys, o.Key) {
			keys = append(keys, o.Key)
		}
	}
	slices.Sort(keys)
	return keys
}

func filter(ops []Op, keep func(Op) bool) []Op {
	var some []Op
	for _, o := range ops {
		if keep(o) {
			some = append(some, o)
		}
	}
	return some
}
