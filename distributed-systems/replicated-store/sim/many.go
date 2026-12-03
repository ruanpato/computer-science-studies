package sim

import (
	"runtime"
	"runtime/debug"
	"sync"
	"sync/atomic"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/history"
)

// Total adds up many runs.
type Total struct {
	Runs                int
	Reads, Writes       int // with an answer
	AllReads, AllWrites int
	Stale, Lost         int
	Invented            int
	StaleRuns, LostRuns int
	Broken              int         // runs that are not linearizable
	ReadTime, WriteTime simnet.Time // of those with an answer
}

// Many plays runs with the seeds from s.Seed on. They are independent, so that several go on at the same time, and the
// numbers do not depend on how.
func Many(s Setup, runs int) Total {
	// A run is small and leaves only garbage, and collecting it often takes longer than the runs.
	defer debug.SetGCPercent(debug.SetGCPercent(800))
	results := make([]Total, runs)
	var next atomic.Int64
	var wait sync.WaitGroup
	for range min(runs, runtime.GOMAXPROCS(0), 8) {
		wait.Go(func() {
			for i := next.Add(1) - 1; i < int64(runs); i = next.Add(1) - 1 {
				one := s
				one.Seed += uint64(i)
				results[i] = Play(one).total()
			}
		})
	}
	wait.Wait()
	var t Total
	for _, r := range results {
		t.Runs += r.Runs
		t.Reads += r.Reads
		t.Writes += r.Writes
		t.AllReads += r.AllReads
		t.AllWrites += r.AllWrites
		t.Stale += r.Stale
		t.Lost += r.Lost
		t.Invented += r.Invented
		t.StaleRuns += r.StaleRuns
		t.LostRuns += r.LostRuns
		t.Broken += r.Broken
		t.ReadTime += r.ReadTime
		t.WriteTime += r.WriteTime
	}
	return t
}

func (r Result) total() Total {
	c := r.Report
	t := Total{Runs: 1, Reads: c.Reads, Writes: c.Writes, AllReads: c.AllReads, AllWrites: c.AllWrites,
		Stale: len(c.Stale), Lost: len(c.Lost), Invented: len(c.Invented)}
	for _, o := range r.Ops {
		switch {
		case o.Outcome != history.OK || o.Final:
		case o.Write:
			t.WriteTime += o.End - o.Start
		default:
			t.ReadTime += o.End - o.Start
		}
	}
	t.StaleRuns, t.LostRuns = min(t.Stale, 1), min(t.Lost, 1)
	if !r.Linear {
		t.Broken = 1
	}
	return t
}
