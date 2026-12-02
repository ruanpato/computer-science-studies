package broker_test

import (
	"bufio"
	"errors"
	"fmt"
	"io"
	"math/rand/v2"
	"net"
	"os"
	"regexp"
	"slices"
	"strings"
	"syscall"
	"testing"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/broker"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/topic"
)

// The tests of this file play the same conversation with this broker and with Mosquitto, and compare what
// comes back. ./run starts Mosquitto as a service; elsewhere, the variable MQTT_REFERENCE gives its address,
// and without it they are skipped.
func reference(t *testing.T) map[string]string {
	t.Helper()
	addr := os.Getenv("MQTT_REFERENCE")
	if addr == "" {
		t.Skip("MQTT_REFERENCE does not name a Mosquitto broker to compare with")
	}
	l, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	b := broker.New(broker.Options{})
	go b.Serve(l)
	t.Cleanup(b.Close)
	return map[string]string{"this broker": l.Addr().String(), "Mosquitto": addr}
}

// line is a connection that a scenario speaks through.
type line struct {
	t  *testing.T
	nc net.Conn
	r  *bufio.Reader
}

func dial(t *testing.T, addr string) *line {
	t.Helper()
	nc, err := net.Dial("tcp", addr)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { nc.Close() })
	nc.SetDeadline(time.Now().Add(20 * time.Second))
	return &line{t, nc, bufio.NewReader(nc)}
}

func (l *line) send(packets ...packet.Packet) {
	l.t.Helper()
	for _, p := range packets {
		data, err := packet.Append(nil, p)
		if err != nil {
			l.t.Fatal(err)
		}
		l.nc.Write(data) // a broker that has closed the connection shows in receive
	}
}

// receive gives the next packet as text, with the payload of a message, and acknowledges it when ack is true.
// The end of the connection is "closed".
func (l *line) receive(ack bool) string {
	l.t.Helper()
	p, err := packet.Read(l.r, packet.MaxRemaining)
	switch {
	case errors.Is(err, io.EOF), errors.Is(err, syscall.ECONNRESET), errors.Is(err, net.ErrClosed):
		return "closed"
	case err != nil:
		l.t.Fatal(err)
	}
	m, ok := p.(*packet.Publish)
	if !ok {
		return p.String()
	}
	if ack && m.QoS > 0 {
		l.send(&packet.Puback{ID: m.ID})
	}
	return m.String() + " " + string(m.Payload)
}

func (l *line) connect(id string, change ...func(*packet.Connect)) string {
	c := &packet.Connect{ClientID: id, Clean: true}
	for _, f := range change {
		f(c)
	}
	l.send(c)
	return l.receive(true)
}

func (l *line) subscribe(filters ...string) string {
	s := &packet.Subscribe{ID: 1}
	for _, f := range filters {
		s.Topics = append(s.Topics, packet.Subscription{Filter: f, QoS: 1})
	}
	l.send(s)
	return l.receive(true)
}

// publish sends a message with QoS 1 and waits for the broker to have it.
func (l *line) publish(name, payload string, retain bool) {
	l.t.Helper()
	l.send(&packet.Publish{Topic: name, Payload: []byte(payload), QoS: 1, ID: 1, Retain: retain})
	if got := l.receive(true); got != "PUBACK id=1" {
		l.t.Fatalf("the answer to PUBLISH was %q", got)
	}
}

var identifier = regexp.MustCompile(` id=\d+`)

// until gives the lines of a topic tree that come before the message "end". When their order does not matter,
// it sorts them and leaves out the identifiers, which follow the order.
func (l *line) until(root string, sorted bool) []string {
	var out []string
	for {
		got := l.receive(true)
		if strings.HasSuffix(got, " end") {
			break
		}
		if got == "closed" {
			out = append(out, got)
			break
		}
		if strings.Contains(got, root) {
			out = append(out, got)
		}
	}
	if sorted {
		for i := range out {
			out[i] = identifier.ReplaceAllString(out[i], "")
		}
		slices.Sort(out)
	}
	return out
}

// Each scenario gives a transcript, which has to be the same with both brokers. root is a part of the topic
// tree that nobody else uses.
var scenarios = []struct {
	name string
	play func(t *testing.T, addr, root string) []string
}{
	{"retained messages", func(t *testing.T, addr, root string) (out []string) {
		early, late, sender := dial(t, addr), dial(t, addr), dial(t, addr)
		out = append(out, early.connect(root+"early"), early.subscribe(root+"/#"), late.connect(root+"late"), sender.connect(root+"sender"))
		sender.publish(root+"/a", "kept", true)
		sender.publish(root+"/b", "replaced", true)
		sender.publish(root+"/b", "kept too", true)
		sender.publish(root+"/c", "erased", true)
		sender.publish(root+"/c", "", true)
		sender.publish(root+"/d", "not kept", false)
		out = append(out, late.subscribe(root+"/+"))
		sender.publish(root+"/z", "end", false)
		out = append(out, early.until(root, false)...)
		out = append(out, late.until(root, true)...)
		for _, name := range []string{"/a", "/b"} {
			sender.publish(root+name, "", true)
		}
		return out
	}},
	{"a will after the connection breaks, and none after DISCONNECT", func(t *testing.T, addr, root string) (out []string) {
		watcher, sender := dial(t, addr), dial(t, addr)
		out = append(out, watcher.connect(root+"w"), watcher.subscribe(root+"/#"), sender.connect(root+"s"))
		for _, polite := range []bool{true, false} {
			otter := dial(t, addr)
			out = append(out, otter.connect(root+"otter", func(c *packet.Connect) {
				c.Will = &packet.Will{Topic: root + "/status", Payload: []byte("gone, polite: " + fmt.Sprint(polite)), QoS: 1}
			}))
			if polite {
				otter.send(&packet.Disconnect{})
				out = append(out, otter.receive(true))
			} else {
				otter.nc.Close()
				out = append(out, watcher.receive(true))
			}
		}
		sender.publish(root+"/z", "end", false)
		return append(out, watcher.until(root, false)...)
	}},
	{"a session that is kept", func(t *testing.T, addr, root string) (out []string) {
		keep := func(c *packet.Connect) { c.Clean = false }
		first, sender := dial(t, addr), dial(t, addr)
		out = append(out, first.connect(root+"c", keep), first.subscribe(root+"/#"), sender.connect(root+"s"))
		sender.publish(root+"/a", "acknowledged", false)
		out = append(out, first.receive(true))
		sender.publish(root+"/a", "not acknowledged", false)
		out = append(out, first.receive(false))
		first.send(&packet.Disconnect{})
		out = append(out, first.receive(false))
		sender.publish(root+"/a", "came while it was away", false)
		sender.publish(root+"/z", "end", false)
		second := dial(t, addr)
		out = append(out, second.connect(root+"c", keep))
		out = append(out, second.until(root, false)...)
		second.send(&packet.Disconnect{})
		out = append(out, second.receive(false))
		third := dial(t, addr)
		return append(out, third.connect(root+"c"))
	}},
	{"the same client twice", func(t *testing.T, addr, root string) (out []string) {
		one, two := dial(t, addr), dial(t, addr)
		return append(out, one.connect(root), two.connect(root), one.receive(true), two.subscribe(root+"/x"))
	}},
	{"the end of a subscription", func(t *testing.T, addr, root string) (out []string) {
		s, sender := dial(t, addr), dial(t, addr)
		out = append(out, s.connect(root+"s"), s.subscribe(root+"/a", root+"/z"), sender.connect(root+"p"))
		s.send(&packet.Unsubscribe{ID: 5, Filters: []string{root + "/a", root + "/never"}})
		out = append(out, s.receive(true))
		sender.publish(root+"/a", "too late", false)
		sender.publish(root+"/z", "end", false)
		return append(out, s.until(root, false)...)
	}},
}

// The two brokers give the same answers in every scenario.
func TestScenariosAgainstMosquitto(t *testing.T) {
	brokers := reference(t)
	for _, s := range scenarios {
		t.Run(s.name, func(t *testing.T) {
			root := fmt.Sprintf("study-%08x", rand.Uint32())
			ours := s.play(t, brokers["this broker"], root)
			theirs := s.play(t, brokers["Mosquitto"], root)
			if !slices.Equal(ours, theirs) {
				t.Errorf("this broker:\n  %s\nMosquitto:\n  %s", strings.Join(ours, "\n  "), strings.Join(theirs, "\n  "))
			}
			t.Logf("%d packets, the same:\n  %s", len(ours), strings.Join(ours, "\n  "))
		})
	}
}

// Both brokers close the connection at the same bytes.
func TestBadBytesAgainstMosquitto(t *testing.T) {
	brokers := reference(t)
	for name, bytes := range map[string]string{
		"a topic with a wildcard":    "\x30\x05\x00\x03a/+",
		"# in the middle":            "\x82\x08\x00\x01\x00\x03#/a\x00",
		"+ next to a letter":         "\x82\x07\x00\x01\x00\x02a+\x00",
		"an empty filter":            "\x82\x05\x00\x01\x00\x00\x00",
		"SUBSCRIBE without a filter": "\x82\x02\x00\x01",
		"wrong flags in SUBSCRIBE":   "\x80\x06\x00\x01\x00\x01a\x00",
		"QoS 3":                      "\x36\x05\x00\x01a\x00\x01",
		"identifier 0":               "\x32\x05\x00\x01a\x00\x00",
		"a topic that is not UTF-8":  "\x30\x04\x00\x02\xff\xfe",
		"a reserved type":            "\xf0\x00",
		"a second CONNECT":           "\x10\x0d\x00\x04MQTT\x04\x02\x00\x00\x00\x01a",
		"a good PINGREQ":             "\xc0\x00",
	} {
		answers := map[string]string{}
		for which, addr := range brokers {
			l := dial(t, addr)
			l.connect(fmt.Sprintf("study-%08x", rand.Uint32()))
			l.nc.Write([]byte(bytes))
			answers[which] = l.receive(true)
		}
		if answers["this broker"] != answers["Mosquitto"] {
			t.Errorf("%s: %v", name, answers)
		}
	}
}

// Random filters and topics: each filter gets the same messages from both brokers, and they are those that
// topic.Match chooses.
func TestMatchingAgainstMosquitto(t *testing.T) {
	brokers := reference(t)
	rng := rand.New(rand.NewPCG(107, 3))
	path := func(levels []string) string {
		parts := make([]string, 1+rng.IntN(4))
		for i := range parts {
			parts[i] = levels[rng.IntN(len(levels))]
		}
		return strings.Join(parts, "/")
	}
	var filters, names []string
	for len(filters) < 60 {
		f := path([]string{"a", "b", "+", ""})
		if rng.IntN(3) == 0 {
			f += "/#"
		}
		if topic.CheckFilter(f) == nil && !slices.Contains(filters, f) {
			filters = append(filters, f)
		}
	}
	for len(names) < 60 {
		if n := path([]string{"a", "b", "c", ""}); topic.CheckName(n) == nil && !slices.Contains(names, n) {
			names = append(names, n)
		}
	}
	run := fmt.Sprintf("study-%08x", rand.Uint32())
	got := map[string][]string{}
	for which, addr := range brokers {
		var lines []*line
		for i, f := range filters {
			l := dial(t, addr)
			l.connect(fmt.Sprint(run, i))
			if answer := l.subscribe(f, run+"/end"); answer != "SUBACK id=1 granted=1 granted=1" {
				t.Fatalf("%s answered %q to %q", which, answer, f)
			}
			lines = append(lines, l)
		}
		sender := dial(t, addr)
		sender.connect(run + "sender")
		for _, n := range names {
			sender.publish(n, run+" "+n+" |", false)
		}
		sender.publish(run+"/end", "end", false)
		for i, l := range lines {
			for _, m := range l.until(run, true) {
				got[which] = append(got[which], fmt.Sprintf("%q gets %s", filters[i], m[strings.Index(m, run)+len(run):]))
			}
		}
	}
	var want []string
	for _, f := range filters {
		for _, n := range names {
			if topic.Match(f, n) {
				want = append(want, fmt.Sprintf("%q gets  %s |", f, n))
			}
		}
	}
	for which := range brokers {
		slices.Sort(got[which])
	}
	slices.Sort(want)
	if !slices.Equal(got["this broker"], want) || !slices.Equal(got["Mosquitto"], want) {
		t.Errorf("this broker made %d deliveries, Mosquitto %d and Match %d", len(got["this broker"]), len(got["Mosquitto"]), len(want))
	}
	t.Logf("%d of %d pairs of a filter and a topic match", len(want), len(filters)*len(names))
}
