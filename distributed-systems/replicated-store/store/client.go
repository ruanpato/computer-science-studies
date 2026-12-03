package store

import (
	"fmt"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/election"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/history"
)

// Task is an operation for a client to do.
type Task struct {
	Write      bool
	Key, Value string
	Final      bool // for history.Op
}

// Client is a process that uses the store. It does one operation at a time.
type Client interface {
	simnet.Process
	Do(t Task)
}

// Make gives the function that makes a client, for simnet.Network.Add. idle is called at the start, also after a crash,
// and whenever the client has nothing left to do.
func Make(c Config, idle func(n *simnet.Node, c Client)) func(*simnet.Node) simnet.Process {
	d := &diary{last: map[string]uint64{}}
	return func(n *simnet.Node) simnet.Process {
		base := &client{Node: n, c: c, diary: d}
		var made Client
		if c.Primary {
			p := &caller{client: base, guess: simnet.ID(c.Replicas - 1), home: simnet.ID((int(n.ID()) - c.Replicas) % c.Replicas)}
			base.begin, base.stop, made = p.begin, p.stop, p
		} else {
			q := &voter{client: base, rounds: map[int]*round{}}
			base.begin, base.stop, made = q.begin, q.stop, q
		}
		base.idle = func() {
			if idle != nil {
				idle(n, made)
			}
		}
		base.idle()
		return made
	}
}

// diary is the disk of a client. A number that was used once is never used again, not even after a crash.
type diary struct {
	operations, requests int
	last                 map[string]uint64 // the number of the last version that the client gave to a key
}

func (d *diary) request() int {
	d.requests++
	return d.requests
}

// client is what both clients share: the tasks, what goes into the log, and the end of the patience.
type client struct {
	*simnet.Node
	*diary
	c           Config
	tasks       []Task
	task        *Task // the one that is going on
	sent        bool  // a replica may have the write
	limit       *simnet.Timer
	begin, stop func()
	idle        func()
}

// Do puts an operation behind those that the client still has to do.
func (c *client) Do(t Task) {
	c.tasks = append(c.tasks, t)
	if c.task == nil {
		c.next()
	}
}

func (c *client) next() {
	if len(c.tasks) == 0 {
		c.idle()
		return
	}
	t := c.tasks[0]
	c.task, c.tasks, c.sent = &t, c.tasks[1:], false
	c.operations++
	what := "wants to read " + t.Key
	if t.Write {
		what = "wants to write " + t.Key + "=" + t.Value
	}
	c.Node.Do(what, history.Call{Number: c.operations, Write: t.Write, Key: t.Key, Value: t.Value, Final: t.Final})
	if c.c.Patience > 0 {
		c.limit = c.After(c.c.Patience, c.giveUp)
	}
	c.begin()
}

func (c *client) giveUp() {
	switch {
	case !c.task.Write:
		c.finish(history.Failed, "", fmt.Sprintf("gives up reading %s", c.task.Key))
	case c.sent:
		c.finish(history.Unknown, "", fmt.Sprintf("does not know whether %s=%s is written", c.task.Key, c.task.Value))
	default:
		c.finish(history.Failed, "", fmt.Sprintf("has not written %s=%s", c.task.Key, c.task.Value))
	}
}

// succeed ends an operation with an answer.
func (c *client) succeed(i Item) {
	if c.task.Write {
		c.finish(history.OK, "", fmt.Sprintf("has written %s=%s", c.task.Key, c.task.Value))
	} else {
		c.finish(history.OK, i.Value, fmt.Sprintf("has read %s: %s", c.task.Key, history.Show(i.Value)))
	}
}

func (c *client) finish(o history.Outcome, value, what string) {
	c.limit.Stop()
	c.stop()
	c.Node.Do(what, history.Return{Number: c.operations, Value: value, Outcome: o})
	c.task = nil
	c.next()
}

// caller is a client of a store with a primary. It asks the replica that it takes for the primary.
type caller struct {
	*client
	guess simnet.ID // the primary, as far as it knows
	home  simnet.ID // where it reads when it may read anywhere
	asked int       // the number of the last request
	again *simnet.Timer
}

func (c *caller) begin() { c.ask(c.request()) }

func (c *caller) stop() {
	c.again.Stop()
	if c.sent {
		c.guess = c.after(c.guess) // no answer came: the next operation tries another one
	}
	c.asked = 0
}

func (c *caller) after(id simnet.ID) simnet.ID { return (id + 1) % simnet.ID(c.c.Replicas) }

// ask sends a request, and what follows if there is no answer. A write that may have arrived goes to the same replica
// again, with the same number. Anywhere else it could happen twice. A read can go elsewhere.
func (c *caller) ask(number int) {
	c.asked = number
	t := c.task
	again, wait := func() { c.ask(c.request()) }, c.c.Retry
	switch {
	case t.Write:
		c.sent = true
		c.Send(c.guess, kindWrite, write{number, t.Key, t.Value})
		again = func() { c.ask(number) }
		if c.c.Sync {
			wait *= 2 // the primary asks the backups before it answers
		}
	case c.c.Anywhere:
		to := c.home
		c.home = c.after(to)
		c.Send(to, kindGet, get{number, t.Key})
	default:
		to := c.guess
		c.guess = c.after(to)
		c.Send(to, kindRead, get{number, t.Key})
	}
	c.again = c.After(wait, again)
}

// Receive takes an answer.
func (c *caller) Receive(m simnet.Message) {
	switch b := m.Body.(type) {
	case value:
		if b.request == c.asked {
			if c.c.Anywhere {
				c.home = m.From
			} else {
				c.guess = m.From
			}
			c.succeed(b.item)
		}
	case done:
		if b.request == c.asked {
			c.sent = false
			c.guess = m.From
			c.succeed(Item{})
		}
	case elsewhere:
		if b.request != c.asked {
			return
		}
		c.asked, c.sent = 0, false // this one has not done it, and never will
		c.again.Stop()
		if b.leader != election.Nobody {
			c.guess = b.leader
			c.ask(c.request())
			return
		}
		c.guess = c.after(m.From)
		c.again = c.After(c.c.Retry, func() { c.ask(c.request()) })
	}
}

// voter is a client of a store with quorums.
type voter struct {
	*client
	rounds map[int]*round
	now    *round
}

// round is a question to all the replicas, again and again until enough of them have answered.
type round struct {
	number int
	kind   string
	body   any
	need   int
	have   map[simnet.ID]Item // the answers; for a PUT only who answered counts
	enough func(*round)       // called once
	over   bool
	again  *simnet.Timer
}

func (q *voter) stop() {
	if q.now != nil {
		q.now.over = true
		q.now.again.Stop()
		q.now = nil
	}
}

func (q *voter) begin() {
	t := *q.task
	if t.Write && q.c.Clocks {
		time := max(0, q.Now()-q.c.Skew*(simnet.Time(q.ID())-simnet.Time(q.c.Replicas)))
		q.put(t, uint64(time))
		return
	}
	q.get(t.Key, func(r *round) {
		best := newest(r.have)
		if t.Write {
			q.put(t, best.Version.Number+1)
			return
		}
		holders := map[simnet.ID]Item{}
		for id, item := range r.have {
			if item == best {
				holders[id] = item
			}
		}
		if q.c.WriteBack && best != (Item{}) && len(holders) < q.c.W {
			q.store(t.Key, best, holders, best)
			return
		}
		q.succeed(best)
		q.repair(t.Key, r)
	})
}

// put writes with a version that has this number at least. It is always above the last one of this client, so that a
// write without an answer and the next one never have the same version.
func (q *voter) put(t Task, number uint64) {
	number = max(number, q.last[t.Key]+1)
	q.last[t.Key] = number
	q.sent = true
	q.store(t.Key, Item{t.Value, Version{number, q.ID()}}, map[simnet.ID]Item{}, Item{})
}

// store brings an item to W replicas, counting those that have it, and then ends the operation with a result.
func (q *voter) store(key string, i Item, have map[simnet.ID]Item, result Item) {
	number := q.request()
	q.start(&round{number: number, kind: kindPut, body: put{number, key, i}, need: q.c.W, have: have, enough: func(*round) { q.succeed(result) }})
}

func (q *voter) get(key string, enough func(*round)) {
	number := q.request()
	q.start(&round{number: number, kind: kindGet, body: get{number, key}, need: q.c.R, have: map[simnet.ID]Item{}, enough: enough})
}

func (q *voter) start(r *round) {
	q.stop()
	q.now = r
	q.rounds[r.number] = r
	q.ask(r)
}

func (q *voter) ask(r *round) {
	for id := range simnet.ID(q.c.Replicas) {
		if _, ok := r.have[id]; !ok {
			q.Send(id, r.kind, r.body)
		}
	}
	r.again = q.After(q.c.Retry, func() { q.ask(r) })
}

// Receive takes an answer. Those that come when there were enough are still good for a repair.
func (q *voter) Receive(m simnet.Message) {
	switch b := m.Body.(type) {
	case value:
		q.answer(m.From, b.request, b.item)
	case stored:
		q.answer(m.From, b.request, Item{})
	}
}

func (q *voter) answer(from simnet.ID, number int, i Item) {
	r := q.rounds[number]
	if r == nil {
		return
	}
	r.have[from] = i
	if !r.over && len(r.have) == r.need {
		q.stop()
		r.enough(r)
	} else if g, ok := r.body.(get); ok && r.over {
		q.repair(g.key, r)
	}
	if len(r.have) == q.c.Replicas {
		delete(q.rounds, number)
	}
}

// repair sends the newest value that a read has seen to the replicas that answered with an older one, and does not wait.
func (q *voter) repair(key string, r *round) {
	if !q.c.Repair {
		return
	}
	best := newest(r.have)
	for id := range simnet.ID(q.c.Replicas) {
		if item, ok := r.have[id]; ok && item.Version.Less(best.Version) {
			r.have[id] = best
			q.Send(id, kindPut, put{0, key, best})
		}
	}
}

func newest(items map[simnet.ID]Item) Item {
	var best Item
	for _, i := range items {
		if best.Version.Less(i.Version) {
			best = i
		}
	}
	return best
}
