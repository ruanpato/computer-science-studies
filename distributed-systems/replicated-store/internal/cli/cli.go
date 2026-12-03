// Package cli is the replicas command: it plays a replicated store with clients and failures, prints what the clients
// did and saw, and says which promises the store has kept.
package cli

import (
	"flag"
	"fmt"
	"slices"
	"strings"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/clock"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/diagram"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/election"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/script"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/term"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/history"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/sim"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/store"
)

const usage = `replicas: a key-value store with copies, the failures that tear them apart, and a check of what its clients saw

Usage: replicas COMMAND [FLAGS] [EVENTS]

  run          one run: what each client did and saw, and which promises were kept
  sweep        every choice of R and W, in many random runs: which of them give old values
  compare      primary and quorums side by side: answers, old values, lost writes and time
  check        checks a history that you write yourself, as in alice:x=soup@3-9 bob:x?soup@12-15
  demo         a scripted tour, without input
  help         this text; COMMAND --help lists the flags of a command and the events

Without events, run lets clients read and write at random while replicas crash and the network splits, from a seed.
--no-color, or the NO_COLOR variable, turns the colours off.
`

// App is the program.
var App = &term.App{Name: "replicas", Usage: usage, Commands: map[string]func(*term.Run, []string) (int, error){
	"run": play, "sweep": sweep, "compare": compare, "check": check,
}}

func init() { App.Scenes = scenes }

// The kinds of stores, as --store names them.
const (
	quorum = "quorum"
	first  = "sync"
	later  = "async"
)

// settings has the flags that describe a store, and those that describe what happens to it.
type settings struct {
	f                                              *flag.FlagSet
	kind                                           *string
	n, r, w, skew, clients, keys, crashes, splits  *int
	repair, writeBack, clocks, anywhere, forgetful *bool
	loss                                           *float64
	seed                                           *uint64
	end                                            *int64
	delay                                          script.Delay
}

func storeFlags(f *flag.FlagSet, s *settings) {
	s.kind = f.String("store", quorum, "`kind` of store: quorum, sync or async (a primary, which waits for the backups or not)")
	s.r = f.Int("r", 2, "quorum: `number` of replicas whose answers a read waits for")
	s.w = f.Int("w", 2, "quorum: `number` of replicas that must have a write before it is done")
	s.repair = f.Bool("repair", false, "quorum: a client that sees an old value sends the new one there")
	s.writeBack = f.Bool("write-back", false, "quorum: a read brings its value to W replicas before it is done")
	s.anywhere = f.Bool("anywhere", false, "sync, async: the clients read from any replica, and not from the primary")
}

func worldFlags(f *flag.FlagSet) *settings {
	s := &settings{f: f, delay: script.Delay{Least: 5, Most: 20}}
	s.n = f.Int("n", 3, "`number` of replicas")
	s.clocks = f.Bool("clocks", false, "quorum: a version is the time on the clock of the client")
	s.skew = f.Int("skew", 0, "`ticks` that the clock of each client is behind the one before it, with --clocks")
	s.forgetful = f.Bool("forgetful", false, "a replica that crashes loses what it has")
	s.clients = f.Int("clients", 4, "`number` of clients")
	s.keys = f.Int("keys", 2, "`number` of keys")
	s.crashes = f.Int("crashes", 4, "`number` of crashes of replicas, each for 100 to 600 ticks")
	s.splits = f.Int("splits", 3, "`number` of times that the network splits in two, each for 100 to 600 ticks")
	s.loss = f.Float64("loss", 0, "`part` of the messages that get lost")
	s.seed = f.Uint64("seed", 1, "seed (`number`)")
	s.end = f.Int64("until", 3000, "`tick` at which the clients stop")
	f.Var(&s.delay, "delay", "`least-most` ticks that a message takes")
	return s
}

// setup checks the flags. names has the clients of a script, or nil.
func (s *settings) setup(names []string) (sim.Setup, error) {
	if *s.n < 1 || *s.n > 9 {
		return sim.Setup{}, term.Wrong("there may be from 1 to 9 replicas")
	}
	c := store.Config{Replicas: *s.n, Clocks: *s.clocks, Skew: simnet.Time(*s.skew), Volatile: *s.forgetful}
	if s.kind != nil {
		switch *s.kind {
		case quorum:
			c.R, c.W, c.Repair, c.WriteBack = *s.r, *s.w, *s.repair, *s.writeBack
			if c.R < 1 || c.R > *s.n || c.W < 1 || c.W > *s.n {
				return sim.Setup{}, term.Wrong("R and W are from 1 to the number of replicas, %d", *s.n)
			}
		case first, later:
			c.Primary, c.Sync, c.Anywhere = true, *s.kind == first, *s.anywhere
		default:
			return sim.Setup{}, term.Wrong("there is no store %q; there are quorum, sync and async", *s.kind)
		}
		var wrong error
		s.f.Visit(func(v *flag.Flag) {
			if slices.Contains([]string{"r", "w", "repair", "write-back", "clocks", "skew"}, v.Name) && c.Primary {
				wrong = term.Wrong("--%s is for --store quorum", v.Name)
			}
			if v.Name == "anywhere" && !c.Primary {
				wrong = term.Wrong("--anywhere is for --store sync and async; quorums read from everywhere")
			}
		})
		if wrong != nil {
			return sim.Setup{}, wrong
		}
	}
	if *s.skew < 0 || *s.skew > 10000 || *s.skew > 0 && !*s.clocks {
		return sim.Setup{}, term.Wrong("--skew is up to 10000 ticks, and goes with --clocks")
	}
	if *s.loss < 0 || *s.loss > 0.9 {
		return sim.Setup{}, term.Wrong("the part of the messages that get lost is from 0 to 0.9")
	}
	if s.delay.Most > 1000 {
		return sim.Setup{}, term.Wrong("a message takes up to 1000 ticks")
	}
	x := sim.Default(c)
	x.Seed, x.Loss, x.MinDelay, x.MaxDelay = *s.seed, *s.loss, s.delay.Least, s.delay.Most
	if names != nil {
		x.Clients = names
		return x, nil
	}
	if *s.clients < 1 || *s.clients > len(sim.Names) || *s.keys < 1 || *s.keys > 3 || *s.end < 1 || *s.end > 5000 {
		return sim.Setup{}, term.Wrong("there may be from 1 to %d clients, 1 to 3 keys and 1 to 5000 ticks", len(sim.Names))
	}
	if *s.crashes < 0 || *s.crashes > 100 || *s.splits < 0 || *s.splits > 100 {
		return sim.Setup{}, term.Wrong("there may be up to 100 crashes and 100 splits")
	}
	x.Clients, x.Keys, x.Crashes, x.Splits, x.End = sim.Names[:*s.clients], *s.keys, *s.crashes, *s.splits, simnet.Time(*s.end)
	return x, nil
}

const events = `The events of a script, in which messages take 5 ticks unless --delay says something else:

  write:CLIENT:KEY=VALUE@TIME    the client writes
  read:CLIENT:KEY@TIME           the client reads
` + script.Common + `
The replicas are r1, r2 and so on, and everybody else is a client. At the end the network is whole again, all the replicas
start, and an auditor reads every key from all of them.
`

func play(r *term.Run, args []string) (int, error) {
	f := r.Flags("run", " [EVENTS]", "what the clients did and saw, and which promises were kept", events)
	s := worldFlags(f)
	storeFlags(f, s)
	log := f.Bool("log", false, "show every message too")
	words, err := term.Parse(f, args, 0, -1)
	if err != nil {
		return term.OK, err
	}
	var result sim.Result
	if len(words) == 0 {
		x, err := s.setup(nil)
		if err != nil {
			return term.Error, err
		}
		result = sim.Play(x)
	} else if result, err = s.script(words); err != nil {
		return term.Error, err
	}
	if *log {
		last := simnet.Time(0)
		for _, o := range result.Ops {
			if !o.Final {
				last = max(last, o.Start)
				if o.Outcome != history.Unknown {
					last = max(last, o.End)
				}
			}
		}
		w := result.Network
		hide := func(e simnet.Event) bool {
			return e.Time > last || e.Message.Kind == election.KindHeartbeat
		}
		// The auditor, who comes after that, is the last process, and has no lane.
		fmt.Fprintln(r.Stdout, diagram.Timeline(w, &clock.History{Names: w.Names()[:w.Len()-1]}, diagram.Options{Hide: hide, Paint: r.Paint}))
	}
	return judge(r, result.Ops, len(words) > 0), nil
}

// script plays the events of somebody who knows what should happen.
func (s *settings) script(words []string) (sim.Result, error) {
	var none sim.Result
	steps, err := script.Parse(words, map[string]script.Verb{"write": {Who: 1, What: true}, "read": {Who: 1, What: true}})
	if err != nil {
		return none, term.Wrong("%w", err)
	}
	var clients, keys []string
	for i, step := range steps {
		key, value, _ := strings.Cut(step.What, "=")
		switch {
		case step.Verb == "write" && (key == "" || value == ""):
			return none, term.Wrong("%s: a write is like write:alice:x=soup@10", words[i])
		case step.Verb == "read" && strings.Contains(step.What, "="):
			return none, term.Wrong("%s: a read is like read:bob:x@10", words[i])
		}
		if step.What != "" && !slices.Contains(keys, key) {
			keys = append(keys, key)
		}
	}
	for _, name := range script.Cast(steps) {
		if name == sim.Auditor {
			return none, term.Wrong("the auditor only comes at the end")
		}
		if len(name) < 2 || name[0] != 'r' || strings.Trim(name[1:], "0123456789") != "" {
			clients = append(clients, name)
		}
	}
	given := false
	s.f.Visit(func(v *flag.Flag) {
		if slices.Contains([]string{"clients", "keys", "crashes", "splits", "until"}, v.Name) && err == nil {
			err = term.Wrong("--%s is for a run without events", v.Name)
		}
		given = given || v.Name == "delay"
	})
	if err != nil {
		return none, err
	}
	if !given {
		s.delay = script.Delay{Least: 5, Most: 5}
	}
	if clients == nil {
		return none, term.Wrong("no client does anything; there are write:alice:x=soup@10 and read:bob:x@30")
	}
	x, err := s.setup(clients)
	if err != nil {
		return none, err
	}
	w, made := sim.New(x, nil)
	find := func(name string) simnet.ID { return simnet.ID(slices.Index(w.Names(), name)) }
	err = script.Play(w, steps, find, func(step script.Step, who []simnet.ID) {
		key, value, _ := strings.Cut(step.What, "=")
		made[int(who[0])-x.Store.Replicas].Do(store.Task{Write: step.Verb == "write", Key: key, Value: value})
	})
	if err != nil {
		return none, term.Wrong("%w", err)
	}
	_, last := script.Span(steps)
	if last > 10000 {
		return none, term.Wrong("a script has up to 10000 ticks")
	}
	w.Run(last)
	for busy(w) {
		w.Run(w.Now() + 10)
	}
	return sim.Settle(w, made, x, keys), nil
}

// busy says whether a client that is up still waits for an answer.
func busy(w *simnet.Network) bool {
	open := map[simnet.ID]bool{}
	for _, e := range w.Log {
		switch e.Data.(type) {
		case history.Call:
			open[e.Node] = true
		case history.Return:
			delete(open, e.Node)
		}
	}
	for id := range open {
		if w.Up(id) {
			return true
		}
	}
	return false
}

func check(r *term.Run, args []string) (int, error) {
	f := r.Flags("check", " OPERATIONS", "could one store without copies have given these answers?", `An operation is one of these, where FROM and TO are the times at which it began and had its answer:

  CLIENT:KEY=VALUE@FROM-TO       a write
  CLIENT:KEY=VALUE@FROM          a write without an answer
  CLIENT:KEY?VALUE@FROM-TO       a read that gave this value
  CLIENT:KEY?@FROM-TO            a read that found nothing
`)
	words, err := term.Parse(f, args, 1, 200)
	if err != nil {
		return term.OK, err
	}
	var ops []history.Op
	for _, word := range words {
		o, err := history.Parse(word)
		if err != nil {
			return term.Error, term.Wrong("%w", err)
		}
		ops = append(ops, o)
	}
	slices.SortStableFunc(ops, func(a, b history.Op) int { return int(a.Start - b.Start) })
	return judge(r, ops, true), nil
}
