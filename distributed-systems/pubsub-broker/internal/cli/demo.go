package cli

import (
	"context"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net"
	"slices"
	"strings"
	"sync"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/broker"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/client"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/internal/lossy"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/iot"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/topic"
)

// scene is one step of the tour. play prints what it shows and gives an error when it is not what the scene
// describes.
type scene struct {
	title, explain string
	play           func(d *stage) error
	retry          time.Duration // of the broker, when the scene is about it
}

// stage is what a scene has to work with: a broker of its own, whose packets can be printed.
type stage struct {
	*runner
	ctx    context.Context
	broker *broker.Broker
	addr   string

	mu      sync.Mutex
	tracing bool
	traced  []string
	close   []func()
}

const demoPatience = 20 * time.Second

func (r *runner) demo(args []string) (int, error) {
	f := r.flags("demo", "", "a scripted tour, without input")
	if err := parseAll(f, args); err != nil {
		return ExitOK, err
	}
	for i, s := range scenes {
		fmt.Fprintf(r.Stdout, "%s %s\n%s\n", r.p.cyan(fmt.Sprintf("━━ %d/%d", i+1, len(scenes))), r.p.bold(s.title),
			r.p.dim(wrap(s.explain, 100, "   ")))
		if err := r.play(s); err != nil {
			fmt.Fprintf(r.Stdout, "%s %v\n", r.p.red("✘"), err)
			return 0, fmt.Errorf("scene %d did not show what it describes", i+1)
		}
		fmt.Fprintln(r.Stdout)
	}
	fmt.Fprintf(r.Stdout, "%s all %d scenes showed what they describe.\n", r.p.green("✔"), len(scenes))
	return ExitOK, nil
}

func (r *runner) play(s scene) error {
	ctx, cancel := context.WithTimeout(r.ctx, demoPatience)
	defer cancel()
	d := &stage{runner: r, ctx: ctx}
	l, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		return err
	}
	d.addr = l.Addr().String()
	d.broker = broker.New(broker.Options{Retry: s.retry, Trace: d.packet})
	go d.broker.Serve(l)
	defer d.broker.Close()
	defer func() {
		for i := len(d.close) - 1; i >= 0; i-- {
			d.close[i]()
		}
	}()
	return s.play(d)
}

// packet keeps each packet of the broker as a line, and prints it while tracing is on.
func (d *stage) packet(client string, in bool, p packet.Packet) {
	arrow, plain := d.p.green("→ broker"), "→"
	if !in {
		arrow, plain = d.p.blue("← broker"), "←"
	}
	d.mu.Lock()
	defer d.mu.Unlock()
	d.traced = append(d.traced, fmt.Sprintf("%s %s %v", client, plain, p))
	if d.tracing {
		fmt.Fprintf(d.Stdout, "   %-8s %s  %v\n", client, arrow, p)
	}
}

func (d *stage) trace(on bool) {
	d.mu.Lock()
	d.tracing = on
	d.mu.Unlock()
}

func (d *stage) say(format string, args ...any) { fmt.Fprintf(d.Stdout, "   "+format+"\n", args...) }

// until waits for a condition, and what names it when it does not come.
func (d *stage) until(what string, ok func() bool) error {
	for !ok() {
		select {
		case <-time.After(2 * time.Millisecond):
		case <-d.ctx.Done():
			return fmt.Errorf("%s did not happen", what)
		}
	}
	return nil
}

// saw tells how many packets had this text.
func (d *stage) saw(text string) int {
	d.mu.Lock()
	defer d.mu.Unlock()
	n := 0
	for _, line := range d.traced {
		if strings.Contains(line, text) {
			n++
		}
	}
	return n
}

// guest is a client of a scene, with what it got.
type guest struct {
	*client.Client
	mu  sync.Mutex
	got []client.Message
}

func (g *guest) count() int {
	g.mu.Lock()
	defer g.mu.Unlock()
	return len(g.got)
}

func (g *guest) texts() string {
	g.mu.Lock()
	defer g.mu.Unlock()
	var out []string
	for _, m := range g.got {
		text := m.Topic + "=" + string(m.Payload)
		if m.Dup {
			text += " (dup)"
		}
		if m.Retain {
			text += " (retained)"
		}
		out = append(out, text)
	}
	return strings.Join(out, ", ")
}

func (d *stage) guest(addr string, opts client.Options, filters ...string) (*guest, error) {
	g := &guest{}
	opts.OnMessage = func(m client.Message) {
		g.mu.Lock()
		g.got = append(g.got, m)
		g.mu.Unlock()
	}
	c, err := client.Connect(d.ctx, addr, opts)
	if err != nil {
		return nil, err
	}
	g.Client = c
	d.close = append(d.close, c.Abort)
	for _, f := range filters {
		if _, err := c.Subscribe(d.ctx, packet.Subscription{Filter: f, QoS: 1}); err != nil {
			return nil, err
		}
	}
	return g, nil
}

// expect compares what a guest has with what the scene says.
func expect(who string, got, want string) error {
	if got != want {
		return fmt.Errorf("%s has %q, and not %q", who, got, want)
	}
	return nil
}

var scenes = []scene{
	{"Topics and wildcards",
		"A topic is a path. In a filter, + stands for one level and # for all that follow. Topics that start with $ belong to the broker, and a wildcard in the first level does not reach them.",
		func(d *stage) error {
			names := []string{"spa/hot-tub/noise", "spa/hot-tub", "spa", "lobby/hot-tub/noise", "$SYS/broker/uptime"}
			want := map[string]string{"spa/hot-tub/noise": "✔✘✘✘✘", "spa/+/noise": "✔✘✘✘✘", "spa/#": "✔✔✔✘✘", "+/hot-tub/#": "✔✔✘✔✘",
				"#": "✔✔✔✔✘", "$SYS/#": "✘✘✘✘✔"}
			table := grid{header: append([]string{"filter"}, names...), colour: func(row, col int, text string) string {
				switch text {
				case "✔":
					return d.p.green(text)
				case "✘":
					return d.p.red(text)
				}
				return text
			}}
			for _, f := range []string{"spa/hot-tub/noise", "spa/+/noise", "spa/#", "+/hot-tub/#", "#", "$SYS/#"} {
				row, marks := []string{f}, ""
				for _, n := range names {
					mark := "✘"
					if topic.Match(f, n) {
						mark = "✔"
					}
					row, marks = append(row, mark), marks+mark
				}
				table.rows = append(table.rows, row)
				if err := expect("the filter "+f, marks, want[f]); err != nil {
					return err
				}
			}
			fmt.Fprint(d.Stdout, table.String())
			return nil
		}, 0},
	{"The bytes of a message",
		"MQTT packets are small: a byte with the type and four flags, the length of the rest, and the rest. This reading takes 27 bytes, and 14 of them are its topic.",
		func(d *stage) error {
			p := &packet.Publish{Topic: "spa/otto/noise", Payload: []byte("31.4 dB"), QoS: 1, ID: 10, Retain: true}
			data, err := packet.Append(nil, p)
			if err != nil {
				return err
			}
			fmt.Fprint(d.Stdout, indent(hex.Dump(data)))
			d.say("33        type 3 (PUBLISH), DUP 0, QoS 1, RETAIN 1")
			d.say("19        25 bytes follow")
			d.say("00 0e …   the topic, 14 bytes")
			d.say("00 0a     packet identifier 10, which the PUBACK repeats")
			d.say("33 31 …   the payload, to the end")
			return expect("the packet", hex.EncodeToString(data), "3319000e7370612f6f74746f2f6e6f697365000a33312e34206442")
		}, 0},
	{"Publish and subscribe",
		"otto does not know who listens, and the listeners do not know otto. These are all the packets of the broker. The masseur hears everything of the hot tub with QoS 1, and answers each message with a PUBACK.",
		func(d *stage) error {
			d.trace(true)
			masseur, err := d.guest(d.addr, client.Options{ID: "masseur"}, "spa/hot-tub/#")
			if err != nil {
				return err
			}
			otto, err := d.guest(d.addr, client.Options{ID: "otto"})
			if err != nil {
				return err
			}
			if err := otto.Publish(d.ctx, "spa/hot-tub/noise", []byte("31.4"), 1, false); err != nil {
				return err
			}
			if err := otto.Publish(d.ctx, "spa/nap-room/noise", []byte("12.0"), 1, false); err != nil {
				return err
			}
			if err := d.until("the PUBACK of the masseur", func() bool { return d.saw("masseur → PUBACK") == 1 }); err != nil {
				return err
			}
			otto.Disconnect()
			err = d.until("the goodbye of otto", func() bool { return d.saw("otto → DISCONNECT") == 1 })
			d.trace(false)
			if err != nil {
				return err
			}
			return expect("the masseur", masseur.texts(), "spa/hot-tub/noise=31.4")
		}, 0},
	{"A PUBACK gets lost",
		"The link between the masseur and the broker loses the first two PUBACKs. The broker cannot know whether the message or the answer was lost, so it sends the message again, with DUP, until an answer comes. Nothing is lost, and the masseur has it three times: this is at least once.",
		func(d *stage) error {
			lost := 0
			link, err := lossy.New(d.addr, func(up bool, p packet.Packet) bool {
				if up && p.Type() == packet.TypePuback && lost < 2 {
					lost++
					d.say("%s", d.p.red(fmt.Sprintf("masseur  ✘ lost    %v", p)))
					return true
				}
				return false
			})
			if err != nil {
				return err
			}
			d.close = append(d.close, link.Close)
			masseur, err := d.guest(link.Addr(), client.Options{ID: "masseur"}, "spa/#")
			if err != nil {
				return err
			}
			otto, err := d.guest(d.addr, client.Options{ID: "otto"})
			if err != nil {
				return err
			}
			d.trace(true)
			if err := otto.Publish(d.ctx, "spa/alarm", []byte("out of oranges"), 1, false); err != nil {
				return err
			}
			err = d.until("the PUBACK of the masseur", func() bool { return d.saw("masseur → PUBACK") == 1 })
			d.trace(false)
			if err != nil {
				return err
			}
			if got := masseur.texts(); !strings.HasPrefix(got, "spa/alarm=out of oranges, spa/alarm=out of oranges (dup), spa/alarm=out of oranges (dup)") {
				return fmt.Errorf("the masseur has %q", got)
			}
			return nil
		}, 300 * time.Millisecond},
	{"A client that comes back",
		"gus asked the broker to keep his session and then his battery ended. What came with QoS 1 waited for him; what came with QoS 0 did not.",
		func(d *stage) error {
			gus, err := d.guest(d.addr, client.Options{ID: "gus", Keep: true}, "spa/menu")
			if err != nil {
				return err
			}
			gus.Abort()
			if err := d.until("the end of the connection", func() bool { return d.broker.Counters().Clients == 0 }); err != nil {
				return err
			}
			kitchen, err := d.guest(d.addr, client.Options{ID: "kitchen"})
			if err != nil {
				return err
			}
			for _, m := range []struct {
				text string
				qos  byte
			}{{"watermelon", 1}, {"rumour: more watermelon", 0}, {"orange", 1}} {
				d.say("kitchen publishes %q with QoS %d", m.text, m.qos)
				if err := kitchen.Publish(d.ctx, "spa/menu", []byte(m.text), m.qos, false); err != nil {
					return err
				}
			}
			gus, err = d.guest(d.addr, client.Options{ID: "gus", Keep: true})
			if err != nil {
				return err
			}
			if err := d.until("the delivery of what waited", func() bool { return gus.count() == 2 }); err != nil {
				return err
			}
			d.say("gus is back, the session was there: %v", gus.SessionPresent)
			d.say("gus has %s", gus.texts())
			return expect("gus", gus.texts(), "spa/menu=watermelon, spa/menu=orange")
		}, 0},
	{"Retained messages and a last will",
		"A sensor that connects leaves a will with the broker and a retained \"online\". When it goes away without a word, the broker publishes the will, and whoever subscribes later finds it there.",
		func(d *stage) error {
			status := "spa/status/mildred"
			desk, err := d.guest(d.addr, client.Options{ID: "desk"}, "spa/status/+")
			if err != nil {
				return err
			}
			mildred, err := d.guest(d.addr, client.Options{ID: "mildred",
				Will: &packet.Will{Topic: status, Payload: []byte("offline"), QoS: 1, Retain: true}})
			if err != nil {
				return err
			}
			if err := mildred.Publish(d.ctx, status, []byte("online"), 1, true); err != nil {
				return err
			}
			if err := d.until("the first status", func() bool { return desk.count() == 1 }); err != nil {
				return err
			}
			d.say("mildred falls into the orange pool")
			mildred.Abort()
			if err := d.until("the will", func() bool { return desk.count() == 2 }); err != nil {
				return err
			}
			late, err := d.guest(d.addr, client.Options{ID: "late"}, "spa/status/+")
			if err != nil {
				return err
			}
			if err := d.until("the retained message", func() bool { return late.count() == 1 }); err != nil {
				return err
			}
			d.say("the desk heard   %s", desk.texts())
			d.say("a late guest has %s", late.texts())
			if err := expect("the desk", desk.texts(), status+"=online, "+status+"=offline"); err != nil {
				return err
			}
			return expect("the late guest", late.texts(), status+"=offline (retained)")
		}, 0},
	{"Sensors, and an edge node",
		"Six sensors measure twenty times each with QoS 1, over a link that loses every fourth PUBACK on its way to the sensors. They send those readings again, and the edge node takes the duplicates out before it counts.",
		func(d *stage) error {
			const sensors, readings = 6, 20
			acks := 0
			link, err := lossy.New(d.addr, func(up bool, p packet.Packet) bool {
				if up || p.Type() != packet.TypePuback {
					return false
				}
				acks++
				return acks%4 == 0
			})
			if err != nil {
				return err
			}
			d.close = append(d.close, link.Close)
			desk, err := d.guest(d.addr, client.Options{ID: "desk"}, "spa/summary/#")
			if err != nil {
				return err
			}
			ctx, stop := context.WithCancel(d.ctx)
			defer stop()
			edge := make(chan error, 1)
			go func() {
				edge <- iot.RunEdge(ctx, d.addr, iot.EdgeOptions{Window: time.Hour, Log: func(string) {}})
			}()
			if err := d.until("the subscription of the edge node", func() bool { return d.saw("edge ← SUBACK") == 1 }); err != nil {
				return err
			}
			var wg sync.WaitGroup
			errs := make(chan error, sensors)
			for _, s := range iot.Spa(sensors) {
				wg.Go(func() {
					errs <- iot.RunSensor(d.ctx, link.Addr(), s, iot.SensorOptions{Every: 10 * time.Millisecond, Count: readings,
						QoS: 1, Retry: 50 * time.Millisecond, Seed: 1, Log: func(string) {}})
				})
			}
			wg.Wait()
			for range sensors {
				if err := <-errs; err != nil {
					return err
				}
			}
			// The edge node acknowledges a reading when it has counted it, and may stop when nothing waits for it.
			if err := d.until("the PUBACKs of the edge node", func() bool { return d.broker.Idle("edge") }); err != nil {
				return err
			}
			stop()
			if err := <-edge; err != nil {
				return err
			}
			total, duplicates, groups := 0, 0, map[string]bool{}
			check := func() bool {
				total, duplicates = 0, 0
				desk.mu.Lock()
				defer desk.mu.Unlock()
				for _, m := range desk.got {
					var s iot.Summary
					if json.Unmarshal(m.Payload, &s) == nil {
						total, duplicates, groups[m.Topic] = total+s.Readings, duplicates+s.Duplicates, true
					}
				}
				return total >= sensors*readings
			}
			if err := d.until("the arrival of every reading", check); err != nil {
				return err
			}
			desk.mu.Lock()
			for _, m := range desk.got[:3] {
				d.say("%s %s", d.p.cyan(m.Topic), m.Payload)
			}
			desk.mu.Unlock()
			d.say("… and %d more", desk.count()-3)
			d.say("%d readings were measured, the edge node counted %d, and it took duplicates out: %v", sensors*readings, total, duplicates > 0)
			if total != sensors*readings || duplicates == 0 || len(groups) != sensors {
				return fmt.Errorf("%d readings, %d duplicates and %d topics", total, duplicates, len(groups))
			}
			return nil
		}, 0},
	{"The dashboard",
		"pubsub watch draws this again every second, from the messages of the spa and the counters that the broker publishes under $SYS. Here its clock is simulated.",
		func(d *stage) error {
			now := time.Date(2026, time.March, 14, 15, 0, 0, 0, time.Local)
			b := newBoard(now)
			spa := iot.Spa(5)
			a := iot.NewAggregator(10*time.Second, 0)
			var signals []*iot.Signal
			for _, s := range spa {
				g, err := iot.NewSignal(s, 1)
				if err != nil {
					return err
				}
				signals = append(signals, g)
				b.add(now, s.StatusTopic(), []byte("online"))
			}
			for second := range 13 {
				now = now.Add(time.Second)
				for i, s := range spa {
					r := signals[i].Next(s, now)
					if i == 2 && second == 7 {
						continue // this one gets lost
					}
					payload, err := json.Marshal(r)
					if err != nil {
						return err
					}
					b.add(now, s.ReadingTopic(), payload)
					a.Add(s, r)
				}
			}
			for _, s := range a.Close(now) {
				payload, err := json.Marshal(s)
				if err != nil {
					return err
				}
				b.add(now, s.Topic(), payload)
			}
			b.add(now, spa[3].StatusTopic(), []byte("offline"))
			for name, value := range map[string]string{"uptime": "13", "clients/connected": "6", "subscriptions/count": "2",
				"messages/stored": "14", "publish/messages/received": "69", "publish/messages/sent": "138",
				"publish/messages/resent": "0", "publish/messages/dropped": "0"} {
				b.add(now, "$SYS/broker/"+name, []byte(value))
			}
			text := b.render(d.p, "127.0.0.1:1883", now.Add(200*time.Millisecond))
			fmt.Fprint(d.Stdout, text)
			for _, want := range []string{"4.8 messages/s", "● otto hot-tub temperature 39.6 °C", "○ gus", "steam-room noise 15:00:00–15:00:10 8"} {
				if !strings.Contains(squeeze(stripANSI(text)), want) {
					return fmt.Errorf("the dashboard does not show %q", want)
				}
			}
			return nil
		}, 0},
	{"Bytes that are not MQTT",
		"Somebody sends a web request, somebody announces a packet of 256 MiB, somebody speaks MQTT 5, and somebody stops in the middle of a word. The broker closes those connections and goes on with the others.",
		func(d *stage) error {
			masseur, err := d.guest(d.addr, client.Options{ID: "masseur"}, "spa/#")
			if err != nil {
				return err
			}
			const hello = "\x10\x0d\x00\x04MQTT\x04\x02\x00\x00\x00\x01x"
			for _, c := range []struct{ name, bytes, want string }{
				{"a web request", "GET / HTTP/1.1\r\n\r\n", "closed"},
				{"a packet of 256 MiB", hello + "\x30\xff\xff\xff\x7f", "20020000, closed"},
				{"MQTT 5", "\x10\x0e\x00\x04MQTT\x05\x02\x00\x00\x00\x00\x01x", "20020001, closed"},
				{"a topic with a wildcard", hello + "\x30\x07\x00\x05spa/#", "20020000, closed"},
				{"half a packet", hello + "\x30\x50\x00\x05spa", "20020000, closed"},
			} {
				nc, err := net.Dial("tcp", d.addr)
				if err != nil {
					return err
				}
				nc.SetDeadline(time.Now().Add(demoPatience))
				io.WriteString(nc, c.bytes)
				if c.name == "half a packet" {
					nc.(*net.TCPConn).CloseWrite()
				}
				// A connection that is closed with bytes left to read ends with an error instead of the end.
				answer, _ := io.ReadAll(nc)
				nc.Close()
				got := strings.TrimPrefix(hex.EncodeToString(answer)+", closed", ", ")
				d.say("%-24s the broker answers: %s", c.name, got)
				if got != c.want && got != "closed" {
					return expect("the sender of "+c.name, got, c.want)
				}
			}
			otto, err := d.guest(d.addr, client.Options{ID: "otto"})
			if err != nil {
				return err
			}
			if err := otto.Publish(d.ctx, "spa/news", []byte("all is calm"), 1, false); err != nil {
				return err
			}
			if err := d.until("the last message", func() bool { return masseur.count() == 1 }); err != nil {
				return errors.New("the broker did not survive")
			}
			d.say("the masseur has %s", masseur.texts())
			return expect("the masseur", masseur.texts(), "spa/news=all is calm")
		}, 0},
	{"All of it, as processes",
		"pubsub up starts the broker on a free port, a subscriber, the edge node and the sensors, each as a process of its own, and stops them in the reverse order.",
		func(d *stage) error {
			var out transcript
			ctx, stop := context.WithCancel(d.ctx)
			defer stop()
			child := *d.runner
			child.ctx, child.Stdout, child.p = ctx, &out, false
			wants := []string{"broker     │ listening on 127.0.0.1:", "edge       │ the edge node summarises", "subscriber │", "spa/summary/hot-tub/temperature"}
			go func() {
				d.until("the first summary", func() bool {
					return !slices.ContainsFunc(wants, func(w string) bool { return !strings.Contains(out.String(), w) })
				})
				stop()
			}()
			if status, err := child.up([]string{"--every", "100ms", "--window", "1s", "--sensors", "3"}); err != nil || status != ExitOK {
				return fmt.Errorf("up ended with %d: %w\n%s", status, err, out.String())
			}
			lines := strings.Split(strings.TrimSpace(out.String()), "\n")
			for i, line := range lines {
				if i < 14 {
					d.say("%s", line)
				}
			}
			if len(lines) > 14 {
				d.say("… %d more lines", len(lines)-14)
			}
			d.say("%s", lines[len(lines)-1])
			for _, want := range append(wants, "the broker stopped") {
				if !strings.Contains(out.String(), want) {
					return fmt.Errorf("no line has %q", want)
				}
			}
			return nil
		}, 0},
}

// transcript keeps what several goroutines write.
type transcript struct {
	mu sync.Mutex
	b  strings.Builder
}

func (t *transcript) Write(b []byte) (int, error) {
	t.mu.Lock()
	defer t.mu.Unlock()
	return t.b.Write(b)
}

func (t *transcript) String() string {
	t.mu.Lock()
	defer t.mu.Unlock()
	return t.b.String()
}

func indent(text string) string {
	return "   " + strings.TrimSuffix(strings.ReplaceAll(text, "\n", "\n   "), "   ")
}

func wrap(text string, width int, indent string) string {
	var lines []string
	line := indent
	for _, word := range strings.Fields(text) {
		if len([]rune(line))+len([]rune(word))+1 > width && line != indent {
			lines = append(lines, strings.TrimRight(line, " "))
			line = indent
		}
		line += word + " "
	}
	return strings.Join(append(lines, strings.TrimRight(line, " ")), "\n")
}

// squeeze turns every run of blanks into one space.
func squeeze(s string) string { return strings.Join(strings.Fields(s), " ") }
