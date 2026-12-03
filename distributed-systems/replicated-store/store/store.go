// Package store is a replicated key-value store on the simulated network of logical-clocks: the replicas, and the clients
// that know how to talk to them. There are two ways of keeping the copies together.
//
// With quorums all replicas are equal. A client writes to all of them and is done when W have answered, and it reads
// from all of them and takes the newest of the first R answers.
//
// With a primary, one replica takes all the writes and passes them on to the others, the backups. It answers the client
// when all the backups have the write (synchronous) or at once (asynchronous). The Bully election of logical-clocks
// chooses the primary, again when it goes down.
//
// The clients write into the log of the network what they did and saw, and package history reads it there.
package store

import (
	"fmt"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/election"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

// Version says which of two values is newer: the one with the larger number, and with equal numbers the one whose writer
// has the larger number. No two writes have the same version.
type Version struct {
	Number uint64
	Writer simnet.ID
}

// Less says whether a version is older than another one.
func (v Version) Less(o Version) bool {
	return v.Number < o.Number || v.Number == o.Number && v.Writer < o.Writer
}

// Item is a value with its version. The zero Item stands for a key without a value.
type Item struct {
	Value   string
	Version Version
}

// Config describes a store. All its processes know it.
type Config struct {
	Replicas int // the first processes of the network

	// With a primary:
	Primary  bool
	Sync     bool // the primary answers a write when all the backups have it
	Anywhere bool // the clients read from any replica, and not only from the primary
	Election election.Config

	// With quorums:
	R, W      int
	Repair    bool // a client that sees an old value in an answer sends the new one there
	WriteBack bool // a read makes sure that W replicas have its value before it gives it to anybody
	// Clocks gives a write the time of the client as the number of its version. Otherwise the client asks R replicas for
	// the newest version, and takes the next number. Skew is how far each client is behind the one before it.
	Clocks bool
	Skew   simnet.Time

	Volatile bool        // a replica that crashes loses what it has
	Retry    simnet.Time // how long a process waits before it asks again
	Patience simnet.Time // how long a client waits before it gives an operation up
}

// The kinds of messages.
const (
	kindGet       = "GET"       // a client asks a replica for what it has
	kindValue     = "VALUE"     // the answer to GET and to READ
	kindPut       = "PUT"       // take this, unless you have something newer
	kindStored    = "STORED"    // the answer to PUT
	kindRead      = "READ"      // a client asks the primary for a value
	kindWrite     = "WRITE"     // a client asks the primary to write
	kindDone      = "DONE"      // the write is done
	kindElsewhere = "ELSEWHERE" // I am not the primary, and did nothing
)

type (
	get struct {
		request int
		key     string
	}
	value struct {
		request int
		key     string
		item    Item
	}
	put struct {
		request int
		key     string
		item    Item
	}
	stored struct {
		request int
		key     string
		version Version // what the replica has now
	}
	write struct {
		request    int
		key, value string
	}
	done      struct{ request int }
	elsewhere struct {
		request int
		leader  simnet.ID
	}
)

func (i Item) String() string {
	if i == (Item{}) {
		return "nothing"
	}
	return fmt.Sprintf("%s v%d", i.Value, i.Version.Number)
}

func (m get) String() string    { return m.key }
func (m value) String() string  { return m.key + "=" + m.item.String() }
func (m put) String() string    { return m.key + "=" + m.item.String() }
func (m stored) String() string { return m.key }
func (m write) String() string  { return m.key + "=" + m.value }

// replica keeps the newest value of each key that it has seen. This is all that a replica does with quorums.
type replica struct {
	*simnet.Node
	items map[string]Item
}

// Replica gives the function that makes a replica, for simnet.Network.Add.
func Replica(c Config) func(*simnet.Node) simnet.Process {
	items, requests := map[string]Item{}, map[simnet.ID]request{} // the disk
	return func(n *simnet.Node) simnet.Process {
		if c.Volatile {
			items, requests = map[string]Item{}, map[simnet.ID]request{}
		}
		r := &replica{n, items}
		if !c.Primary {
			return r
		}
		s := &server{replica: r, c: c, requests: requests, leader: election.Nobody, pushes: map[target]*simnet.Timer{}}
		s.member = election.New(n, c.Election, s.lead)
		s.member.Call()
		return s
	}
}

// keep stores a value, unless there is one at least as new.
func (r *replica) keep(key string, i Item) bool {
	if !r.items[key].Version.Less(i.Version) {
		return false
	}
	r.items[key] = i
	return true
}

// Receive answers a client.
func (r *replica) Receive(m simnet.Message) {
	switch b := m.Body.(type) {
	case get:
		r.Send(m.From, kindValue, value{b.request, b.key, r.items[b.key]})
	case put:
		r.keep(b.key, b.item)
		r.Send(m.From, kindStored, stored{b.request, b.key, r.items[b.key].Version})
	}
}
