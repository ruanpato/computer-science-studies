package cli

import (
	"fmt"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/term"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/sim"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/store"
)

func percent(part, all int) string {
	if all == 0 {
		return "-"
	}
	return fmt.Sprintf("%.1f %%", 100*float64(part)/float64(all))
}

func mean(sum, count int) string {
	if count == 0 {
		return "-"
	}
	return fmt.Sprintf("%.0f", float64(sum)/float64(count))
}

// bad gives a number in red when it is not 0.
func bad(r *term.Run, n int) string {
	if n > 0 {
		return r.Red(fmt.Sprint(n))
	}
	return r.Green("0")
}

func header(r *term.Run, s sim.Setup, runs int) {
	fmt.Fprintf(r.Stdout, "  %d runs for each line, with %d replicas, %d clients and %d keys for %d ticks, and messages of %d to %d ticks.\n",
		runs, s.Store.Replicas, len(s.Clients), s.Keys, s.End, s.MinDelay, s.MaxDelay)
	fmt.Fprintf(r.Stdout, "  In each run %d replicas crash, the network splits %d times, and %.0f %% of the messages get lost.\n\n", s.Crashes, s.Splits, 100*s.Loss)
}

func many(runs int) error {
	if runs < 1 || runs > 10000 {
		return term.Wrong("there may be from 1 to 10000 runs")
	}
	return nil
}

func sweep(r *term.Run, args []string) (int, error) {
	f := r.Flags("sweep", "", "every choice of R and W, in many random runs", "")
	s := worldFlags(f)
	runs := f.Int("runs", 200, "`number` of runs for each line")
	if _, err := term.Parse(f, args, 0, 0); err != nil {
		return term.OK, err
	}
	x, err := s.setup(nil)
	if err == nil {
		err = many(*runs)
	}
	if err != nil {
		return term.Error, err
	}
	header(r, x, *runs)
	n := x.Store.Replicas
	g := term.Grid{Header: []string{"R", "W", fmt.Sprintf("R + W > %d", n), "reads answered", "writes answered", "old values", "lost writes", "not linearizable"}, Right: "11011111"}
	above, below := 0, 0
	for rr := 1; rr <= n; rr++ {
		for ww := 1; ww <= n; ww++ {
			x.Store.R, x.Store.W = rr, ww
			t := sim.Many(x, *runs)
			yes := "no"
			if rr+ww > n {
				yes = "yes"
				above += t.Stale + t.Lost
			} else {
				below += t.Stale + t.Lost
			}
			g.Add(fmt.Sprint(rr), fmt.Sprint(ww), yes, percent(t.Reads, t.AllReads), percent(t.Writes, t.AllWrites),
				bad(r, t.Stale), bad(r, t.Lost), fmt.Sprintf("%d runs", t.Broken))
		}
	}
	fmt.Fprintf(r.Stdout, "%s\n", g)
	r.Verdict(above == 0, "where R + W > %d, %d old values and lost writes", n, above)
	fmt.Fprintf(r.Stdout, "  where R + W ≤ %d, %d of them\n", n, below)
	if above > 0 {
		return term.No, nil
	}
	return term.OK, nil
}

func compare(r *term.Run, args []string) (int, error) {
	f := r.Flags("compare", "", "stores side by side, in the same kind of trouble", "")
	s := worldFlags(f)
	runs := f.Int("runs", 200, "`number` of runs for each line")
	if _, err := term.Parse(f, args, 0, 0); err != nil {
		return term.OK, err
	}
	x, err := s.setup(nil)
	if err == nil {
		err = many(*runs)
	}
	if err != nil {
		return term.Error, err
	}
	header(r, x, *runs)
	n := x.Store.Replicas
	half := n/2 + 1
	g := term.Grid{Header: []string{"store", "reads answered", "ticks", "writes answered", "ticks", "old values", "lost writes", "not linearizable"}, Right: "01111111"}
	for _, c := range []struct {
		name string
		c    store.Config
	}{
		{"primary, async, reads there", store.Config{Primary: true}},
		{"primary, async, reads anywhere", store.Config{Primary: true, Anywhere: true}},
		{"primary, sync, reads there", store.Config{Primary: true, Sync: true}},
		{"primary, sync, reads anywhere", store.Config{Primary: true, Sync: true, Anywhere: true}},
		{"quorums, R=1 W=1", store.Config{R: 1, W: 1}},
		{"quorums, R=1 W=1, repair", store.Config{R: 1, W: 1, Repair: true}},
		{fmt.Sprintf("quorums, R=%d W=%d", half, half), store.Config{R: half, W: half}},
		{fmt.Sprintf("quorums, R=%d W=%d, write-back", half, half), store.Config{R: half, W: half, WriteBack: true}},
	} {
		y := x
		y.Store = c.c
		y.Store.Replicas, y.Store.Volatile, y.Store.Clocks, y.Store.Skew = n, x.Store.Volatile, x.Store.Clocks, x.Store.Skew
		t := sim.Many(y, *runs)
		g.Add(c.name, percent(t.Reads, t.AllReads), mean(int(t.ReadTime), t.Reads), percent(t.Writes, t.AllWrites), mean(int(t.WriteTime), t.Writes),
			bad(r, t.Stale), bad(r, t.Lost), fmt.Sprintf("%d runs", t.Broken))
	}
	fmt.Fprintf(r.Stdout, "%s\n  The ticks are the mean time of an operation with an answer.\n", g)
	return term.OK, nil
}
