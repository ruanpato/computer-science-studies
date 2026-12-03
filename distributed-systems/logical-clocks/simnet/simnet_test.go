package simnet_test

import (
	"fmt"
	"reflect"
	"slices"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/internal/scenario"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

// teller writes down what it gets.
type teller struct {
	*simnet.Node
	heard *[]string
}

func (t teller) Receive(m simnet.Message) {
	*t.heard = append(*t.heard, fmt.Sprintf("%d %s", t.Now(), m.Kind))
}

func pair(o simnet.Options) (w *simnet.Network, heard *[]string) {
	w, heard = simnet.New(o), new([]string)
	for _, name := range []string{"otter", "wombat"} {
		w.Add(name, func(n *simnet.Node) simnet.Process { return teller{n, heard} })
	}
	return w, heard
}

func lines(w *simnet.Network) []string {
	var out []string
	for _, e := range w.Log {
		out = append(out, fmt.Sprintf("%d %s", e.Time, w.String(e)))
	}
	return out
}

// The same seed gives the same run, event by event, and another seed gives another one.
func TestTheSeedDecides(t *testing.T) {
	run := func(seed uint64) []string {
		w := simnet.New(simnet.Options{Seed: seed, MinDelay: 1, MaxDelay: 30, Loss: 0.1})
		for _, name := range scenario.Names {
			w.Add(name, scenario.Chatter(10))
		}
		w.Run(500)
		return lines(w)
	}
	if !reflect.DeepEqual(run(7), run(7)) {
		t.Error("the same seed gave two runs")
	}
	if reflect.DeepEqual(run(7), run(8)) {
		t.Error("two seeds gave the same run")
	}
}

// A delay is between the limits, both of them possible, and a message may overtake another one.
func TestDelays(t *testing.T) {
	w, _ := pair(simnet.Options{Seed: 1, MinDelay: 3, MaxDelay: 6})
	w.At(0, func() {
		for range 200 {
			w.Node(0).Send(1, "soup", nil)
		}
	})
	w.Run(100)
	seen, last, overtaken := map[simnet.Time]int{}, 0, false
	for _, e := range w.Log {
		if e.Kind == simnet.Receive {
			seen[e.Time]++
			overtaken = overtaken || e.Message.Number < last
			last = e.Message.Number
		}
	}
	if len(seen) != 4 || seen[3] == 0 || seen[6] == 0 || !overtaken {
		t.Errorf("arrivals by time: %v, overtaken: %v", seen, overtaken)
	}
}

// What has the same time happens in the order in which it was asked for.
func TestTies(t *testing.T) {
	w, _ := pair(simnet.Options{})
	var got []int
	for i := range 50 {
		w.At(5, func() { got = append(got, i) })
	}
	w.Run(4)
	if len(got) != 0 {
		t.Error("something happened too early")
	}
	if more := w.Run(5); !slices.IsSorted(got) || len(got) != 50 || more {
		t.Errorf("%v, more to come: %v", got, more)
	}
}

// A crash takes the memory and the timers of a process, and not what its boot function keeps. A message to a process
// that is down is lost, and one that is on its way when the process starts again arrives.
func TestCrash(t *testing.T) {
	w, heard := simnet.New(simnet.Options{MinDelay: 10}), new([]string)
	w.Add("otter", func(n *simnet.Node) simnet.Process { return teller{n, heard} })
	disk := 0
	w.Add("wombat", func(n *simnet.Node) simnet.Process {
		disk++
		life := disk
		n.After(25, func() { *heard = append(*heard, fmt.Sprintf("%d timer of life %d", n.Now(), life)) })
		return teller{n, heard}
	})
	for _, at := range []simnet.Time{0, 12, 18} {
		w.At(at, func() { w.Node(0).Send(1, fmt.Sprintf("sent at %d", at), nil) })
	}
	w.At(20, func() { w.Crash(1) })
	w.At(20, func() { w.Crash(1) }) // nothing more happens to it
	w.At(25, func() { w.Restart(1) })
	w.At(26, func() { w.Restart(1) })
	w.Run(100)
	want := []string{"10 sent at 0", "28 sent at 18", "50 timer of life 2"}
	if !slices.Equal(*heard, want) {
		t.Errorf("got  %q\nwant %q", *heard, want)
	}
	log := strings.Join(lines(w), "\n")
	if !strings.Contains(log, "22 sent at 12 from otter to wombat is lost: wombat is down") || strings.Count(log, "crashes") != 1 || strings.Count(log, "starts again") != 1 {
		t.Error(log)
	}
}

// A timer that is stopped does nothing, and neither does a nil one.
func TestStop(t *testing.T) {
	w, _ := pair(simnet.Options{})
	w.At(0, func() {
		timer := w.Node(0).After(5, func() { t.Error("it ran") })
		w.Node(0).After(5, func() { timer.Stop() }) // in the same tick, and too late for an earlier one
		timer.Stop()
		(*simnet.Timer)(nil).Stop()
	})
	w.Run(10)
}

// A split stops what is sent during it and what would arrive during it, and lets pass what is in one group.
func TestSplit(t *testing.T) {
	w, heard := pair(simnet.Options{MinDelay: 10})
	for _, at := range []simnet.Time{0, 15, 25, 55} {
		w.At(at, func() { w.Node(0).Send(1, fmt.Sprintf("sent at %d", at), nil) })
	}
	w.At(20, func() { w.Split([]simnet.ID{0}) }) // the wombat is in no group, and so on its own
	w.At(32, func() { w.Split([]simnet.ID{1, 0}) })
	w.At(50, w.Heal)
	w.Run(100)
	if want := []string{"10 sent at 0", "65 sent at 55"}; !slices.Equal(*heard, want) {
		t.Errorf("got %q, want %q", *heard, want)
	}
	if log := strings.Join(lines(w), "\n"); strings.Count(log, "the network is split") != 2 {
		t.Error(log)
	}
}

// About as many messages get lost as Loss says, and a script may lose one or give it a delay.
func TestLoss(t *testing.T) {
	w, _ := pair(simnet.Options{Seed: 3, Loss: 0.2, Route: func(m simnet.Message, delay simnet.Time) (simnet.Time, bool) {
		return 7, m.Number != 1
	}})
	w.At(0, func() {
		for range 5000 {
			w.Node(0).Send(1, "soup", nil)
		}
	})
	w.Run(100)
	lost := 0
	for _, e := range w.Log {
		if e.Kind == simnet.Drop {
			lost++
		} else if e.Kind == simnet.Receive && (e.Time != 7 || e.Message.Number == 1) {
			t.Fatal(w.String(e), e.Time, e.Message.Number)
		}
	}
	if lost < 900 || lost > 1100 {
		t.Errorf("%d of 5000 messages were lost", lost)
	}
}

// Processes that are in no group of a split do not reach each other either.
func TestAlone(t *testing.T) {
	w, _ := pair(simnet.Options{})
	w.Split()
	if w.Reachable(0, 1) || !w.Reachable(1, 1) {
		t.Error("the two should be alone")
	}
}
