package cli

import (
	"fmt"
	"strings"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/term"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/history"
)

// bars draws each operation as a bar from its start to its end. One without an answer has no right end. The final reads
// are long after the others, and have no bar.
func bars(p term.Paint, ops []history.Op) string {
	const width = 50
	first, last := history.Forever, simnet.Time(0)
	for _, o := range ops {
		if o.Final {
			continue
		}
		first, last = min(first, o.Start), max(last, o.Start+1)
		if o.End != history.Forever {
			last = max(last, o.End)
		}
	}
	place := func(t simnet.Time) int { return int((t - first) * (width - 1) / (last - first)) }
	g := term.Grid{Header: []string{"client", "does", "from", "to", "when"}, Right: "0011"}
	for _, o := range ops {
		what := o.Key + " = " + o.Value
		if !o.Write {
			what = "reads " + o.Key + ": " + history.Show(o.Value)
			if o.Outcome != history.OK {
				what = "reads " + o.Key
			}
		}
		if o.Final {
			g.Add(o.Client, what, "", "", p.Dim("at the end, from all the replicas"))
			continue
		}
		from, to, end := place(o.Start), width-1, p.Yellow("no answer")
		bar := ""
		if o.End == history.Forever {
			bar = strings.Repeat(" ", from) + p.Yellow("├"+strings.Repeat("─", to-from-1)+"→")
		} else {
			to, end = place(o.End), fmt.Sprint(o.End)
			switch {
			case from == to:
				bar = "│"
			default:
				bar = "├" + strings.Repeat("─", to-from-1) + "┤"
			}
			switch {
			case o.Outcome == history.Failed:
				bar = p.Dim(bar + " gave up")
			case o.Write:
				bar = p.Green(bar)
			default:
				bar = p.Cyan(bar)
			}
			bar = strings.Repeat(" ", from) + bar
		}
		g.Add(o.Client, what, fmt.Sprint(o.Start), end, bar)
	}
	return g.String()
}

// judge prints a history and what is wrong with it. all says whether to print every operation, also when they are many.
func judge(r *term.Run, ops []history.Op, all bool) int {
	const few = 5 // of each kind of mistake
	if all {
		fmt.Fprintf(r.Stdout, "%s\n", bars(r.Paint, ops))
	}
	c := history.Check(ops)
	fmt.Fprintf(r.Stdout, "  %d of %d writes and %d of %d reads had an answer\n", c.Writes, c.AllWrites, c.Reads, c.AllReads)
	list := func(ops []history.Stale, good, one, more string) {
		switch len(ops) {
		case 0:
			r.Verdict(true, "%s", good)
		case 1:
			r.Verdict(false, "%s", one)
		default:
			r.Verdict(false, more, len(ops))
		}
		for i, o := range ops {
			if i == few {
				fmt.Fprintf(r.Stdout, "    … and %d more\n", len(ops)-few)
				break
			}
			fmt.Fprintf(r.Stdout, "    %s, after %s\n", o.Read, o.Missed)
		}
	}
	list(c.Stale, "no read gave an old value", "a read gave an old value:", "%d reads gave an old value:")
	if hasFinal(ops) {
		list(c.Lost, "no write is lost", "a write is lost, although its client had an answer:", "%d writes are lost, although their clients had an answer:")
	}
	for _, o := range c.Invented {
		r.Verdict(false, "nobody had written this: %s", o)
	}
	order, ok := history.Linearizable(ops)
	if !ok {
		core := history.Core(ops)
		r.Verdict(false, "not linearizable: no order of these %d operations explains what they saw", len(core))
		fmt.Fprintf(r.Stdout, "\n%s", bars(r.Paint, core))
		return term.No
	}
	if len(order) > 12 {
		r.Verdict(true, "linearizable: one store without copies could have given the same answers")
		return term.OK
	}
	r.Verdict(true, "linearizable: one store without copies would have given the same answers in this order:")
	for _, o := range order {
		fmt.Fprintf(r.Stdout, "    %s\n", o)
	}
	return term.OK
}

func hasFinal(ops []history.Op) bool {
	for _, o := range ops {
		if o.Final {
			return true
		}
	}
	return false
}
