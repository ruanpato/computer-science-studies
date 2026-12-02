package topic

import (
	"math/rand/v2"
	"slices"
	"strings"
	"testing"
)

// The first rows are the examples of section 4.7 of the specification.
var matches = []struct {
	filter, name string
	want         bool
}{
	{"sport/tennis/player1/#", "sport/tennis/player1", true},
	{"sport/tennis/player1/#", "sport/tennis/player1/ranking", true},
	{"sport/tennis/player1/#", "sport/tennis/player1/score/wimbledon", true},
	{"sport/#", "sport", true},
	{"#", "sport/tennis", true},
	{"sport/tennis/+", "sport/tennis/player1", true},
	{"sport/tennis/+", "sport/tennis/player1/ranking", false},
	{"sport/+", "sport", false},
	{"sport/+", "sport/", true},
	{"+/+", "/finance", true},
	{"/+", "/finance", true},
	{"+", "/finance", false},
	{"#", "$SYS/broker/uptime", false},
	{"+/broker/uptime", "$SYS/broker/uptime", false},
	{"$SYS/#", "$SYS/broker/uptime", true},
	{"$SYS/broker/+", "$SYS/broker/uptime", true},
	{"ACCOUNTS", "Accounts", false},
	{"/finance", "finance", false},

	{"a", "a", true},
	{"a", "a/", false},
	{"a/b", "a", false},
	{"a", "a/b", false},
	{"+/b/+", "a/b/c", true},
	{"+/#", "a", true},
	{"+/+/#", "a", false},
	{"a/+/c/#", "a/b/c", true},
	{"a/+/c/#", "a/b/d/c", false},
	{"a//b", "a//b", true},
	{"a/+/b", "a//b", true},
	{"a/b/#", "a", false},
	{"+/$x", "a/$x", true},
	{"a/+", "a/$x", true},
}

// A filter matches a topic exactly when the specification says so.
func TestMatch(t *testing.T) {
	for _, c := range matches {
		if err := CheckFilter(c.filter); err != nil {
			t.Error(err)
		}
		if got := Match(c.filter, c.name); got != c.want {
			t.Errorf("%q and %q: %v, want %v", c.filter, c.name, got, c.want)
		}
	}
}

// Wildcards only take a whole level, # only the last one, and a topic has none.
func TestCheck(t *testing.T) {
	for _, f := range []string{"#", "+", "+/tennis/#", "sport/+/player1", "/", "//", "a b/ç", strings.Repeat("a", MaxBytes)} {
		if err := CheckFilter(f); err != nil {
			t.Errorf("%.20q is a filter: %v", f, err)
		}
	}
	for f, rule := range map[string]string{
		"": "4.7.3-1", "sport/tennis#": "4.7.1-2", "sport/tennis/#/ranking": "4.7.1-2", "#/": "4.7.1-2", "##": "4.7.1-2",
		"sport+": "4.7.1-3", "+a/b": "4.7.1-3", "a/++": "4.7.1-3", "+#": "4.7.1-2", "a\x00": "4.7.3-2",
		strings.Repeat("a", MaxBytes+1): "4.7.3-3",
	} {
		if err := CheckFilter(f); err == nil || !strings.Contains(err.Error(), rule) {
			t.Errorf("filter %.20q: %v, want %s", f, err, rule)
		}
	}
	for name, rule := range map[string]string{"": "4.7.3-1", "a/+": "3.3.2-2", "a/b#c": "3.3.2-2", "\x00": "4.7.3-2"} {
		if err := CheckName(name); err == nil || !strings.Contains(err.Error(), rule) {
			t.Errorf("topic %q: %v, want %s", name, err, rule)
		}
	}
	if err := CheckName("spa/readings/mud-bath"); err != nil {
		t.Error(err)
	}
}

// Property: the tree finds exactly the subscriptions that Match finds one by one, while filters come and go,
// and it is empty after the last one goes.
func TestTreeAgainstMatch(t *testing.T) {
	rng := rand.New(rand.NewPCG(107, 2))
	path := func(levels string) string {
		parts := make([]string, 1+rng.IntN(4))
		for i := range parts {
			parts[i] = strings.TrimSpace(string(levels[rng.IntN(len(levels))]))
		}
		return strings.Join(parts, "/")
	}
	type subscription struct {
		filter string
		client int
	}
	for round := range 200 {
		var tree Tree[int, byte]
		all := map[subscription]byte{}
		for range 100 {
			filter := path("ab$+ ")
			if rng.IntN(3) == 0 {
				filter = strings.TrimSuffix(filter+"/#", "/")
			}
			if CheckFilter(filter) != nil {
				continue
			}
			s := subscription{filter, rng.IntN(4)}
			if rng.IntN(3) == 0 {
				_, had := all[s]
				if tree.Delete(s.filter, s.client) != had {
					t.Fatalf("round %d: Delete(%v) did not say %v", round, s, had)
				}
				delete(all, s)
			} else {
				qos := byte(rng.IntN(2))
				tree.Set(s.filter, s.client, qos)
				all[s] = qos
			}
			if tree.Len() != len(all) {
				t.Fatalf("round %d: %d subscriptions, want %d", round, tree.Len(), len(all))
			}
			name := path("ab$ ")
			if CheckName(name) != nil {
				continue
			}
			var got, want []int
			tree.Visit(name, func(client int, qos byte) { got = append(got, client*2+int(qos)) })
			for s, qos := range all {
				if Match(s.filter, name) {
					want = append(want, s.client*2+int(qos))
				}
			}
			slices.Sort(got)
			slices.Sort(want)
			if !slices.Equal(got, want) {
				t.Fatalf("round %d, topic %q: the tree gave %v and Match %v; filters %v", round, name, got, want, all)
			}
		}
		for s := range all {
			tree.Delete(s.filter, s.client)
		}
		if tree.Len() != 0 || len(tree.root.children) != 0 {
			t.Fatalf("round %d: the empty tree has %d subscriptions and the branches %v", round, tree.Len(), tree.root.children)
		}
	}
}

func BenchmarkVisit(b *testing.B) {
	var tree Tree[int, byte]
	for i := range 10000 {
		tree.Set("spa/readings/room"+strings.Repeat("x", i%100)+"/+/sensor"+strings.Repeat("y", i/100), i, 1)
	}
	for b.Loop() {
		tree.Visit("spa/readings/roomxxx/noise/sensoryyy", func(int, byte) {})
	}
}
