package broker

import (
	"fmt"
	"net"
	"slices"
	"strings"
	"testing"
	"testing/synctest"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
)

// A message goes to everybody whose filter matches, once, and to nobody else.
func TestDelivery(t *testing.T) {
	bubble(t, Options{}, func(t *testing.T, b *testBroker) {
		exact, one, all, other, sender := b.connect("exact"), b.connect("one"), b.connect("all"), b.connect("other"), b.connect("sender")
		exact.subscribe(1, 0, "spa/pool/heat")
		one.subscribe(2, 0, "spa/+/heat")
		all.subscribe(3, 0, "#")
		other.subscribe(4, 0, "spa/pool", "spa/pool/noise")
		exact.wants("SUBACK id=1 granted=0")
		one.wants("SUBACK id=2 granted=0")
		all.wants("SUBACK id=3 granted=0")
		other.wants("SUBACK id=4 granted=0 granted=0")

		sender.publish(0, 0, "spa/pool/heat", "38")
		for _, p := range []*peer{exact, one, all} {
			p.wants("PUBLISH spa/pool/heat qos=0 (2 bytes) 38")
		}
		other.wants()
		sender.wants()

		exact.send(&packet.Unsubscribe{ID: 5, Filters: []string{"spa/pool/heat", "never/asked"}})
		exact.wants("UNSUBACK id=5")
		sender.publish(0, 0, "spa/pool/heat", "39")
		exact.wants()
		one.wants("PUBLISH spa/pool/heat qos=0 (2 bytes) 39")
	})
}

// The QoS of a delivery is the lower of those of the message and of the subscription, and with several
// filters that match a client gets one copy with the highest. A request for QoS 2 is granted 1.
func TestQoS(t *testing.T) {
	bubble(t, Options{}, func(t *testing.T, b *testBroker) {
		s, sender := b.connect("s"), b.connect("sender")
		s.subscribe(1, 0, "a/#")
		s.subscribe(2, 2, "a/b")
		s.wants("SUBACK id=1 granted=0", "SUBACK id=2 granted=1")
		sender.publish(1, 7, "a/b", "x")
		sender.wants("PUBACK id=7")
		s.wants("PUBLISH a/b qos=1 id=1 (1 bytes) x")
		sender.publish(1, 8, "a/c", "y")
		s.wants("PUBLISH a/c qos=0 (1 bytes) y")
		sender.publish(0, 0, "a/b", "z")
		s.wants("PUBLISH a/b qos=0 (1 bytes) z")
		s.subscribe(3, 1, "a/#") // the other way round: now the filter with the wildcard has the higher QoS
		s.subscribe(4, 0, "a/b")
		s.wants("SUBACK id=3 granted=1", "SUBACK id=4 granted=0")
		sender.publish(1, 9, "a/b", "w")
		s.wants("PUBLISH a/b qos=1 id=2 (1 bytes) w")
	})
}

// A message with QoS 1 is sent again every five seconds, with the same identifier and DUP, until the PUBACK.
func TestRetransmission(t *testing.T) {
	bubble(t, Options{Retry: 5 * time.Second}, func(t *testing.T, b *testBroker) {
		s, sender := b.connect("s"), b.connect("sender")
		s.subscribe(1, 1, "a")
		s.take()
		sender.publish(1, 7, "a", "x")
		time.Sleep(12 * time.Second)
		got := s.arrivals()
		want := []time.Duration{0, 5 * time.Second, 10 * time.Second}
		if len(got) != len(want) {
			t.Fatalf("%d packets came, want %d", len(got), len(want))
		}
		for i, a := range got {
			p, ok := a.p.(*packet.Publish)
			if !ok || a.at != want[i] || p.ID != 1 || p.Dup != (i > 0) {
				t.Errorf("after %v came %v; want identifier 1 after %v, with DUP from the second on", a.at, a.p, want[i])
			}
		}
		s.send(&packet.Puback{ID: 1})
		time.Sleep(time.Hour)
		s.wants()
		if c := b.Counters(); c.Sent != 3 || c.Resent != 2 || c.Received != 1 {
			t.Errorf("the counters are %+v", c)
		}
	})
}

// With Retry turned off, only a new connection brings an unacknowledged message back.
func TestNoTimer(t *testing.T) {
	bubble(t, Options{Retry: -1}, func(t *testing.T, b *testBroker) {
		s, sender := b.connect("s", keep), b.connect("sender")
		s.subscribe(1, 1, "a")
		s.take()
		sender.publish(1, 7, "a", "x")
		time.Sleep(time.Hour)
		s.wants("PUBLISH a qos=1 id=1 (1 bytes) x")
		s.nc.Close()
		s = b.dial()
		s.send(&packet.Connect{ClientID: "s"})
		s.wants("CONNACK accepted session-present=1", "PUBLISH a qos=1 id=1 DUP (1 bytes) x")
	})
}

// A client that asked to keep its session finds it again: what it did not acknowledge, in the same order and
// with the same identifiers, and then what came with QoS 1 while it was away.
func TestSessionIsKept(t *testing.T) {
	bubble(t, Options{}, func(t *testing.T, b *testBroker) {
		s, sender := b.connect("s", keep), b.connect("sender")
		s.subscribe(1, 1, "a")
		s.take()
		for i, payload := range []string{"one", "two", "three"} {
			sender.publish(1, uint16(i+1), "a", payload)
		}
		s.take()
		s.send(&packet.Puback{ID: 2})
		s.nc.Close()
		synctest.Wait()
		sender.publish(1, 4, "a", "four")
		sender.publish(0, 0, "a", "nobody is there for this one")
		synctest.Wait()

		s = b.dial()
		s.send(&packet.Connect{ClientID: "s"})
		s.wants("CONNACK accepted session-present=1",
			"PUBLISH a qos=1 id=1 DUP (3 bytes) one",
			"PUBLISH a qos=1 id=3 DUP (5 bytes) three",
			"PUBLISH a qos=1 id=4 (4 bytes) four")

		s.nc.Close()
		synctest.Wait()
		s = b.dial()
		s.send(&packet.Connect{ClientID: "s", Clean: true})
		s.wants("CONNACK accepted session-present=0")
		sender.publish(1, 5, "a", "five")
		s.wants()
		if c := b.Counters(); c.Sessions != 2 || c.Filters != 0 {
			t.Errorf("a clean session left something behind: %+v", c)
		}
	})
}

// What was in the queue when a client went away waits for it with QoS 1, and is gone with QoS 0.
func TestQueueOfAClientThatLeaves(t *testing.T) {
	bubble(t, Options{}, func(t *testing.T, b *testBroker) {
		s, sender := b.stalled(), b.connect("sender")
		s.send(&packet.Connect{ClientID: "s"})
		s.nc.Read(make([]byte, 4)) // the CONNACK
		s.subscribe(1, 1, "a")
		s.nc.Read(make([]byte, 5))                           // the SUBACK
		sender.publish(1, 1, "a", strings.Repeat("x", 5000)) // larger than a buffer, so the writer stops here
		synctest.Wait()
		sender.publish(0, 0, "a", "zero")
		sender.publish(1, 2, "a", "one")
		synctest.Wait()
		s.nc.Close()
		synctest.Wait()
		s = b.dial()
		s.send(&packet.Connect{ClientID: "s"})
		got := s.take()
		if len(got) != 3 || !strings.HasPrefix(got[1], "PUBLISH a qos=1 id=1 DUP (5000 bytes)") || got[2] != "PUBLISH a qos=1 id=2 (3 bytes) one" {
			t.Errorf("got %d packets, the last %.60q", len(got), got[len(got)-1])
		}
	})
}

// A message that comes between the end of a connection and the moment when the session notices is not spent on that connection: the
// next one gets it as a new message.
func TestEndedConnectionGetsNothing(t *testing.T) {
	b := New(Options{})
	connection := func() *conn {
		here, _ := net.Pipe()
		return newConn(b, here)
	}
	first, second := connection(), connection()
	s := &session{b: b, id: "s"}
	s.attach(first)
	first.close(errDisconnect)
	s.add(&message{topic: "a", qos: 1}, 1, false)
	if p, _, ok := s.next(first); ok || p != nil {
		t.Errorf("the ended connection got %v", p)
	}
	s.detach(first)
	s.attach(second)
	if p, _, ok := s.next(second); !ok || p == nil || p.Dup {
		t.Errorf("the next connection got %v", p)
	}
}

// At most Window messages wait for a PUBACK at a time. A QoS 0 message does not wait for them.
func TestWindow(t *testing.T) {
	bubble(t, Options{Window: 2}, func(t *testing.T, b *testBroker) {
		s, sender := b.connect("s"), b.connect("sender")
		s.subscribe(1, 1, "a")
		s.take()
		for i := range 4 {
			sender.publish(1, uint16(i+1), "a", fmt.Sprint(i))
		}
		sender.publish(0, 0, "a", "x")
		s.wants("PUBLISH a qos=1 id=1 (1 bytes) 0", "PUBLISH a qos=1 id=2 (1 bytes) 1", "PUBLISH a qos=0 (1 bytes) x")
		s.send(&packet.Puback{ID: 2})
		s.wants("PUBLISH a qos=1 id=3 (1 bytes) 2")
		s.send(&packet.Puback{ID: 99}, &packet.Puback{ID: 2})
		s.wants()
		s.send(&packet.Puback{ID: 1})
		s.wants("PUBLISH a qos=1 id=4 (1 bytes) 3")
	})
}

// Identifiers start again after 65535 and jump over those that are in use.
func TestIdentifiersGoRound(t *testing.T) {
	bubble(t, Options{Window: 3}, func(t *testing.T, b *testBroker) {
		s, sender := b.connect("s"), b.connect("sender")
		s.subscribe(1, 1, "a")
		s.take()
		sender.publish(1, 1, "a", "the first")
		s.take()
		session := b.sessions["s"]
		session.mu.Lock()
		session.lastID = 65534
		session.mu.Unlock()
		sender.publish(1, 2, "a", "x")
		sender.publish(1, 3, "a", "y")
		s.wants("PUBLISH a qos=1 id=65535 (1 bytes) x", "PUBLISH a qos=1 id=2 (1 bytes) y")
	})
}

// A retained message waits for new subscribers, who see it marked; an empty one erases it.
func TestRetained(t *testing.T) {
	bubble(t, Options{}, func(t *testing.T, b *testBroker) {
		early, sender := b.connect("early"), b.connect("sender")
		early.subscribe(1, 1, "spa/#")
		early.take()
		sender.retain("spa/pool", "old")
		sender.send(&packet.Publish{Topic: "spa/pool", Payload: []byte("open"), QoS: 1, ID: 9, Retain: true})
		sender.retain("spa/bath", "closed")
		sender.publish(0, 0, "spa/pool", "not kept")
		early.wants("PUBLISH spa/pool qos=0 (3 bytes) old", "PUBLISH spa/pool qos=1 id=1 (4 bytes) open",
			"PUBLISH spa/bath qos=0 (6 bytes) closed", "PUBLISH spa/pool qos=0 (8 bytes) not kept")

		late := b.connect("late")
		late.subscribe(1, 1, "spa/+")
		kept := []string{"PUBLISH spa/bath qos=0 RETAIN (6 bytes) closed", "PUBLISH spa/pool qos=1 id=1 RETAIN (4 bytes) open"}
		late.wants(append([]string{"SUBACK id=1 granted=1"}, kept...)...)
		late.send(&packet.Puback{ID: 1})
		late.subscribe(2, 0, "spa/+") // the same filter again brings them again, with the new QoS
		late.wants("SUBACK id=2 granted=0", kept[0], "PUBLISH spa/pool qos=0 RETAIN (4 bytes) open")

		sender.retain("spa/pool", "")
		late.wants("PUBLISH spa/pool qos=0 (0 bytes) ")
		later := b.connect("later")
		later.subscribe(1, 0, "spa/pool")
		later.wants("SUBACK id=1 granted=0")
		if c := b.Counters(); c.Retained != 1 {
			t.Errorf("%d retained messages, want 1", c.Retained)
		}
	})
}

// The will is published for each way to go away but DISCONNECT.
func TestWill(t *testing.T) {
	for _, c := range []struct {
		name  string
		leave func(b *testBroker, p *peer)
		after time.Duration
		want  bool
	}{
		{"says goodbye", func(b *testBroker, p *peer) { p.send(&packet.Disconnect{}) }, 0, false},
		{"breaks", func(b *testBroker, p *peer) { p.nc.Close() }, 0, true},
		{"breaks in the middle of a packet", func(b *testBroker, p *peer) { p.raw("\x30\x50\x00\x03a/b"); p.nc.Close() }, 0, true},
		{"breaks a rule", func(b *testBroker, p *peer) { p.raw("\x30\x04\x00\x01+x") }, 0, true},
		{"falls silent", func(b *testBroker, p *peer) {}, 15 * time.Second, true},
		{"stops in the middle of a packet", func(b *testBroker, p *peer) { p.raw("\x30") }, 3 * time.Second, true},
		{"connects again", func(b *testBroker, p *peer) { b.connect("otter") }, 0, true},
	} {
		t.Run(c.name, func(t *testing.T) {
			bubble(t, Options{Patience: 3 * time.Second}, func(t *testing.T, b *testBroker) {
				watcher := b.connect("watcher")
				watcher.subscribe(1, 1, "status/#")
				watcher.take()
				otter := b.connect("otter", will, func(c *packet.Connect) { c.KeepAlive = 10 })
				c.leave(b, otter)
				time.Sleep(2 * time.Minute)
				got := watcher.arrivals()
				if !otter.gone() {
					t.Error("the connection is still open")
				}
				if c := b.Counters(); c.Sessions != c.Clients {
					t.Errorf("a clean session was kept: %+v", c)
				}
				if !c.want {
					if len(got) > 0 {
						t.Errorf("the will came: %v", got[0].p)
					}
					return
				}
				if len(got) == 0 || got[0].p.String() != "PUBLISH status/otter qos=1 id=1 (4 bytes)" || got[0].at != c.after {
					t.Errorf("got %v, want the will after %v", got, c.after)
				}
				if b.Counters().Retained != 1 {
					t.Error("the will was not retained")
				}
			})
		})
	}
}

// A client that pings every ten seconds stays connected for as long as it wants.
func TestKeepAlive(t *testing.T) {
	bubble(t, Options{}, func(t *testing.T, b *testBroker) {
		p := b.connect("otter", func(c *packet.Connect) { c.KeepAlive = 10 })
		quiet := b.connect("sloth") // without a keep-alive, silence is fine
		for range 100 {
			time.Sleep(10 * time.Second)
			p.send(&packet.Pingreq{})
			p.wants("PINGRESP")
		}
		if p.gone() || quiet.gone() {
			t.Error("a connection was closed")
		}
	})
}

// The second connection of a client takes the place of the first, and its session when both keep it.
func TestTakeover(t *testing.T) {
	bubble(t, Options{}, func(t *testing.T, b *testBroker) {
		first, sender := b.connect("otter", keep), b.connect("sender")
		first.subscribe(1, 1, "a")
		first.take()
		sender.publish(1, 1, "a", "x")
		first.take()
		second := b.dial()
		second.send(&packet.Connect{ClientID: "otter"})
		second.wants("CONNACK accepted session-present=1", "PUBLISH a qos=1 id=1 DUP (1 bytes) x")
		if !first.gone() || second.gone() {
			t.Errorf("first closed: %v, second closed: %v", first.gone(), second.gone())
		}
		if c := b.Counters(); c.Clients != 2 || c.Sessions != 2 {
			t.Errorf("the counters are %+v", c)
		}
	})
}

// A connection that does not start as it should is closed, with an answer where the specification wants one.
func TestHandshake(t *testing.T) {
	const otter = "\x00\x05otter"
	for _, c := range []struct{ name, bytes, want string }{
		{"silence", "", ""},
		{"half a CONNECT", "\x10\x11\x00\x04MQTT", ""},
		{"something else first", "\xc0\x00", ""},
		{"HTTP", "GET / HTTP/1.1\r\nHost: spa\r\n\r\n", ""},
		{"MQTT 5", "\x10\x12\x00\x04MQTT\x05\x02\x00\x00\x00" + otter, "CONNACK unacceptable protocol version session-present=0"},
		{"a session without a name", "\x10\x0c\x00\x04MQTT\x04\x00\x00\x00\x00\x00", "CONNACK identifier rejected session-present=0"},
		{"a will for a filter", "\x10\x17\x00\x04MQTT\x04\x06\x00\x00" + otter + "\x00\x01#\x00\x01x", ""},
		{"a second CONNECT", strings.Repeat("\x10\x11\x00\x04MQTT\x04\x02\x00\x00"+otter, 2), "CONNACK accepted session-present=0"},
	} {
		t.Run(c.name, func(t *testing.T) {
			bubble(t, Options{Patience: 3 * time.Second}, func(t *testing.T, b *testBroker) {
				p := b.dial()
				go p.raw(c.bytes)
				time.Sleep(3 * time.Second)
				if got := strings.Join(p.take(), ", "); got != c.want || !p.gone() {
					t.Errorf("got %q and closed=%v, want %q and the end", got, p.gone(), c.want)
				}
			})
		})
	}
}

// Two clients without a name get one each.
func TestAnonymous(t *testing.T) {
	bubble(t, Options{}, func(t *testing.T, b *testBroker) {
		one, two := b.connect(""), b.connect("")
		if one.gone() || two.gone() || b.Counters().Sessions != 2 {
			t.Errorf("the second client without a name took the place of the first: %+v", b.Counters())
		}
	})
}

// What a client may not send ends its connection at once, and nobody else notices.
func TestBadPacketsEndOneConnection(t *testing.T) {
	for name, bytes := range map[string]string{
		"a topic with a wildcard":       "\x30\x05\x00\x03a/+",
		"an empty topic":                "\x30\x03\x00\x00x",
		"# in the middle of a filter":   "\x82\x08\x00\x01\x00\x03#/a\x00",
		"+ next to a letter":            "\x82\x07\x00\x01\x00\x02a+\x00",
		"an empty filter":               "\x82\x05\x00\x01\x00\x00\x00",
		"a wrong filter in UNSUBSCRIBE": "\xa2\x06\x00\x01\x00\x02a#",
		"QoS 2":                         "\x34\x05\x00\x01a\x00\x01",
		"a CONNACK":                     "\x20\x02\x00\x00",
		"a packet of 256 MiB":           "\x30\xff\xff\xff\x7f",
		"a length without an end":       "\x30\xff\xff\xff\xff\x7f",
		"a reserved type":               "\xf0\x00",
	} {
		t.Run(name, func(t *testing.T) {
			bubble(t, Options{}, func(t *testing.T, b *testBroker) {
				watcher, bad := b.connect("watcher"), b.connect("bad")
				watcher.subscribe(1, 0, "#")
				watcher.take()
				bad.raw(bytes)
				if !bad.gone() {
					t.Error("the connection is still open")
				}
				good := b.connect("good")
				good.publish(0, 0, "a", "still here")
				watcher.wants("PUBLISH a qos=0 (10 bytes) still here")
			})
		})
	}
}

// A subscriber that takes nothing delays nobody: the others get each message at once. Its queue fills, the
// rest for it is dropped and counted, and after the patience of the broker it is disconnected.
func TestSlowClient(t *testing.T) {
	bubble(t, Options{Queue: 10, Patience: 4 * time.Second}, func(t *testing.T, b *testBroker) {
		fast, sender := b.connect("fast"), b.connect("sender")
		fast.subscribe(1, 0, "a")
		fast.take()
		slow := b.stalled()
		slow.send(&packet.Connect{ClientID: "slow", Clean: true})
		slow.nc.Read(make([]byte, 4)) // the CONNACK
		slow.subscribe(1, 0, "a")
		slow.nc.Read(make([]byte, 5)) // the SUBACK, and nothing after it
		payload := strings.Repeat("x", 5000)
		for i := range 30 {
			sender.publish(0, 0, "a", payload)
			if got := fast.arrivals(); len(got) != 1 || got[0].at != 0 {
				t.Fatalf("message %d: the fast client got %v", i, got)
			}
		}
		// The writer holds the first message, ten wait in the queue and the rest found it full.
		if c := b.Counters(); c.Dropped != 19 || c.Clients != 3 {
			t.Errorf("the counters are %+v, want 19 dropped and 3 clients", c)
		}
		time.Sleep(4 * time.Second)
		synctest.Wait()
		if c := b.Counters(); c.Clients != 2 {
			t.Errorf("%d clients after the patience ran out, want 2", c.Clients)
		}
	})
}

// A client that asks and never listens makes the broker stop reading from it, not collect answers for ever.
func TestAnswersAreLimited(t *testing.T) {
	bubble(t, Options{Patience: time.Second}, func(t *testing.T, b *testBroker) {
		p := b.stalled()
		p.send(&packet.Connect{ClientID: "p", Clean: true})
		p.nc.Read(make([]byte, 4))
		sent := 0
		p.nc.SetWriteDeadline(time.Now().Add(time.Second / 2))
		for range 1_000_000 {
			if _, err := p.nc.Write([]byte("\xc0\x00")); err != nil {
				break
			}
			sent++
		}
		// The reader and the writer have a buffer of 4096 bytes each, with room for 2048 packets.
		if sent > 3*maxReplies+2*2048 {
			t.Errorf("the broker took %d requests without sending an answer", sent)
		}
		time.Sleep(time.Second)
		synctest.Wait()
		if b.Counters().Clients != 0 {
			t.Error("the client is still connected")
		}
	})
}

// The messages of one publisher arrive in the order in which it sent them, retained or not.
func TestOrder(t *testing.T) {
	bubble(t, Options{Window: 3}, func(t *testing.T, b *testBroker) {
		s, sender := b.connect("s"), b.connect("sender")
		s.subscribe(1, 1, "a")
		s.take()
		var want, got []string
		for i := range 200 {
			want = append(want, fmt.Sprint(i))
			sender.send(&packet.Publish{Topic: "a", Payload: []byte(want[i]), QoS: 1, ID: uint16(i + 1), Retain: i%7 == 0})
		}
		for len(got) < len(want) {
			arrived := s.arrivals()
			if len(arrived) == 0 {
				break
			}
			for _, a := range arrived {
				p := a.p.(*packet.Publish)
				got = append(got, string(p.Payload))
				s.send(&packet.Puback{ID: p.ID})
			}
		}
		if !slices.Equal(got, want) {
			t.Errorf("got %v", got)
		}
	})
}

// The broker publishes its counters under $SYS, and nobody else can write there.
func TestStats(t *testing.T) {
	bubble(t, Options{Stats: time.Second}, func(t *testing.T, b *testBroker) {
		synctest.Wait() // for the first counters, without a client
		p := b.connect("p")
		p.retain("$SYS/broker/clients/connected", "a million")
		p.subscribe(1, 0, "$SYS/broker/clients/+", "#")
		time.Sleep(1500 * time.Millisecond)
		p.wants("SUBACK id=1 granted=0 granted=0", "PUBLISH $SYS/broker/clients/connected qos=0 RETAIN (1 bytes) 0",
			"PUBLISH $SYS/broker/clients/connected qos=0 (1 bytes) 1")
	})
}

// Close ends every connection, publishes no will and leaves no goroutine; synctest fails if one is left.
func TestClose(t *testing.T) {
	bubble(t, Options{Stats: time.Second}, func(t *testing.T, b *testBroker) {
		p, watcher := b.connect("p", will), b.connect("watcher")
		watcher.subscribe(1, 0, "#")
		watcher.take()
		b.Broker.Close()
		watcher.wants()
		if !p.gone() || !watcher.gone() {
			t.Error("a connection is still open")
		}
	})
}
