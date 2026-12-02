package cli

import (
	"cmp"
	"encoding/json"
	"fmt"
	"slices"
	"strings"
	"sync"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/client"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/iot"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
)

// board is what the dashboard knows. It only gets messages, and the time from outside.
type board struct {
	start     time.Time
	sensors   map[string]*gauge
	summaries map[string]iot.Summary
	stats     map[string]string
	seconds   []int // messages in each second since the start
}

type gauge struct {
	sensor  iot.Sensor
	online  bool
	last    iot.Reading
	arrived time.Time
	values  []float64 // the last ones
	seen    int
	lost    int // readings whose number was jumped over
}

const trend = 12 // values in a sparkline

func newBoard(now time.Time) *board {
	return &board{start: now, sensors: map[string]*gauge{}, summaries: map[string]iot.Summary{}, stats: map[string]string{}}
}

// add takes one message.
func (b *board) add(now time.Time, topic string, payload []byte) {
	if name, ok := strings.CutPrefix(topic, "$SYS/broker/"); ok {
		b.stats[name] = string(payload)
		return
	}
	second := int(now.Sub(b.start) / time.Second)
	for len(b.seconds) <= second {
		b.seconds = append(b.seconds, 0)
	}
	b.seconds[second]++
	if id, ok := strings.CutPrefix(topic, "spa/status/"); ok {
		if id != "edge" {
			b.gauge(id).online = string(payload) == "online"
		}
		return
	}
	if strings.HasPrefix(topic, "spa/summary/") {
		var s iot.Summary
		if json.Unmarshal(payload, &s) == nil {
			b.summaries[topic] = s
		}
		return
	}
	s, r, err := iot.Parse(topic, payload)
	if err != nil {
		return
	}
	g := b.gauge(s.ID)
	if g.seen > 0 && r.Seq > g.last.Seq+1 {
		g.lost += r.Seq - g.last.Seq - 1
	}
	if r.Seq == g.last.Seq && r.At.Equal(g.last.At) {
		return // the same reading again
	}
	g.sensor, g.last, g.arrived, g.seen = s, r, now, g.seen+1
	g.values = append(g.values, r.Value)
	if len(g.values) > trend {
		g.values = g.values[1:]
	}
}

func (b *board) gauge(id string) *gauge {
	if b.sensors[id] == nil {
		b.sensors[id] = &gauge{sensor: iot.Sensor{ID: id, Room: "?", Kind: "?"}}
	}
	return b.sensors[id]
}

// spark draws values as bars of eight heights, from the lowest to the highest of them.
func spark(values []float64) string {
	if len(values) == 0 {
		return ""
	}
	low, high := slices.Min(values), slices.Max(values)
	var b strings.Builder
	for _, v := range values {
		level := 0
		if high > low {
			level = int((v - low) / (high - low) * 7.999)
		}
		b.WriteRune([]rune("▁▂▃▄▅▆▇█")[level])
	}
	return b.String()
}

// render draws the dashboard.
func (b *board) render(p paint, addr string, now time.Time) string {
	var out strings.Builder
	stat := func(name string) string { return cmp.Or(b.stats[name], "?") }
	fmt.Fprintf(&out, "%s  broker %s, up for %s s\n", p.bold("Capybara Spa"), addr, stat("uptime"))

	// The second that is running is not complete, so the rate is that of the ones before it.
	complete := int(now.Sub(b.start) / time.Second)
	seconds := slices.Clone(b.seconds)
	for len(seconds) < complete {
		seconds = append(seconds, 0)
	}
	seconds = seconds[:min(complete, len(seconds))]
	seconds = seconds[max(0, len(seconds)-30):]
	var bars []float64
	total := 0
	for _, n := range seconds[max(0, len(seconds)-5):] {
		total += n
	}
	for _, n := range seconds {
		bars = append(bars, float64(n))
	}
	rate := 0.0
	if len(seconds) > 0 {
		rate = float64(total) / float64(min(5, len(seconds)))
	}
	fmt.Fprintf(&out, "%s %.1f messages/s in the last 5 s  %s\n", p.green("▲"), rate, p.cyan(spark(bars)))
	fmt.Fprintf(&out, "clients %s, subscriptions %s, retained %s, received %s, sent %s, again %s, dropped %s\n\n",
		stat("clients/connected"), stat("subscriptions/count"), stat("messages/stored"), stat("publish/messages/received"),
		stat("publish/messages/sent"), stat("publish/messages/resent"), stat("publish/messages/dropped"))

	sensors := make([]*gauge, 0, len(b.sensors))
	for _, g := range b.sensors {
		sensors = append(sensors, g)
	}
	slices.SortFunc(sensors, func(a, b *gauge) int {
		return cmp.Or(cmp.Compare(a.sensor.Room, b.sensor.Room), cmp.Compare(a.sensor.Kind, b.sensor.Kind), cmp.Compare(a.sensor.ID, b.sensor.ID))
	})
	const most = 24
	table := grid{header: []string{"", "sensor", "room", "kind", "latest", "age", "trend", "lost"}}
	for _, g := range sensors[:min(most, len(sensors))] {
		dot := "○"
		if g.online {
			dot = "●"
		}
		row := []string{dot, g.sensor.ID, g.sensor.Room, g.sensor.Kind, "", "", "", ""}
		if g.seen > 0 {
			row[4] = fmt.Sprintf("%g %s", g.last.Value, g.last.Unit)
			row[5] = fmt.Sprintf("%.1f s", now.Sub(g.arrived).Seconds())
			row[6] = spark(g.values)
			row[7] = fmt.Sprint(g.lost)
		}
		table.rows = append(table.rows, row)
	}
	table.colour = func(row, col int, text string) string {
		switch {
		case row < 0:
			return p.bold(text)
		case col == 0 && text == "●":
			return p.green(text)
		case col == 0:
			return p.red(text)
		case col == 6:
			return p.cyan(text)
		}
		return text
	}
	out.WriteString(table.String())
	if len(sensors) > most {
		fmt.Fprintf(&out, "  … and %d more sensors\n", len(sensors)-most)
	}

	if len(b.summaries) > 0 {
		var all []iot.Summary
		for _, s := range b.summaries {
			all = append(all, s)
		}
		slices.SortFunc(all, func(a, b iot.Summary) int { return cmp.Compare(a.Topic(), b.Topic()) })
		table := grid{header: []string{"room", "kind", "last window", "readings", "min", "mean", "max"},
			colour: func(row, col int, text string) string {
				if row < 0 {
					return p.bold(text)
				}
				return text
			}}
		for _, s := range all {
			table.rows = append(table.rows, []string{s.Room, s.Kind,
				s.From.Local().Format("15:04:05") + "–" + s.To.Local().Format("15:04:05"), fmt.Sprint(s.Readings),
				fmt.Sprintf("%.1f", s.Min), fmt.Sprintf("%.2f", s.Mean), fmt.Sprintf("%.1f %s", s.Max, s.Unit)})
		}
		out.WriteString("\n" + table.String())
	}
	return out.String()
}

func (r *runner) watch(args []string) (int, error) {
	f := r.flags("watch", "", "a dashboard of the spa, until Ctrl+C")
	addr := addrFlag(f)
	every := f.Duration("every", time.Second, "`time` between two drawings")
	limit := f.Duration("for", 0, "stop after this `time`")
	if err := parseAll(f, args); err != nil {
		return ExitOK, err
	}
	if *every < 50*time.Millisecond {
		return 0, mistake{fmt.Errorf("--every has to be 50ms or more")}
	}
	ctx, cancel := r.limited(*limit, false)
	defer cancel()
	var mu sync.Mutex
	b := newBoard(time.Now())
	c, err := client.Connect(ctx, *addr, client.Options{KeepAlive: 30 * time.Second, OnMessage: func(m client.Message) {
		mu.Lock()
		b.add(time.Now(), m.Topic, m.Payload)
		mu.Unlock()
	}})
	if err != nil {
		return 0, err
	}
	defer c.Disconnect()
	if _, err := c.Subscribe(ctx, packet.Subscription{Filter: "spa/#"}, packet.Subscription{Filter: "$SYS/broker/#"}); err != nil {
		return 0, err
	}
	draw := func() {
		mu.Lock()
		text := b.render(r.p, *addr, time.Now())
		mu.Unlock()
		if r.Terminal {
			// Go to the top, clear the rest of each line, and then what the last drawing had below.
			text = "\x1b[H" + strings.ReplaceAll(text, "\n", "\x1b[K\n") + "\x1b[J"
		}
		fmt.Fprint(r.Stdout, text)
	}
	if r.Terminal {
		fmt.Fprint(r.Stdout, "\x1b[2J\x1b[?25l")
		defer fmt.Fprint(r.Stdout, "\x1b[?25h")
	}
	for {
		select {
		case <-time.After(*every):
			draw()
		case <-ctx.Done():
			draw()
			return ExitOK, nil
		case <-c.Done():
			return 0, fmt.Errorf("the connection ended: %w", c.Err())
		}
	}
}
