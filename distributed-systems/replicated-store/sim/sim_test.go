package sim_test

import (
	"fmt"
	"reflect"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/sim"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/store"
)

// many plays runs with a store, half of them with a network that also loses messages.
func many(c store.Config, runs int) sim.Total {
	s := sim.Default(c)
	s.End = 2000
	t := sim.Many(s, runs/2)
	s.Seed, s.Loss = 1000, 0.15
	u := sim.Many(s, runs/2)
	t.Stale += u.Stale
	t.Lost += u.Lost
	t.Invented += u.Invented
	t.Broken += u.Broken
	return t
}

// With R + W > N, and versions that come from R replicas, no read gives an old value and no write with an answer is lost,
// whatever crashes or splits. Without it, some are. When the reads write back too, every run is linearizable.
func TestQuorums(t *testing.T) {
	for n := 1; n <= 4; n++ {
		old, lost := 0, 0
		for r := 1; r <= n; r++ {
			for w := 1; w <= n; w++ {
				c := store.Config{Replicas: n, R: r, W: w}
				plain := many(c, 40)
				if plain.Invented > 0 {
					t.Errorf("N=%d R=%d W=%d: %d values that nobody wrote", n, r, w, plain.Invented)
				}
				if r+w <= n {
					old += plain.Stale
					lost += plain.Lost
					continue
				}
				if plain.Stale+plain.Lost > 0 {
					t.Errorf("N=%d R=%d W=%d: %d old values and %d lost writes", n, r, w, plain.Stale, plain.Lost)
				}
				c.Repair = true
				if repair := many(c, 20); repair.Stale+repair.Lost+repair.Invented > 0 {
					t.Errorf("N=%d R=%d W=%d, repair: %+v", n, r, w, repair)
				}
				c.WriteBack = true
				if back := many(c, 40); back.Broken > 0 {
					t.Errorf("N=%d R=%d W=%d, write-back: %d runs are not linearizable", n, r, w, back.Broken)
				}
			}
		}
		if n > 1 && (old == 0 || lost == 0) {
			t.Errorf("N=%d: where R + W is not above N, %d old values and %d lost writes", n, old, lost)
		}
	}
}

// R + W > N alone does not make a store linearizable.
func TestQuorumsWithoutWriteBack(t *testing.T) {
	if plain := many(store.Config{R: 2, W: 2}, 200); plain.Broken == 0 {
		t.Error("all the runs were linearizable")
	}
}

// The promise of R + W > N needs replicas that remember and versions that grow.
func TestWhatTheQuorumsNeed(t *testing.T) {
	for name, c := range map[string]struct {
		store store.Config
		bad   bool
	}{
		"replicas that forget": {store.Config{R: 2, W: 2, Volatile: true}, true},
		"clocks that agree":    {store.Config{R: 2, W: 2, Clocks: true}, false},
		"clocks that do not":   {store.Config{R: 2, W: 2, Clocks: true, Skew: 50}, true},
	} {
		if got := many(c.store, 100); (got.Stale > 0) != c.bad {
			t.Errorf("%s: %d old values", name, got.Stale)
		}
	}
}

// A primary that waits for all the backups loses no write and gives no old value, not even when a backup answers the
// read, or when the election gives two primaries. One that does not wait does both.
func TestPrimary(t *testing.T) {
	for n := 1; n <= 4; n++ {
		for _, anywhere := range []bool{false, true} {
			if sync := many(store.Config{Replicas: n, Primary: true, Sync: true, Anywhere: anywhere}, 100); sync.Stale+sync.Lost+sync.Invented > 0 {
				t.Errorf("N=%d, sync, anywhere %v: %+v", n, anywhere, sync)
			}
			async := many(store.Config{Replicas: n, Primary: true, Anywhere: anywhere}, 100)
			if async.Invented > 0 || (async.Stale > 0) != (n > 1) {
				t.Errorf("N=%d, async, anywhere %v: %+v", n, anywhere, async)
			}
		}
	}
	if async := many(store.Config{Primary: true}, 300); async.Lost == 0 {
		t.Error("an asynchronous primary lost nothing")
	}
}

// When the trouble is over, all the replicas of a store with a primary have the same values.
func TestPrimaryConverges(t *testing.T) {
	for seed := range uint64(300) {
		s := sim.Default(store.Config{Replicas: 4, Primary: true, Sync: seed%2 == 0})
		s.Seed, s.Loss, s.End = seed, 0.2, 1500
		w := sim.Play(s).Network
		have := map[string]string{} // what each replica said last to the auditor about each key
		for _, e := range w.Log {
			if e.Kind == simnet.Receive && e.Message.Kind == "VALUE" && w.Name(e.Node) == sim.Auditor {
				item := fmt.Sprint(e.Message.Body)
				key := item[:1]
				if have[key] == "" {
					have[key] = item
				} else if have[key] != item {
					t.Fatalf("seed %d: %s at one replica, and %s at %s", seed, have[key], item, w.Name(e.Message.From))
				}
			}
		}
		if len(have) != s.Keys {
			t.Fatalf("seed %d: the auditor has seen %v", seed, have)
		}
	}
}

// Without trouble every operation has an answer, and a primary that does not wait gives no old values either when the
// clients read there.
func TestCalm(t *testing.T) {
	for _, c := range []store.Config{{R: 2, W: 2}, {R: 1, W: 3}, {R: 3, W: 2, WriteBack: true}, {R: 2, W: 3, WriteBack: true}, {Primary: true}, {Primary: true, Sync: true}, {Primary: true, Sync: true, Anywhere: true}} {
		s := sim.Default(c)
		s.Crashes, s.Splits = 0, 0
		got := sim.Many(s, 20)
		if got.Reads != got.AllReads || got.Writes != got.AllWrites || got.Broken > 0 || got.Reads < 500 || got.Writes < 500 {
			t.Errorf("%+v: %+v", c, got)
		}
	}
}

// With one replica of three gone for good, two votes are still there, and so is a primary for the reads. A primary that
// waits for all the backups takes no write.
func TestOneReplicaIsDown(t *testing.T) {
	for _, c := range []struct {
		store         store.Config
		reads, writes bool // all have an answer, or none
	}{
		{store.Config{R: 2, W: 2}, true, true}, {store.Config{R: 1, W: 3}, true, false}, {store.Config{R: 3, W: 1}, false, false},
		{store.Config{Primary: true}, true, true}, {store.Config{Primary: true, Sync: true}, true, false},
	} {
		for down := range simnet.ID(3) {
			s := sim.Default(c.store)
			w, clients := sim.New(s, nil)
			w.At(5, func() { w.Crash(down) })
			w.At(500, func() { clients[0].Do(store.Task{Key: "x"}) }) // a client has to find the new primary first
			for i := range 10 {
				w.At(simnet.Time(1000+400*i), func() {
					clients[0].Do(store.Task{Write: true, Key: "x", Value: fmt.Sprint(i)})
					clients[1].Do(store.Task{Key: "x"})
				})
			}
			w.Run(6000)
			r := sim.Settle(w, clients, s, []string{"x"}).Report
			reads, writes := 0, 0
			if c.reads {
				reads = 11
			}
			if c.writes {
				writes = 10
			}
			if r.Reads != reads || r.Writes != writes {
				t.Errorf("%+v without r%d: %d reads and %d writes", c.store, down+1, r.Reads, r.Writes)
			}
		}
	}
}

// A write happens once, also when its answer gets lost, or the primary crashes after it: the versions count the writes.
func TestOnce(t *testing.T) {
	again := 0
	for seed := range uint64(200) {
		s := sim.Default(store.Config{Replicas: 1, Primary: true})
		s.Seed, s.Loss, s.Clients = seed, 0.3, sim.Names[:1]
		w, clients := sim.New(s, nil)
		for i := range 10 {
			at := simnet.Time(200 * i)
			w.At(at+simnet.Time(seed%40), func() { w.Crash(0) })
			w.At(at+45, func() { w.Restart(0) })
			w.At(at, func() { clients[0].Do(store.Task{Write: true, Key: "x", Value: fmt.Sprint(i)}) })
		}
		w.Run(5000)
		r := sim.Settle(w, clients, s, []string{"x"})
		done := 0
		for _, o := range r.Ops {
			if o.Write && o.Outcome == 1 {
				done++
			}
		}
		sent := 0
		last := ""
		for _, e := range w.Log {
			if e.Kind == simnet.Receive && e.Message.Kind == "WRITE" {
				sent++
			}
			if e.Kind == simnet.Receive && e.Message.Kind == "VALUE" {
				last = w.String(e)
			}
		}
		if sent > 10 {
			again++
		}
		if done == 10 && !strings.Contains(last, "x=9 v10 ") {
			t.Fatalf("seed %d: after ten writes, %s", seed, last)
		}
	}
	if again < 50 {
		t.Errorf("a write came twice in %d runs only", again)
	}
}

// When nothing goes wrong, an operation takes a known number of messages.
func TestMessages(t *testing.T) {
	for n := 1; n <= 5; n++ {
		for _, c := range []struct {
			store       store.Config
			write, read int
		}{
			{store.Config{R: 1, W: n}, 4 * n, 2 * n},
			{store.Config{R: n, W: n, Repair: true, WriteBack: true}, 4 * n, 2 * n},
			{store.Config{R: 1, W: n, WriteBack: true}, 4 * n, 4*n - 2}, // all but the one whose answer came first
			{store.Config{R: n, W: 1, Clocks: true}, 2 * n, 2 * n},
			{store.Config{Primary: true}, 2 * n, 2},
			{store.Config{Primary: true, Sync: true}, 2 * n, 2},
			{store.Config{Primary: true, Sync: true, Anywhere: true}, 2 * n, 2},
		} {
			c.store.Replicas = n
			s := sim.Default(c.store)
			w, clients := sim.New(s, nil)
			count := func() int {
				sent := 0
				for _, e := range w.Log {
					if e.Kind == simnet.Send && (e.Message.Kind == "WRITE" || e.Message.Kind == "DONE" || e.Message.Kind == "READ" || e.Message.Kind == "GET" || e.Message.Kind == "VALUE" || e.Message.Kind == "PUT" || e.Message.Kind == "STORED") {
						sent++
					}
				}
				return sent
			}
			w.Run(400)
			clients[0].Do(store.Task{Write: true, Key: "x", Value: "soup"})
			w.Run(700)
			write := count()
			clients[1].Do(store.Task{Key: "x"})
			w.Run(1000)
			if read := count() - write; write != c.write || read != c.read {
				t.Errorf("%+v: a write takes %d messages and a read %d; want %d and %d", c.store, write, read, c.write, c.read)
			}
		}
	}
}

// The same seed gives the same run, and another seed another one.
func TestSeed(t *testing.T) {
	s := sim.Default(store.Config{R: 2, W: 2, Repair: true})
	a, b := sim.Play(s), sim.Play(s)
	s.Seed++
	if !reflect.DeepEqual(a.Ops, b.Ops) || reflect.DeepEqual(a.Ops, sim.Play(s).Ops) {
		t.Error("the seed does not make the run")
	}
	if x, y := sim.Many(s, 30), sim.Many(s, 30); x != y || x.Runs != 30 {
		t.Errorf("%+v and %+v", x, y)
	}
}
