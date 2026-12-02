package iot

import (
	"context"
	"encoding/json"
	"math"
	"math/rand/v2"
	"net"
	"reflect"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/broker"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/client"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/internal/lossy"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
)

var (
	start = time.Date(2026, time.March, 14, 15, 0, 0, 0, time.UTC)
	otto  = Sensor{"otto", "hot-tub", "temperature"}
	gus   = Sensor{"gus", "hot-tub", "temperature"}
)

func at(seconds float64) time.Time { return start.Add(time.Duration(seconds * float64(time.Second))) }

func reading(s Sensor, seq int, value, seconds float64) Reading {
	return Reading{s.ID, seq, value, "°C", at(seconds)}
}

// The readings of two sensors of one room go into one summary per window, and a window is closed when its end
// is the grace ago.
func TestWindows(t *testing.T) {
	a := NewAggregator(10*time.Second, 2*time.Second)
	a.Add(otto, reading(otto, 1, 38, 0))
	a.Add(gus, reading(gus, 1, 41, 5))
	a.Add(otto, reading(otto, 3, 50, 10)) // the first instant of the next window
	a.Add(otto, reading(otto, 2, 39.5, 9.999))
	if got := a.Close(at(11.9)); len(got) != 0 {
		t.Errorf("closed too early: %v", got)
	}
	want := []Summary{{Room: "hot-tub", Kind: "temperature", Unit: "°C", From: at(0), To: at(10), Readings: 3, Sensors: 2, Min: 38, Mean: 39.5, Max: 41}}
	if got := a.Close(at(12)); !reflect.DeepEqual(got, want) {
		t.Errorf("got %+v, want %+v", got, want)
	}
	a.Add(gus, reading(gus, 2, 99, 9))
	if a.Late != 1 {
		t.Errorf("%d late readings, want 1", a.Late)
	}
	rest := a.CloseAll()
	if len(rest) != 1 || rest[0].Readings != 1 || rest[0].Max != 50 {
		t.Errorf("the open window is %+v", rest)
	}
	if got := a.CloseAll(); len(got) != 0 {
		t.Errorf("a window came twice: %v", got)
	}
}

// A reading that is delivered twice counts once. A sensor that started again, and counts from 1 again, does
// not lose its readings.
func TestDuplicates(t *testing.T) {
	a := NewAggregator(10*time.Second, 0)
	for _, r := range []Reading{reading(otto, 1, 38, 1), reading(otto, 1, 38, 1), reading(otto, 2, 40, 2), reading(otto, 1, 38, 1), reading(otto, 1, 45, 3)} {
		a.Add(otto, r)
	}
	got := a.CloseAll()
	if len(got) != 1 || got[0].Readings != 3 || got[0].Duplicates != 2 || got[0].Mean != 41 {
		t.Errorf("got %+v", got)
	}
}

// Property: whatever the order and the repetitions in which the readings arrive, the summaries are those that a
// direct computation over the list of readings gives.
func TestSummariesAgainstAList(t *testing.T) {
	rng := rand.New(rand.NewPCG(107, 4))
	for round := range 200 {
		window := time.Duration(1+rng.IntN(5)) * time.Second
		a := NewAggregator(window, 0)
		var all []Reading
		sensors := Spa(1 + rng.IntN(12))
		bySensor := map[string]Sensor{}
		for _, s := range sensors {
			bySensor[s.ID] = s
			signal, err := NewSignal(s, uint64(round))
			if err != nil {
				t.Fatal(err)
			}
			for range rng.IntN(20) {
				all = append(all, signal.Next(s, at(rng.Float64()*20)))
			}
		}
		deliveries := append([]Reading(nil), all...)
		for _, r := range all {
			for rng.IntN(3) == 0 {
				deliveries = append(deliveries, r)
			}
		}
		rng.Shuffle(len(deliveries), func(i, j int) { deliveries[i], deliveries[j] = deliveries[j], deliveries[i] })
		for _, r := range deliveries {
			a.Add(bySensor[r.Sensor], r)
		}
		readings, duplicates := 0, 0
		for _, s := range a.CloseAll() {
			n, sum, low, high := 0, 0.0, math.Inf(1), math.Inf(-1)
			for _, r := range all {
				if d := bySensor[r.Sensor]; d.Room == s.Room && d.Kind == s.Kind && !r.At.Before(s.From) && r.At.Before(s.To) {
					n, sum, low, high = n+1, sum+r.Value, min(low, r.Value), max(high, r.Value)
				}
			}
			if s.Readings != n || s.Min != low || s.Max != high || math.Abs(s.Mean-sum/float64(n)) > 0.0051 || s.To.Sub(s.From) != window {
				t.Fatalf("round %d: got %+v, want %d readings from %v to %v with the sum %v", round, s, n, low, high, sum)
			}
			readings, duplicates = readings+s.Readings, duplicates+s.Duplicates
		}
		if readings != len(all) || duplicates != len(deliveries)-len(all) {
			t.Fatalf("round %d: %d readings and %d duplicates, want %d and %d", round, readings, duplicates, len(all), len(deliveries)-len(all))
		}
	}
}

// The same seed gives the same values, another seed or another sensor gives others, and each value is possible.
func TestSignals(t *testing.T) {
	values := func(s Sensor, seed uint64) (out []float64) {
		g, err := NewSignal(s, seed)
		if err != nil {
			t.Fatal(err)
		}
		for i := range 500 {
			r := g.Next(s, start)
			if r.Seq != i+1 || r.Unit == "" || r.Value < 0 || r.Unit == "%" && r.Value > 100 {
				t.Errorf("%v gave %+v", s, r)
			}
			out = append(out, r.Value)
		}
		return out
	}
	for _, s := range Spa(20) {
		if !reflect.DeepEqual(values(s, 1), values(s, 1)) || reflect.DeepEqual(values(s, 1), values(s, 2)) {
			t.Errorf("the values of %v do not follow the seed", s)
		}
	}
	if reflect.DeepEqual(values(otto, 1), values(gus, 1)) {
		t.Error("two sensors move together")
	}
	if _, err := NewSignal(Sensor{"x", "y", "regret"}, 1); err == nil || !strings.Contains(err.Error(), "temperature, humidity") {
		t.Errorf("an unknown kind: %v", err)
	}
}

// Each sensor of the spa has a name of its own, and twenty of them cover every room with every kind.
func TestSpa(t *testing.T) {
	ids, pairs := map[string]bool{}, map[string]bool{}
	for i, s := range Spa(100) {
		ids[s.ID] = true
		if i < 20 {
			pairs[s.Room+s.Kind] = true
		}
	}
	if len(ids) != 100 || len(pairs) != 20 {
		t.Errorf("%d names and %d pairs of a room and a kind", len(ids), len(pairs))
	}
}

// A message that is not a reading is refused with a reason.
func TestParse(t *testing.T) {
	good := `{"sensor":"otto","seq":4,"value":38.5,"unit":"°C","at":"2026-03-14T15:00:00Z"}`
	s, r, err := Parse("spa/readings/hot-tub/temperature/otto", []byte(good))
	if err != nil || s != otto || r != (Reading{"otto", 4, 38.5, "°C", start}) {
		t.Errorf("%v %v %v", s, r, err)
	}
	for _, c := range []struct{ topic, payload, want string }{
		{"spa/status/otto", good, "is not the topic of a reading"},
		{"spa/readings/hot-tub/temperature/otto", "38.5 or so", "is not valid"},
		{"spa/readings/hot-tub/temperature/gus", good, "lacks"},
		{"spa/readings/hot-tub/temperature/otto", `{"sensor":"otto"}`, "lacks"},
	} {
		if _, _, err := Parse(c.topic, []byte(c.payload)); err == nil || !strings.Contains(err.Error(), c.want) {
			t.Errorf("%s %s: %v", c.topic, c.payload, err)
		}
	}
}

// End to end, over TCP: eight sensors with QoS 1 and an edge node, behind a link that loses every fifth PUBACK
// and breaks three times. The summaries count each reading once, and at the end every sensor says that it left.
func TestSensorsAndEdge(t *testing.T) {
	const sensors, readings = 8, 40
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	defer cancel()
	l, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	b := broker.New(broker.Options{Retry: 50 * time.Millisecond})
	go b.Serve(l)
	defer b.Close()
	acks := 0
	link, err := lossy.New(l.Addr().String(), func(up bool, p packet.Packet) bool {
		if p.Type() == packet.TypePuback {
			acks++
		}
		return p.Type() == packet.TypePuback && acks%5 == 0
	})
	if err != nil {
		t.Fatal(err)
	}
	defer link.Close()

	var mu sync.Mutex
	summaries, status := map[string]Summary{}, map[string]string{}
	listen := func(m client.Message) {
		mu.Lock()
		defer mu.Unlock()
		if strings.HasPrefix(m.Topic, "spa/status/") {
			status[m.Topic] = string(m.Payload)
			return
		}
		var s Summary
		if err := json.Unmarshal(m.Payload, &s); err != nil {
			t.Error(err)
		}
		summaries[m.Topic+s.From.String()] = s // a summary may come twice, too
	}
	desk, err := client.Connect(ctx, l.Addr().String(), client.Options{OnMessage: listen})
	if err != nil {
		t.Fatal(err)
	}
	defer desk.Disconnect()
	if _, err := desk.Subscribe(ctx, packet.Subscription{Filter: "spa/summary/#", QoS: 1}); err != nil {
		t.Fatal(err)
	}

	edgeCtx, stopEdge := context.WithCancel(ctx)
	defer stopEdge()
	edge := make(chan error, 1)
	go func() {
		edge <- RunEdge(edgeCtx, link.Addr(), EdgeOptions{Window: 100 * time.Millisecond, Grace: time.Hour, Retry: 50 * time.Millisecond, Log: func(line string) { t.Log(line) }})
	}()
	waitFor(t, ctx, "the subscription of the edge node", func() bool { return b.Counters().Filters == 2 })

	var wg sync.WaitGroup
	for _, s := range Spa(sensors) {
		wg.Go(func() {
			if err := RunSensor(ctx, link.Addr(), s, SensorOptions{Every: 5 * time.Millisecond, Count: readings, QoS: 1,
				Retry: 50 * time.Millisecond, Seed: 1, Log: func(string) {}}); err != nil {
				t.Error(err)
			}
		})
	}
	for range 3 {
		n := b.Counters().Received
		waitFor(t, ctx, "more readings", func() bool { return b.Counters().Received >= n+50 })
		link.Cut()
	}
	wg.Wait()
	// The grace of an hour keeps every window open, so that the edge node counts until it is told to stop. It
	// may stop when nothing waits for it.
	waitFor(t, ctx, "the PUBACKs of the edge node", func() bool { return b.Idle("edge") })
	stopEdge()
	if err := <-edge; err != nil {
		t.Fatal(err)
	}
	total, duplicates := 0, 0
	waitFor(t, ctx, "the arrival of every summary", func() bool {
		mu.Lock()
		defer mu.Unlock()
		total, duplicates = 0, 0
		for _, s := range summaries {
			total, duplicates = total+s.Readings, duplicates+s.Duplicates
		}
		return total >= sensors*readings
	})
	if total != sensors*readings || duplicates == 0 {
		t.Errorf("%d readings and %d duplicates, want %d readings and some duplicates", total, duplicates, sensors*readings)
	}

	// The retained messages are the last word of each device.
	late, err := client.Connect(ctx, l.Addr().String(), client.Options{OnMessage: listen})
	if err != nil {
		t.Fatal(err)
	}
	defer late.Disconnect()
	if _, err := late.Subscribe(ctx, packet.Subscription{Filter: "spa/status/#", QoS: 1}); err != nil {
		t.Fatal(err)
	}
	waitFor(t, ctx, "the arrival of every status", func() bool {
		mu.Lock()
		defer mu.Unlock()
		return len(status) == sensors+1
	})
	mu.Lock()
	defer mu.Unlock()
	for name, text := range status {
		if text != "offline" {
			t.Errorf("%s is %s", name, text)
		}
	}
}

func waitFor(t *testing.T, ctx context.Context, what string, ok func() bool) {
	t.Helper()
	for !ok() {
		select {
		case <-time.After(time.Millisecond):
		case <-ctx.Done():
			t.Fatalf("%s did not happen", what)
		}
	}
}
