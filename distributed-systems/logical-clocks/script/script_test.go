package script_test

import (
	"fmt"
	"slices"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/script"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

type idle struct{}

func (idle) Receive(simnet.Message) {}

// A script of a program with its own event: the event happens at its time, and only while its process is up.
func TestPlay(t *testing.T) {
	steps, err := script.Parse(strings.Fields("paint:otter:the wall@5+3 crash:otter@6 paint:otter:the door@7 restart:otter@8 paint:otter:the roof@9 split:otter,wombat/tapir@10 heal@12"),
		map[string]script.Verb{"paint": {Who: 1, What: true, Delay: true}})
	if err == nil {
		t.Fatal("a blank is the end of a word: wall@5+3 is no event")
	}
	steps, err = script.Parse([]string{"paint:otter:the wall@5+3", "crash:otter@6", "paint:otter:the door@7", "restart:otter@8", "paint:otter:the roof@9", "split:otter,wombat/tapir@10", "heal@12"},
		map[string]script.Verb{"paint": {Who: 1, What: true, Delay: true}})
	if err != nil {
		t.Fatal(err)
	}
	if names := script.Cast(steps); !slices.Equal(names, []string{"otter", "wombat", "tapir"}) {
		t.Errorf("the processes are %v", names)
	}
	if first, last := script.Span(steps); first != 5 || last != 12 {
		t.Errorf("from %d to %d", first, last)
	}
	w := simnet.New(simnet.Options{})
	for _, name := range script.Cast(steps) {
		w.Add(name, func(*simnet.Node) simnet.Process { return idle{} })
	}
	find := func(name string) simnet.ID { return simnet.ID(slices.Index(w.Names(), name)) }
	var got []string
	err = script.Play(w, steps, find, func(s script.Step, who []simnet.ID) {
		got = append(got, fmt.Sprintf("%d %s paints %s +%d", w.Now(), w.Name(who[0]), s.What, s.Delay))
	})
	if err != nil {
		t.Fatal(err)
	}
	w.At(11, func() {
		if !w.Reachable(0, 1) || w.Reachable(0, 2) {
			t.Error("the split is another one")
		}
	})
	w.Run(20)
	if want := []string{"5 otter paints the wall +3", "9 otter paints the roof +0"}; !slices.Equal(got, want) {
		t.Errorf("got %q, want %q", got, want)
	}
	if !w.Reachable(0, 2) {
		t.Error("the network did not heal")
	}
	if err := script.Play(w, steps, func(string) simnet.ID { return 3 }, nil); err == nil {
		t.Error("there is no process 3")
	}
}
