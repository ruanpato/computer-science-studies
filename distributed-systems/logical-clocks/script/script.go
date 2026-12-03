// Package script has the language in which somebody describes a run: events such as crash:p3@100, each with its time. The
// crashes and the splits of the network are in every script, and a program adds the events of its own processes.
package script

import (
	"fmt"
	"slices"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

// Verb describes a kind of event that a program adds: VERB:WHO:WHAT@TIME, with any number of processes in the place of WHO
// and WHAT only if there is one.
type Verb struct {
	Who   int  // how many processes it names
	What  bool // it has something after them
	Delay bool // it may have +DELAY after the time
}

// Step is one event of a script.
type Step struct {
	Text  string // as it was written
	Verb  string
	Who   []string
	What  string
	At    simnet.Time
	Delay simnet.Time // or 0
	group []int       // of each process of a split
}

// Common has the events that are in every script, for help texts.
const Common = `  crash:WHO@TIME                 WHO stops without a word
  restart:WHO@TIME               WHO starts again
  split:WHO,WHO/WHO,WHO@TIME     no message passes between the groups
  heal@TIME                      the network is whole again
`

var common = map[string]Verb{"crash": {Who: 1}, "restart": {Who: 1}, "split": {Who: 1}, "heal": {}}

// Parse reads a script.
func Parse(words []string, verbs map[string]Verb) ([]Step, error) {
	var steps []Step
	for _, word := range words {
		s, err := parse(word, verbs)
		if err != nil {
			return nil, fmt.Errorf("%s: %w", word, err)
		}
		steps = append(steps, s)
	}
	return steps, nil
}

func parse(word string, verbs map[string]Verb) (Step, error) {
	s := Step{Text: word}
	at := strings.LastIndex(word, "@")
	if at < 0 {
		return s, fmt.Errorf("it needs a time, as in heal@60")
	}
	parts, when := strings.Split(word[:at], ":"), word[at+1:]
	s.Verb = parts[0]
	verb, known := common[s.Verb]
	if !known {
		verb, known = verbs[s.Verb]
	}
	if !known {
		var names []string
		for name := range verbs {
			names = append(names, name)
		}
		slices.Sort(names)
		return s, fmt.Errorf("there is no event %q; there are %s", s.Verb, strings.Join(append(names, "crash, restart, split and heal"), ", "))
	}
	need := 1 + verb.Who
	if verb.What {
		need++
	}
	if len(parts) != need || slices.Contains(parts, "") {
		return s, fmt.Errorf("%s has %d parts between the colons, and none is empty", s.Verb, need)
	}
	if verb.Delay {
		if first, delay, ok := strings.Cut(when, "+"); ok {
			d, err := strconv.ParseInt(delay, 10, 32)
			if err != nil || d < 1 {
				return s, fmt.Errorf("%q is not a delay; it is a number from 1", delay)
			}
			when, s.Delay = first, simnet.Time(d)
		}
	}
	t, err := strconv.ParseInt(when, 10, 32)
	if err != nil || t < 0 {
		return s, fmt.Errorf("%q is not a time; it is a number from 0", when)
	}
	s.At, s.Who = simnet.Time(t), parts[1:1+verb.Who]
	if verb.What {
		s.What = parts[need-1]
	}
	if s.Verb == "split" {
		groups := s.Who[0]
		s.Who = nil
		for g, group := range strings.Split(groups, "/") {
			for _, who := range strings.Split(group, ",") {
				if who == "" || slices.Contains(s.Who, who) {
					return s, fmt.Errorf("each process is in one group, and no group is empty")
				}
				s.Who = append(s.Who, who)
				s.group = append(s.group, g)
			}
		}
	}
	return s, nil
}

// Cast gives the processes of a script, in the order in which they come in.
func Cast(steps []Step) []string {
	var names []string
	for _, s := range steps {
		for _, who := range s.Who {
			if !slices.Contains(names, who) {
				names = append(names, who)
			}
		}
	}
	return names
}

// Span gives the times of the first and of the last step, or 0 when there is none.
func Span(steps []Step) (first, last simnet.Time) {
	for i, s := range steps {
		if i == 0 || s.At < first {
			first = s.At
		}
		last = max(last, s.At)
	}
	return first, last
}

// Play gives a script to a network, which may be running. find gives the number of a process, or -1. do does what the
// events of the program say, when their time has come and their processes are up.
func Play(w *simnet.Network, steps []Step, find func(string) simnet.ID, do func(s Step, who []simnet.ID)) error {
	for _, s := range steps {
		ids := make([]simnet.ID, len(s.Who))
		for i, who := range s.Who {
			if ids[i] = find(who); ids[i] < 0 || int(ids[i]) >= w.Len() {
				return fmt.Errorf("%s: there is no process %q; there are %s", s.Text, who, strings.Join(w.Names(), ", "))
			}
		}
		w.At(s.At, func() {
			switch s.Verb {
			case "crash":
				w.Crash(ids[0])
			case "restart":
				w.Restart(ids[0])
			case "split":
				groups := make([][]simnet.ID, s.group[len(s.group)-1]+1)
				for i, g := range s.group {
					groups[g] = append(groups[g], ids[i])
				}
				w.Split(groups...)
			case "heal":
				w.Heal()
			default:
				if w.Up(ids[0]) {
					do(s, ids)
				}
			}
		})
	}
	return nil
}
