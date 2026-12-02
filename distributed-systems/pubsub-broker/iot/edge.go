package iot

import (
	"cmp"
	"math"
	"slices"
	"time"
)

// Summary is what an edge node says about one kind of reading of one room in one window of time.
type Summary struct {
	Room       string    `json:"room"`
	Kind       string    `json:"kind"`
	Unit       string    `json:"unit"`
	From       time.Time `json:"from"`
	To         time.Time `json:"to"` // the first instant after the window
	Readings   int       `json:"readings"`
	Duplicates int       `json:"duplicates"` // deliveries that were taken out
	Sensors    int       `json:"sensors"`
	Min        float64   `json:"min"`
	Mean       float64   `json:"mean"`
	Max        float64   `json:"max"`
}

// Topic is where the summary is published.
func (s Summary) Topic() string { return "spa/summary/" + s.Room + "/" + s.Kind }

// Aggregator puts readings in windows that follow one another, by the time at which they were measured, and
// not at which they arrive. QoS 1 may deliver a reading twice, and the aggregator counts it once: each window
// remembers the readings that it has.
type Aggregator struct {
	window, grace time.Duration
	now           time.Time // of the last Close
	open          map[group]*pane

	Late int // readings that came after their window was closed
}

type group struct {
	room, kind string
	from       int64 // nanoseconds since 1970
}

type pane struct {
	unit       string
	seen       map[readingKey]struct{}
	sensors    map[string]struct{}
	duplicates int
	min, max   float64
	sum        float64
}

type readingKey struct {
	sensor string
	seq    int
	at     int64 // a sensor that starts again counts from 1 again
}

// NewAggregator makes windows of the given length. A window is closed when its end is grace ago, so that a
// reading may be late by that much.
func NewAggregator(window, grace time.Duration) *Aggregator {
	return &Aggregator{window: window, grace: grace, open: map[group]*pane{}}
}

// Add puts a reading in its window.
func (a *Aggregator) Add(s Sensor, r Reading) {
	at := r.At.UnixNano()
	from := at - at%int64(a.window)
	if !a.now.IsZero() && from+int64(a.window+a.grace) <= a.now.UnixNano() {
		a.Late++
		return
	}
	g := group{s.Room, s.Kind, from}
	p := a.open[g]
	if p == nil {
		p = &pane{unit: r.Unit, seen: map[readingKey]struct{}{}, sensors: map[string]struct{}{},
			min: math.Inf(1), max: math.Inf(-1)}
		a.open[g] = p
	}
	key := readingKey{r.Sensor, r.Seq, at}
	if _, again := p.seen[key]; again {
		p.duplicates++
		return
	}
	p.seen[key] = struct{}{}
	p.sensors[r.Sensor] = struct{}{}
	p.sum += r.Value
	p.min, p.max = min(p.min, r.Value), max(p.max, r.Value)
}

// Close gives the summaries of the windows that ended at least grace ago, the oldest first.
func (a *Aggregator) Close(now time.Time) []Summary {
	a.now = now
	return a.take(func(from int64) bool { return from+int64(a.window+a.grace) <= now.UnixNano() })
}

// CloseAll gives the summaries of every window, also of those that have not ended.
func (a *Aggregator) CloseAll() []Summary {
	return a.take(func(int64) bool { return true })
}

func (a *Aggregator) take(ready func(from int64) bool) []Summary {
	var out []Summary
	for g, p := range a.open {
		if !ready(g.from) {
			continue
		}
		from := time.Unix(0, g.from).UTC()
		n := len(p.seen)
		out = append(out, Summary{g.room, g.kind, p.unit, from, from.Add(a.window), n, p.duplicates, len(p.sensors),
			p.min, math.Round(p.sum/float64(n)*100) / 100, p.max})
		delete(a.open, g)
	}
	slices.SortFunc(out, func(a, b Summary) int {
		return cmp.Or(a.From.Compare(b.From), cmp.Compare(a.Room, b.Room), cmp.Compare(a.Kind, b.Kind))
	})
	return out
}
