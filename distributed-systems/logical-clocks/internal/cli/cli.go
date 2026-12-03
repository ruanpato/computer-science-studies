// Package cli is the clocks command: it runs processes that write to each other, prints what happened with the values of
// their clocks, and lets them choose a leader while some of them crash.
package cli

import (
	"cmp"
	"flag"
	"fmt"
	"math/rand/v2"
	"slices"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/clock"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/diagram"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/internal/scenario"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/script"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/term"
)

const usage = `clocks: processes that only talk by messages, their logical clocks, and the election of a leader

Usage: clocks COMMAND [FLAGS] [EVENTS]

  timeline     what happened, event by event, with the Lamport and the vector clock of each one
  order        the same events in the total order that the Lamport clocks give
  relations    which events happened before which, and which are concurrent (--why o2,t1: a path between two)
  diagram      the space-time diagram: --svg FILE, or a graph in Mermaid
  election     processes choose a leader, with the Bully algorithm or on a ring
  storm        many elections with random crashes, for limits that are right and wrong
  messages     how many messages an election takes, Bully against ring
  demo         a scripted tour, without input
  help         this text; COMMAND --help lists the flags of a command and the events

Without events, the first four make a run of processes that chat at random, from a seed. --no-color, or the NO_COLOR
variable, turns the colours off.
`

// App is the program.
var App = &term.App{Name: "clocks", Usage: usage, Commands: map[string]func(*term.Run, []string) (int, error){
	"timeline": timeline, "order": order, "relations": relations, "diagram": draw,
	"election": elect, "storm": storm, "messages": messages,
}}

func init() { App.Scenes = scenes }

// delays reads a flag such as 5-20.
type delays struct{ least, most simnet.Time }

func (d *delays) String() string { return fmt.Sprintf("%d-%d", d.least, d.most) }

func (d *delays) Set(text string) error {
	least, most, ok := strings.Cut(text, "-")
	if !ok {
		most = least
	}
	a, err1 := strconv.ParseInt(least, 10, 32)
	b, err2 := strconv.ParseInt(most, 10, 32)
	if err1 != nil || err2 != nil || a < 1 || b < a {
		return fmt.Errorf("the delays go from a number of 1 or more to another one, as in 5-20")
	}
	d.least, d.most = simnet.Time(a), simnet.Time(b)
	return nil
}

// chat has the flags of a run with clocks.
type chat struct {
	processes, crashes *int
	until              *int64
	loss               *float64
	seed               *uint64
	delay              delays
}

func chatFlags(f *flag.FlagSet, until int64) *chat {
	c := &chat{
		processes: f.Int("processes", 3, "`number` of processes that chat, without events"),
		crashes:   f.Int("crashes", 0, "`number` of random crashes and restarts, without events"),
		until:     f.Int64("until", until, "`tick` at which the run ends; with events it goes on until all have arrived"),
		loss:      f.Float64("loss", 0, "`part` of the messages that get lost"),
		seed:      f.Uint64("seed", 1, "seed (`number`)"),
		delay:     delays{2, 20},
	}
	f.Var(&c.delay, "delay", "`least-most` ticks that a message takes")
	return c
}

// run plays the events, or lets processes chat when there are none.
func (c *chat) run(words []string) (*simnet.Network, *clock.History, error) {
	if *c.loss < 0 || *c.loss > 1 {
		return nil, nil, term.Wrong("a part is between 0 and 1")
	}
	var fixed simnet.Time // the delay that a script gives to the message that is being sent
	o := simnet.Options{Seed: *c.seed, MinDelay: c.delay.least, MaxDelay: c.delay.most, Loss: *c.loss,
		Route: func(_ simnet.Message, delay simnet.Time) (simnet.Time, bool) { return cmp.Or(fixed, delay), true }}
	if len(words) == 0 {
		if *c.processes < 1 || *c.processes > len(scenario.Names) {
			return nil, nil, term.Wrong("there may be from 1 to %d processes", len(scenario.Names))
		}
		if *c.until < 1 || *c.until > 10000 || *c.crashes < 0 || *c.crashes > 1000 {
			return nil, nil, term.Wrong("a run has from 1 to 10000 ticks, and up to 1000 crashes")
		}
		o.Stamp = clock.New(*c.processes).Stamp
		w := simnet.New(o)
		for _, name := range scenario.Names[:*c.processes] {
			w.Add(name, scenario.Chatter(12))
		}
		scenario.Trouble(w, rand.New(rand.NewPCG(*c.seed, 1<<32)).IntN, *c.crashes, simnet.Time(*c.until))
		w.Run(simnet.Time(*c.until))
		return w, clock.Read(w.Names(), w.Log), nil
	}
	steps, err := script.Parse(words, map[string]script.Verb{"do": {Who: 1, What: true}, "send": {Who: 2, What: true, Delay: true}})
	if err != nil {
		return nil, nil, term.Wrong("%w", err)
	}
	for _, s := range steps {
		if s.Verb == "send" && s.Who[0] == s.Who[1] {
			return nil, nil, term.Wrong("%s: a process does not write to itself", s.Text)
		}
	}
	names := script.Cast(steps)
	tags := map[string]string{}
	for _, name := range names {
		if other, taken := tags[clock.Tag(name)]; taken {
			return nil, nil, term.Wrong("%s and %s would both be %q in the table; give one of them another first letter", other, name, clock.Tag(name))
		}
		tags[clock.Tag(name)] = name
	}
	o.Stamp = clock.New(len(names)).Stamp
	w := simnet.New(o)
	for _, name := range names {
		w.Add(name, scenario.Still)
	}
	err = script.Play(w, steps, func(name string) simnet.ID { return simnet.ID(slices.Index(names, name)) }, func(s script.Step, who []simnet.ID) {
		if s.Verb == "do" {
			w.Node(who[0]).Do(s.What, nil)
			return
		}
		fixed = s.Delay
		w.Node(who[0]).Send(who[1], s.What, nil)
		fixed = 0
	})
	if err != nil {
		return nil, nil, term.Wrong("%w", err)
	}
	for _, end := script.Span(steps); w.Run(end); end += 100 {
	}
	return w, clock.Read(w.Names(), w.Log), nil
}

const events = `The events of a script:

  do:WHO:WHAT@TIME               WHO does something on its own
  send:WHO:WHOM:WHAT@TIME        WHO sends WHAT to WHOM; with +DELAY at the end it takes that long
` + script.Common

func timeline(r *term.Run, args []string) (int, error) {
	f := r.Flags("timeline", " [EVENTS]", "what happened, with the clocks of each event", events)
	c := chatFlags(f, 60)
	words, err := term.Parse(f, args, 0, -1)
	if err != nil {
		return term.OK, err
	}
	w, h, err := c.run(words)
	if err != nil {
		return term.Error, err
	}
	fmt.Fprint(r.Stdout, diagram.Timeline(w, h, diagram.Options{Clocks: true, Paint: r.Paint}))
	return term.OK, nil
}

// check compares the clocks with the messages, and prints the result.
func check(r *term.Run, h *clock.History) int {
	c := h.Check()
	fmt.Fprintf(r.Stdout, "\n  %d events, %d pairs: in %d one happened before the other, and %d are concurrent\n", len(h.Events), c.Pairs, c.Ordered, c.Concurrent)
	r.Verdict(len(c.WrongLamport) == 0, "the Lamport value grows along every path of causes; %d of the %d concurrent pairs look ordered all the same", c.LooksOrdered, c.Concurrent)
	r.Verdict(len(c.WrongVector) == 0, "the vectors say before, after or concurrent as the paths do, for every pair")
	if len(c.WrongLamport)+len(c.WrongVector) > 0 {
		return term.No
	}
	return term.OK
}

func order(r *term.Run, args []string) (int, error) {
	f := r.Flags("order", " [EVENTS]", "the total order that the Lamport clocks give", events)
	c := chatFlags(f, 60)
	words, err := term.Parse(f, args, 0, -1)
	if err != nil {
		return term.OK, err
	}
	w, h, err := c.run(words)
	if err != nil {
		return term.Error, err
	}
	g := term.Grid{Header: []string{"Lamport", "event", "what happens", "time"}, Right: "1001"}
	total := h.Total()
	turned, broken := 0, 0
	for i, e := range total {
		x := h.Events[e]
		when := strconv.Itoa(int(x.Time))
		if i > 0 && x.Time < h.Events[total[i-1]].Time {
			when = r.Yellow("↑ " + when)
		}
		for _, earlier := range total[:i] {
			if h.Events[earlier].Time > x.Time {
				turned++
			}
			if h.Relation(earlier, e) == clock.After {
				broken++
			}
		}
		g.Add(strconv.Itoa(int(x.Stamp().Lamport)), r.Cyan(x.Label), h.Names[x.Node]+" "+w.String(x.Event), when)
	}
	fmt.Fprintf(r.Stdout, "%s\n", g)
	r.Verdict(broken == 0, "no event comes before one of its causes")
	fmt.Fprintf(r.Stdout, "  %d pairs are not in the order of the time of the simulation, which no process can see\n", turned)
	if broken > 0 {
		return term.No, nil
	}
	return term.OK, nil
}

func relations(r *term.Run, args []string) (int, error) {
	f := r.Flags("relations", " [EVENTS]", "which events happened before which", events)
	c := chatFlags(f, 60)
	why := f.String("why", "", "two `events`, as in o2,t1: how the first leads to the second")
	words, err := term.Parse(f, args, 0, -1)
	if err != nil {
		return term.OK, err
	}
	w, h, err := c.run(words)
	if err != nil {
		return term.Error, err
	}
	if *why != "" {
		return explain(r, w, h, *why)
	}
	if len(h.Events) <= 26 {
		// The events of a process are together, so that its line of < and > can be seen.
		events := make([]int, len(h.Events))
		for i := range events {
			events[i] = i
		}
		slices.SortStableFunc(events, func(a, b int) int { return int(h.Events[a].Node - h.Events[b].Node) })
		g := term.Grid{Header: []string{""}}
		for _, e := range events {
			g.Header = append(g.Header, h.Events[e].Label)
		}
		for _, a := range events {
			row := []string{r.Cyan(h.Events[a].Label)}
			for _, b := range events {
				mark := map[clock.Relation]string{clock.Same: r.Dim("·"), clock.Before: r.Green("<"), clock.After: r.Green(">"), clock.Concurrent: r.Yellow("∥")}
				row = append(row, mark[h.Events[a].Stamp().Vector.Compare(h.Events[b].Stamp().Vector)])
			}
			g.Add(row...)
		}
		fmt.Fprintf(r.Stdout, "%s\n  row < column: it happened before; > after; ∥ concurrent. This is what the vectors say.\n", g)
	}
	return check(r, h), nil
}

// explain shows a path between two events, or why there is none.
func explain(r *term.Run, w *simnet.Network, h *clock.History, why string) (int, error) {
	first, second, ok := strings.Cut(why, ",")
	a, b := h.Find(first), h.Find(second)
	if !ok || a < 0 || b < 0 {
		return term.Error, term.Wrong("--why needs the labels of two events of the timeline, as in --why o2,t1, and not %q", why)
	}
	x, y := h.Events[a], h.Events[b]
	fmt.Fprintf(r.Stdout, "  %s  Lamport %d, vector %v\n  %s  Lamport %d, vector %v\n\n", r.Cyan(x.Label), x.Stamp().Lamport, x.Stamp().Vector, r.Cyan(y.Label), y.Stamp().Lamport, y.Stamp().Vector)
	from, to := a, b
	relation := x.Stamp().Vector.Compare(y.Stamp().Vector)
	switch relation {
	case clock.After:
		from, to = b, a
		fallthrough
	case clock.Before:
		fmt.Fprintf(r.Stdout, "  %s happened before %s:\n", h.Events[from].Label, h.Events[to].Label)
		for _, e := range h.Path(from, to) {
			fmt.Fprintf(r.Stdout, "    %3d  %s  %s %s\n", h.Events[e].Time, r.Cyan(h.Events[e].Label), h.Names[h.Events[e].Node], w.String(h.Events[e].Event))
		}
	case clock.Concurrent:
		p, q := x.Node, y.Node
		fmt.Fprintf(r.Stdout, "  They are concurrent. %s knows of %d events of %s, and %s is number %d;\n", y.Label, y.Stamp().Vector[p], h.Names[p], x.Label, x.Stamp().Vector[p])
		fmt.Fprintf(r.Stdout, "  %s knows of %d events of %s, and %s is number %d. No path leads from one to the other.\n", x.Label, x.Stamp().Vector[q], h.Names[q], y.Label, y.Stamp().Vector[q])
	default:
		fmt.Fprintln(r.Stdout, "  They are the same event.")
	}
	if h.Relation(a, b) != relation {
		r.Verdict(false, "the messages say something else: %v", h.Relation(a, b))
		return term.No, nil
	}
	return term.OK, nil
}

func draw(r *term.Run, args []string) (int, error) {
	f := r.Flags("diagram", " [EVENTS]", "the space-time diagram of a run", events)
	c := chatFlags(f, 60)
	svg := f.String("svg", "", "`file` for the drawing; without it, the graph in Mermaid is printed")
	words, err := term.Parse(f, args, 0, -1)
	if err != nil {
		return term.OK, err
	}
	w, h, err := c.run(words)
	if err != nil {
		return term.Error, err
	}
	if *svg == "" {
		fmt.Fprint(r.Stdout, diagram.Mermaid(h))
		return term.OK, nil
	}
	return save(r, *svg, diagram.SVG(w, h, "Who wrote to whom, and when", diagram.Options{Clocks: true}))
}

func save(r *term.Run, name, drawing string) (int, error) {
	if err := r.WriteFile(name, []byte(drawing)); err != nil {
		return term.Error, err
	}
	fmt.Fprintf(r.Stdout, "  the drawing is in %s; a browser opens it\n", name)
	return term.OK, nil
}
