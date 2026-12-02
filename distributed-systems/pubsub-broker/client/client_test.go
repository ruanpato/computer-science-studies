package client_test

import (
	"context"
	"errors"
	"fmt"
	"net"
	"slices"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/broker"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/client"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/internal/lossy"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
)

// The tests of this package go through TCP on 127.0.0.1, on ports that the system chooses. They wait for what
// has to happen and never for a fixed time; the deadline only ends a test that will fail.
func deadline(t *testing.T) context.Context {
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	t.Cleanup(cancel)
	return ctx
}

func startBroker(t *testing.T, opts broker.Options) (*broker.Broker, string) {
	t.Helper()
	l, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	b := broker.New(opts)
	go b.Serve(l)
	t.Cleanup(b.Close)
	return b, l.Addr().String()
}

func connect(t *testing.T, addr string, opts client.Options) *client.Client {
	t.Helper()
	c, err := client.Connect(deadline(t), addr, opts)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(c.Abort)
	return c
}

// inbox keeps the messages that arrive.
type inbox struct {
	mu   sync.Mutex
	got  []client.Message
	news chan struct{}
}

func newInbox() *inbox { return &inbox{news: make(chan struct{}, 1)} }

func (i *inbox) add(m client.Message) {
	i.mu.Lock()
	i.got = append(i.got, m)
	i.mu.Unlock()
	select {
	case i.news <- struct{}{}:
	default:
	}
}

func (i *inbox) payloads() []string {
	i.mu.Lock()
	defer i.mu.Unlock()
	var out []string
	for _, m := range i.got {
		out = append(out, string(m.Payload))
	}
	return out
}

// until waits for a state of the inbox.
func (i *inbox) until(t *testing.T, ctx context.Context, what string, ok func(payloads []string) bool) []string {
	t.Helper()
	for {
		p := i.payloads()
		if ok(p) {
			return p
		}
		select {
		case <-i.news:
		case <-ctx.Done():
			t.Fatalf("%s did not happen; %d messages came", what, len(p))
		}
	}
}

func distinct(payloads []string) int {
	set := map[string]bool{}
	for _, p := range payloads {
		set[p] = true
	}
	return len(set)
}

func subscribe(t *testing.T, c *client.Client, qos byte, filters ...string) {
	t.Helper()
	var topics []packet.Subscription
	for _, f := range filters {
		topics = append(topics, packet.Subscription{Filter: f, QoS: qos})
	}
	if _, err := c.Subscribe(deadline(t), topics...); err != nil {
		t.Fatal(err)
	}
}

// With QoS 0 and a network that loses nothing, each of several subscribers gets every message of several
// publishers once, those of one publisher in order.
func TestQoS0(t *testing.T) {
	const publishers, subscribers, messages = 5, 4, 200
	ctx := deadline(t)
	b, addr := startBroker(t, broker.Options{})
	var boxes []*inbox
	for range subscribers {
		box := newInbox()
		subscribe(t, connect(t, addr, client.Options{OnMessage: box.add}), 0, "farm/+/eggs")
		boxes = append(boxes, box)
	}
	var wg sync.WaitGroup
	for p := range publishers {
		c := connect(t, addr, client.Options{})
		wg.Go(func() {
			for i := range messages {
				if err := c.Publish(ctx, fmt.Sprintf("farm/%d/eggs", p), fmt.Appendf(nil, "%d:%04d", p, i), 0, false); err != nil {
					t.Error(err)
				}
			}
		})
	}
	wg.Wait()
	for _, box := range boxes {
		got := box.until(t, ctx, "the delivery of every message", func(p []string) bool { return len(p) >= publishers*messages })
		for p := range publishers {
			var own []string
			for _, s := range got {
				if strings.HasPrefix(s, fmt.Sprint(p, ":")) {
					own = append(own, s)
				}
			}
			if len(own) != messages || !slices.IsSorted(own) || distinct(own) != messages {
				t.Errorf("publisher %d: %d messages, %d of them different, in order: %v", p, len(own), distinct(own), slices.IsSorted(own))
			}
		}
	}
	if c := b.Counters(); c.Dropped != 0 || c.Resent != 0 {
		t.Errorf("the counters are %+v", c)
	}
}

// With QoS 1 every message arrives at least once, although a third of the PUBACKs is lost on both sides of
// the broker. The duplicates are the price, and each one that the broker sends again has DUP.
func TestQoS1WithLostAcknowledgements(t *testing.T) {
	const messages = 200
	ctx := deadline(t)
	b, addr := startBroker(t, broker.Options{Retry: 20 * time.Millisecond})
	acks := map[bool]int{}
	link, err := lossy.New(addr, func(up bool, p packet.Packet) bool {
		if p.Type() != packet.TypePuback {
			return false
		}
		acks[up]++
		return acks[up]%3 == 1 // the first, the fourth, the seventh...
	})
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(link.Close)

	box := newInbox()
	subscribe(t, connect(t, link.Addr(), client.Options{OnMessage: box.add}), 1, "farm/#")
	sender := connect(t, link.Addr(), client.Options{Retry: 20 * time.Millisecond})
	var deliveries []*client.Delivery
	for i := range messages {
		d, err := sender.Send("farm/eggs", fmt.Append(nil, i), 1, false)
		if err != nil {
			t.Fatal(err)
		}
		deliveries = append(deliveries, d)
	}
	for i, d := range deliveries {
		select {
		case <-d.Done():
		case <-ctx.Done():
			t.Fatalf("message %d was not acknowledged", i)
		}
	}
	got := box.until(t, ctx, "the delivery of every message", func(p []string) bool { return distinct(p) == messages })
	c := b.Counters()
	if len(got) == messages || c.Resent == 0 || c.Received <= messages || link.Lost() == 0 {
		t.Errorf("no duplicate: %d messages came, %d PUBACKs were lost, and the counters are %+v", len(got), link.Lost(), c)
	}
	if c.Dropped != 0 {
		t.Errorf("%d messages were dropped", c.Dropped)
	}
}

// A publisher and a subscriber that keep their sessions lose nothing while the network breaks again and
// again.
func TestConnectionsThatBreak(t *testing.T) {
	const messages = 150
	ctx, stop := context.WithCancel(deadline(t))
	_, addr := startBroker(t, broker.Options{})
	link, err := lossy.New(addr, func(bool, packet.Packet) bool { return false })
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(link.Close)

	box, ready := newInbox(), make(chan struct{})
	var once sync.Once
	var wg sync.WaitGroup
	wg.Go(func() {
		client.Stay(ctx, link.Addr(), client.Options{ID: "subscriber", Keep: true, OnMessage: box.add},
			func(ctx context.Context, c *client.Client) error {
				if _, err := c.Subscribe(ctx, packet.Subscription{Filter: "farm/#", QoS: 1}); err == nil {
					once.Do(func() { close(ready) })
				}
				select {
				case <-c.Done():
				case <-ctx.Done():
				}
				return nil
			})
	})
	<-ready
	state, next := &client.State{}, 0
	err = client.Stay(ctx, link.Addr(), client.Options{ID: "publisher", Keep: true, State: state},
		func(ctx context.Context, c *client.Client) error {
			for next < messages {
				d, err := c.Send("farm/eggs", fmt.Append(nil, next), 1, false)
				if d != nil {
					next++ // even with an error, the state has it and the next connection sends it
				}
				if err != nil {
					return err
				}
				if next%30 == 0 {
					link.Cut()
				}
			}
			for state.Pending() > 0 {
				select {
				case <-time.After(time.Millisecond):
				case <-c.Done():
					return c.Err()
				case <-ctx.Done():
					return ctx.Err()
				}
			}
			return nil
		})
	if err != nil {
		t.Fatal(err)
	}
	box.until(t, ctx, "the delivery of every message", func(p []string) bool { return distinct(p) == messages })
	stop()
	wg.Wait()
}

// What the client refuses or cannot do is an error that says so.
func TestErrors(t *testing.T) {
	ctx := deadline(t)
	_, addr := startBroker(t, broker.Options{})
	if _, err := client.Connect(ctx, addr, client.Options{Keep: true}); err == nil || !strings.Contains(err.Error(), "identifier rejected") {
		t.Errorf("a session without a name: %v", err)
	}
	l, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	nobody := l.Addr().String()
	l.Close()
	if _, err := client.Connect(ctx, nobody, client.Options{}); err == nil || !strings.Contains(err.Error(), "no broker at "+nobody) {
		t.Errorf("no broker: %v", err)
	}
	c := connect(t, addr, client.Options{ID: "c"})
	if err := c.Publish(ctx, "a/+", nil, 0, false); err == nil {
		t.Error("a topic with a wildcard was published")
	}
	if err := c.Publish(ctx, "a", nil, 2, false); err == nil {
		t.Error("a message with QoS 2 was published")
	}
	if _, err := c.Subscribe(ctx, packet.Subscription{Filter: "#/a"}); err == nil {
		t.Error("a wrong filter was sent")
	}
	if granted, err := c.Subscribe(ctx, packet.Subscription{Filter: "a", QoS: 2}, packet.Subscription{Filter: "b"}); err != nil || !slices.Equal(granted, []byte{1, 0}) {
		t.Errorf("granted %v, %v", granted, err)
	}
	if err := c.Unsubscribe(ctx, "a", "b"); err != nil {
		t.Error(err)
	}
	connect(t, addr, client.Options{ID: "c"}) // takes the place of the first
	select {
	case <-c.Done():
	case <-ctx.Done():
		t.Fatal("the first connection goes on")
	}
	if _, err := c.Subscribe(ctx, packet.Subscription{Filter: "a"}); err == nil {
		t.Error("a closed client subscribed")
	}
	d := connect(t, addr, client.Options{})
	d.Disconnect()
	if !errors.Is(d.Err(), client.ErrDisconnected) {
		t.Errorf("after Disconnect: %v", d.Err())
	}
}

// Connect gives up when its context ends, also when somebody answers the phone and says nothing.
func TestConnectGivesUp(t *testing.T) {
	l, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	defer l.Close()
	ctx, cancel := context.WithCancel(context.Background())
	go func() {
		if c, err := l.Accept(); err == nil {
			defer c.Close()
			cancel()
			<-ctx.Done()
		}
	}()
	if _, err := client.Connect(ctx, l.Addr().String(), client.Options{}); !errors.Is(err, context.Canceled) {
		t.Errorf("got %v", err)
	}
}
