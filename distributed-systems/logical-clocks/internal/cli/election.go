package cli

import (
	"fmt"
	"math/rand/v2"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/clock"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/diagram"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/election"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/internal/scenario"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/script"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/term"
)

const electionEvents = `The events, with the processes p1, p2 and so on, or only their numbers:

  crash:5@100    restart:5@300    split:1,2,3/4,5@400    heal@900
`

func elect(r *term.Run, args []string) (int, error) {
	f := r.Flags("election", " [EVENTS]", "processes choose a leader while some of them crash", electionEvents)
	algorithm := f.String("algorithm", "bully", "`name`: bully or ring")
	n := f.Int("processes", 5, "`number` of processes")
	limit := f.Int64("limit", 20, "`ticks` that the processes believe a message takes at most")
	heartbeat := f.Int64("heartbeat", 100, "`ticks` between two signs of life of the leader")
	until := f.Int64("until", 0, "`tick` at which the run ends; without it, long enough after the last event")
	seed := f.Uint64("seed", 1, "seed (`number`)")
	from := f.Int64("from", -1, "first `tick` to show; without it, the one of the first event")
	all := f.Bool("all", false, "show the heartbeats and the acknowledgements too")
	svg := f.String("svg", "", "`file` for a space-time diagram")
	delay := script.Delay{Least: 5, Most: 20}
	f.Var(&delay, "delay", "`least-most` ticks that a message really takes")
	words, err := term.Parse(f, args, 0, -1)
	if err != nil {
		return term.OK, err
	}
	c, err := config(*algorithm, *limit, *heartbeat)
	if err != nil {
		return term.Error, err
	}
	if *n < 1 || *n > 20 {
		return term.Error, term.Wrong("there may be from 1 to 20 processes")
	}
	steps, err := script.Parse(words, nil)
	if err != nil {
		return term.Error, term.Wrong("%w", err)
	}
	o := simnet.Options{Seed: *seed, MinDelay: delay.Least, MaxDelay: delay.Most, Stamp: clock.New(*n).Stamp}
	w := simnet.New(o)
	for i := range *n {
		w.Add(fmt.Sprintf("p%d", i+1), election.Boot(c))
	}
	err = script.Play(w, steps, func(name string) simnet.ID {
		number, err := strconv.Atoi(strings.TrimPrefix(name, "p"))
		if err != nil {
			return -1
		}
		return simnet.ID(number - 1)
	}, nil)
	if err != nil {
		return term.Error, term.Wrong("%w", err)
	}
	begin, last := script.Span(steps)
	end := simnet.Time(*until)
	if end == 0 {
		end = last + c.Heartbeat + 8*(c.Limit+1)
		if c.Algorithm == election.Ring {
			end += simnet.Time(8**n) * (2*c.Limit + 1)
		}
	}
	if end < 0 || end > 100000 {
		return term.Error, term.Wrong("a run has up to 100000 ticks, and this one would have %d", end)
	}
	w.Run(end)
	h := clock.Read(w.Names(), w.Log)
	hide := func(e simnet.Event) bool {
		return !*all && (e.Message.Kind == election.KindHeartbeat || e.Message.Kind == election.KindAck)
	}
	first := simnet.Time(*from)
	if *from < 0 {
		first = begin
	}
	look := diagram.Options{From: first, Hide: hide, Paint: r.Paint, Label: func(e simnet.Event) string {
		if belief, ok := e.Data.(election.Belief); ok && belief.Leader == e.Node {
			return "leads"
		}
		return ""
	}}
	fmt.Fprint(r.Stdout, diagram.Timeline(w, h, look))
	if first > 0 {
		fmt.Fprintf(r.Stdout, "  --from 0 shows what happened before %d too\n", first)
	}
	if *svg != "" {
		if status, err := save(r, *svg, diagram.SVG(w, h, "An election", look)); err != nil {
			return status, err
		}
	}
	return judge(r, w, election.Judge(w, max(delay.Most, c.Limit))), nil
}

func config(algorithm string, limit, heartbeat int64) (election.Config, error) {
	c := election.Config{Algorithm: election.Algorithm(algorithm), Limit: simnet.Time(limit), Heartbeat: simnet.Time(heartbeat)}
	if c.Algorithm != election.Bully && c.Algorithm != election.Ring {
		return c, term.Wrong("there is no algorithm %q; there are bully and ring", algorithm)
	}
	if limit < 1 || limit > 10000 || heartbeat < 1 || heartbeat > 10000 {
		return c, term.Wrong("the limit and the time between heartbeats are from 1 to 10000 ticks")
	}
	return c, nil
}

// judge prints what the run looks like from outside.
func judge(r *term.Run, w *simnet.Network, v election.Verdict) int {
	fmt.Fprintf(r.Stdout, "\n  %d elections, %d messages for them, and %d heartbeats, in %d ticks\n",
		v.Elections, election.Total(v)-v.Messages[election.KindHeartbeat], v.Messages[election.KindHeartbeat], w.Now())
	if v.Double > 0 {
		fmt.Fprintf(r.Stdout, "  for %d ticks, more than one process thought that it led\n", v.Double)
	}
	for _, u := range v.Usurpers {
		r.Verdict(false, "at %d, %s took the lead although %s was up", u.Time, w.Name(u.Who), w.Name(u.Above))
	}
	switch {
	case v.Leader == election.Nobody:
		r.Verdict(true, "nobody is up, and nobody leads")
	case v.Agreed:
		r.Verdict(true, "all that are up follow %s, the highest of them, since %d", w.Name(v.Leader), v.Settled)
	default:
		var beliefs []string
		for id, leader := range v.Beliefs {
			if !w.Up(simnet.ID(id)) {
				continue
			}
			belief := "nobody"
			if leader != election.Nobody {
				belief = w.Name(leader)
			}
			beliefs = append(beliefs, fmt.Sprintf("%s follows %s", w.Name(simnet.ID(id)), belief))
		}
		r.Verdict(false, "%s is the highest that is up, and they do not agree: %s", w.Name(v.Leader), strings.Join(beliefs, ", "))
	}
	if !v.Agreed || len(v.Usurpers) > 0 {
		return term.No
	}
	return term.OK
}

func storm(r *term.Run, args []string) (int, error) {
	f := r.Flags("storm", "", "many elections with random crashes and restarts", "")
	runs := f.Int("runs", 500, "`number` of runs for each line")
	n := f.Int("processes", 5, "`number` of processes")
	limits := f.String("limits", "40,20,10,5", "the `limits` that the processes believe in, in ticks")
	heartbeat := f.Int64("heartbeat", 100, "`ticks` between two signs of life of the leader")
	seed := f.Uint64("seed", 1, "seed (`number`)")
	delay := script.Delay{Least: 5, Most: 20}
	f.Var(&delay, "delay", "`least-most` ticks that a message really takes")
	if _, err := term.Parse(f, args, 0, 0); err != nil {
		return term.OK, err
	}
	if *runs < 1 || *runs > 100000 || *n < 1 || *n > 50 {
		return term.Error, term.Wrong("there may be up to 100000 runs and 50 processes, and one of each at least")
	}
	const busy, calm = 3000, 2000
	g := term.Grid{Header: []string{"algorithm", "limit", "agreed in the end", "usurpers", "two leaders", "elections", "messages"}, Right: "0111111"}
	good, right := true, false
	for _, algorithm := range []string{"bully", "ring"} {
		for _, text := range strings.Split(*limits, ",") {
			limit, err := strconv.ParseInt(text, 10, 32)
			if err != nil {
				return term.Error, term.Wrong("%q is not a limit", text)
			}
			c, err := config(algorithm, limit, *heartbeat)
			if err != nil {
				return term.Error, err
			}
			agreed, usurpers, elections, sent := 0, 0, 0, 0
			double := simnet.Time(0)
			for run := range uint64(*runs) {
				random := rand.New(rand.NewPCG(*seed, run))
				w := simnet.New(simnet.Options{Seed: random.Uint64(), MinDelay: delay.Least, MaxDelay: delay.Most})
				for i := range *n {
					w.Add(fmt.Sprintf("p%d", i+1), election.Boot(c))
				}
				scenario.Trouble(w, random.IntN, 10, busy)
				w.Run(busy + calm)
				v := election.Judge(w, max(delay.Most, c.Limit))
				if v.Agreed {
					agreed++
				}
				usurpers += len(v.Usurpers)
				double += v.Double
				elections += v.Elections
				sent += election.Total(v) - v.Messages[election.KindHeartbeat]
			}
			right = right || c.Limit >= delay.Most
			if c.Limit >= delay.Most && (agreed < *runs || usurpers > 0 && c.Algorithm == election.Bully) {
				good = false
			}
			mean := func(x int) string { return fmt.Sprintf("%.1f", float64(x)/float64(*runs)) }
			share := fmt.Sprintf("%.1f %%", 100*float64(agreed)/float64(*runs))
			if agreed < *runs {
				share = r.Red(share)
			}
			wrong := strconv.Itoa(usurpers)
			if usurpers > 0 {
				wrong = r.Red(wrong)
			}
			g.Add(algorithm, text, share, wrong, mean(int(double))+" ticks", mean(elections), mean(sent))
		}
	}
	fmt.Fprintf(r.Stdout, "  %d processes, messages of %s ticks, 10 crashes or restarts in %d ticks and then %d calm ones.\n", *n, &delay, busy, calm)
	fmt.Fprintf(r.Stdout, "  There are %d runs for each line, and the last three numbers are means.\n\n%s\n", *runs, g)
	if right {
		r.Verdict(good, "where the limit is %d or more, they always agree in the end, and no Bully process takes the lead below another one", delay.Most)
	}
	if !good {
		return term.No, nil
	}
	return term.OK, nil
}

func messages(r *term.Run, args []string) (int, error) {
	f := r.Flags("messages", "", "how many messages an election takes", "")
	sizes := f.String("processes", "4,8,16,32,64", "`numbers` of processes")
	seed := f.Uint64("seed", 1, "seed (`number`)")
	delay := script.Delay{Least: 5, Most: 20}
	f.Var(&delay, "delay", "`least-most` ticks that a message takes")
	if _, err := term.Parse(f, args, 0, 0); err != nil {
		return term.OK, err
	}
	g := term.Grid{Header: []string{"processes", "who notices", "Bully", "", "ring", ""}, Right: "101111"}
	for _, text := range strings.Split(*sizes, ",") {
		n, err := strconv.Atoi(text)
		if err != nil || n < 3 || n > 200 {
			return term.Error, term.Wrong("%q is not a number of processes from 3 to 200", text)
		}
		for _, who := range []struct {
			name string
			id   simnet.ID
		}{{"the lowest", 0}, {"the next leader", simnet.ID(n - 2)}} {
			o := simnet.Options{Seed: *seed, MinDelay: delay.Least, MaxDelay: delay.Most}
			bully := election.Count(o, election.Bully, n, who.id)
			ring := election.Count(o, election.Ring, n, who.id)
			g.Add(text, who.name, fmt.Sprintf("%d messages", election.Total(bully)), fmt.Sprintf("%d ticks", bully.Settled),
				fmt.Sprintf("%d messages", election.Total(ring)), fmt.Sprintf("%d ticks", ring.Settled))
		}
	}
	fmt.Fprintf(r.Stdout, "  The highest process is down, and one of the others notices it. On the ring, the numbers grow from one to\n  the next, and half of the messages are acknowledgements.\n\n%s", g)
	return term.OK, nil
}
