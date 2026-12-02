// Package cli is the pubsub command: the broker, the devices, the tools that look at the messages, and a demo.
package cli

import (
	"context"
	"errors"
	"flag"
	"fmt"
	"io"
	"net"
	"strings"
	"sync"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/broker"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/client"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/iot"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/topic"
)

// The exit statuses.
const (
	ExitOK    = 0
	ExitNo    = 1 // match: the filter does not match
	ExitError = 2
)

// Env is what the command has around it.
type Env struct {
	Stdin    io.Reader
	Stdout   io.Writer
	Stderr   io.Writer
	Getenv   func(string) string
	Color    bool // colours are wanted; --no-color and NO_COLOR still turn them off
	Terminal bool // the output is a terminal, where the dashboard can draw over itself
}

const usage = `pubsub: an MQTT 3.1.1 broker with QoS 0 and 1, and a spa of simulated devices

Usage: pubsub COMMAND [FLAGS] [ARGUMENTS]

  up                     start the broker, the sensors, the edge node and a subscriber, each as a process
  broker                 the broker alone
  sensors                simulated sensors that publish readings
  edge                   an edge node that publishes a summary of each window of time
  watch                  a dashboard with the rates, the latest readings and the summaries
  sub FILTER...          print the messages that match
  pub TOPIC MESSAGE      publish one message
  match FILTER TOPIC...  tell whether a filter matches a topic
  bench                  messages per second and latency as the number of clients grows
  demo                   a scripted tour, without input
  help                   this text; COMMAND --help lists the flags of a command

--no-color, or the NO_COLOR variable, turns the colours off.
`

// runner is one run of the command.
type runner struct {
	Env
	ctx context.Context
	p   paint
}

// mistake is an error in the command line.
type mistake struct{ error }

// Main runs the command and gives its exit status.
func Main(ctx context.Context, args []string, env Env) int {
	lock := &lockedWriter{w: env.Stdout}
	env.Stdout = lock
	var rest []string
	for _, a := range args {
		if a == "--no-color" || a == "-no-color" {
			env.Color = false
		} else {
			rest = append(rest, a)
		}
	}
	r := &runner{Env: env, ctx: ctx, p: paint(env.Color && env.Getenv("NO_COLOR") == "")}
	if len(rest) == 0 {
		fmt.Fprint(env.Stdout, usage)
		return ExitError
	}
	commands := map[string]func([]string) (int, error){
		"up": r.up, "broker": r.broker, "sensors": r.sensors, "edge": r.edge, "watch": r.watch, "sub": r.sub,
		"pub": r.pub, "match": r.match, "bench": r.bench, "demo": r.demo,
		"help": func([]string) (int, error) { fmt.Fprint(env.Stdout, usage); return ExitOK, nil },
	}
	commands["--help"], commands["-h"] = commands["help"], commands["help"]
	run := commands[rest[0]]
	if run == nil {
		fmt.Fprintf(env.Stderr, "pubsub: there is no command %q; pubsub help lists them\n", rest[0])
		return ExitError
	}
	status, err := run(rest[1:])
	var wrong mistake
	switch {
	case err == nil, errors.Is(err, flag.ErrHelp):
		return status
	case errors.As(err, &wrong):
		fmt.Fprintf(env.Stderr, "pubsub %s: %v; pubsub %s --help lists the flags\n", rest[0], err, rest[0])
	default:
		fmt.Fprintf(env.Stderr, "pubsub %s: %v\n", rest[0], err)
	}
	return ExitError
}

// lockedWriter takes whole lines from several goroutines.
type lockedWriter struct {
	mu sync.Mutex
	w  io.Writer
}

func (l *lockedWriter) Write(b []byte) (int, error) {
	l.mu.Lock()
	defer l.mu.Unlock()
	return l.w.Write(b)
}

// flags makes the flags of a command.
func (r *runner) flags(name, arguments, about string) *flag.FlagSet {
	f := flag.NewFlagSet(name, flag.ContinueOnError)
	f.SetOutput(io.Discard)
	f.Usage = func() {
		var b strings.Builder
		fmt.Fprintf(&b, "pubsub %s%s: %s\n\n", name, arguments, about)
		f.VisitAll(func(v *flag.Flag) {
			kind, text := flag.UnquoteUsage(v)
			text = strings.TrimSuffix(text, " ("+kind+")") // a name that is there only for the line of the flag
			line := "--" + v.Name + " " + strings.ToUpper(kind)
			fmt.Fprintf(&b, "  %-18s %s", line, text)
			if v.DefValue != "" && v.DefValue != "false" && v.DefValue != "0" && v.DefValue != "0s" {
				fmt.Fprintf(&b, " (%s)", v.DefValue)
			}
			b.WriteString("\n")
		})
		fmt.Fprint(r.Stdout, b.String())
	}
	return f
}

// parse reads the flags, which may come after the arguments, and gives the arguments.
func parse(f *flag.FlagSet, args []string) ([]string, error) {
	var rest []string
	for {
		if err := f.Parse(args); err != nil {
			if errors.Is(err, flag.ErrHelp) {
				return nil, err
			}
			return nil, mistake{err}
		}
		if f.NArg() == 0 {
			return rest, nil
		}
		rest = append(rest, f.Arg(0))
		args = f.Args()[1:]
	}
}

// parseAll is parse for a command without arguments.
func parseAll(f *flag.FlagSet, args []string) error {
	rest, err := parse(f, args)
	if err == nil && len(rest) > 0 {
		err = mistake{fmt.Errorf("%q is not a flag", rest[0])}
	}
	return err
}

const defaultAddr = "127.0.0.1:1883"

func addrFlag(f *flag.FlagSet) *string {
	return f.String("broker", defaultAddr, "`address` of the broker")
}

func qosFlag(f *flag.FlagSet) *int { return f.Int("qos", 1, "quality of service, 0 or 1 (`n`)") }

func checkQoS(q int) error {
	if q != 0 && q != 1 {
		return mistake{fmt.Errorf("QoS %d is not supported: use 0 or 1", q)}
	}
	return nil
}

// limited is a context that also ends after d, when d is not 0, and when the input ends, when stdin is true.
func (r *runner) limited(d time.Duration, stdin bool) (context.Context, context.CancelFunc) {
	if d <= 0 {
		d = 100 * 365 * 24 * time.Hour
	}
	ctx, cancel := context.WithTimeout(r.ctx, d)
	if stdin {
		go func() {
			io.Copy(io.Discard, r.Stdin)
			cancel()
		}()
	}
	return ctx, cancel
}

const stdinFlag = "until-stdin-ends"

func (r *runner) broker(args []string) (int, error) {
	f := r.flags("broker", "", "the broker, until Ctrl+C")
	addr := f.String("addr", defaultAddr, "`address` to listen on; port 0 lets the system choose")
	retry := f.Duration("retry", 5*time.Second, "`time` before a QoS 1 message without a PUBACK is sent again; 0 only when the client comes back")
	queue := f.Int("queue", 10000, "messages that may wait for one client (`n`)")
	window := f.Int("window", 20, "QoS 1 messages that may wait for a PUBACK of one client (`n`)")
	trace := f.Bool("trace", false, "print every packet")
	quiet := f.Bool("quiet", false, "print only the address")
	stdin := f.Bool(stdinFlag, false, "also stop when the input ends")
	if err := parseAll(f, args); err != nil {
		return ExitOK, err
	}
	if *queue < 1 || *window < 1 || *window > 1000 || *retry < 0 {
		return 0, mistake{errors.New("--queue has to be 1 or more, --window from 1 to 1000 and --retry not negative")}
	}
	if *retry == 0 {
		*retry = -1
	}
	opts := broker.Options{Retry: *retry, Queue: *queue, Window: *window, Stats: time.Second}
	if !*quiet {
		opts.Log = func(line string) { fmt.Fprintf(r.Stdout, "%s %s\n", r.clock(), line) }
	}
	if *trace {
		opts.Trace = r.trace
	}
	l, err := net.Listen("tcp", *addr)
	if err != nil {
		return 0, fmt.Errorf("cannot listen on %s: %w; choose another address with --addr", *addr, err)
	}
	ctx, cancel := r.limited(0, *stdin)
	defer cancel()
	fmt.Fprintf(r.Stdout, "%s%s\n", listening, l.Addr())
	b := broker.New(opts)
	stop := context.AfterFunc(ctx, b.Close)
	defer stop()
	if err := b.Serve(l); !errors.Is(err, broker.ErrClosed) {
		return 0, err
	}
	b.Close()
	c := b.Counters()
	fmt.Fprintf(r.Stdout, "the broker stopped: %d messages received, %d sent, %d of them again, %d dropped\n",
		c.Received, c.Sent, c.Resent, c.Dropped)
	return ExitOK, nil
}

// listening is the start of the first line of the broker, which up reads to know the port.
const listening = "listening on "

func (r *runner) clock() string { return r.p.dim(time.Now().Format("15:04:05.000")) }

// trace prints a packet with an arrow from its sender.
func (r *runner) trace(client string, in bool, p packet.Packet) {
	arrow := r.p.green("→ broker")
	if !in {
		arrow = r.p.blue("← broker")
	}
	fmt.Fprintf(r.Stdout, "%s %-16s %s  %v\n", r.clock(), client, arrow, p)
}

// rates reads a list such as "1s,noise=250ms": a time for every kind of sensor, and times for some kinds.
func rates(text string) (func(kind string) time.Duration, error) {
	every := map[string]time.Duration{"": time.Second}
	for _, kind := range iot.Kinds() {
		every[kind] = 0
	}
	for part := range strings.SplitSeq(text, ",") {
		kind, value, named := strings.Cut(part, "=")
		if !named {
			kind, value = "", part
		}
		if _, ok := every[kind]; !ok {
			return nil, mistake{fmt.Errorf("no sensor measures %q; the kinds are %s", kind, strings.Join(iot.Kinds(), ", "))}
		}
		d, err := time.ParseDuration(value)
		if err != nil || d < time.Millisecond {
			return nil, mistake{fmt.Errorf("%q is not a time between readings, such as 500ms or 2s", value)}
		}
		every[kind] = d
	}
	return func(kind string) time.Duration {
		if d := every[kind]; d > 0 {
			return d
		}
		return every[""]
	}, nil
}

func (r *runner) sensors(args []string) (int, error) {
	f := r.flags("sensors", "", "simulated sensors, until Ctrl+C or --count readings each")
	addr, qos := addrFlag(f), qosFlag(f)
	n := f.Int("n", 10, "number of sensors (`n`)")
	every := f.String("every", "1s", "`time` between readings, also by kind: 1s,noise=250ms")
	count := f.Int("count", 0, "readings of each sensor; 0 goes on (`n`)")
	seed := f.Uint64("seed", 1, "seed of the values (`n`)")
	stdin := f.Bool(stdinFlag, false, "also stop when the input ends")
	if err := parseAll(f, args); err != nil {
		return ExitOK, err
	}
	rate, err := rates(*every)
	if err == nil {
		err = checkQoS(*qos)
	}
	if err == nil && (*n < 1 || *n > 10000 || *count < 0) {
		err = mistake{errors.New("--n has to be from 1 to 10000 and --count not negative")}
	}
	if err != nil {
		return 0, err
	}
	ctx, cancel := r.limited(0, *stdin)
	defer cancel()
	fmt.Fprintf(r.Stdout, "%d sensors publish to %s with QoS %d\n", *n, *addr, *qos)
	var wg sync.WaitGroup
	for _, s := range iot.Spa(*n) {
		wg.Go(func() {
			err := iot.RunSensor(ctx, *addr, s, iot.SensorOptions{Every: rate(s.Kind), Count: *count, QoS: byte(*qos),
				Retry: 2 * time.Second, Seed: *seed, Log: r.line})
			if err != nil {
				r.line(fmt.Sprintf("%s stopped: %v", s.ID, err))
			}
		})
	}
	wg.Wait()
	return ExitOK, nil
}

func (r *runner) line(text string) { fmt.Fprintln(r.Stdout, text) }

func (r *runner) edge(args []string) (int, error) {
	f := r.flags("edge", "", "an edge node that summarises the readings, until Ctrl+C")
	addr := addrFlag(f)
	window := f.Duration("window", 5*time.Second, "length of a window (`time`)")
	grace := f.Duration("grace", 500*time.Millisecond, "how late a reading may be (`time`)")
	stdin := f.Bool(stdinFlag, false, "also stop when the input ends")
	if err := parseAll(f, args); err != nil {
		return ExitOK, err
	}
	if *window < 10*time.Millisecond || *grace < 0 {
		return 0, mistake{errors.New("--window has to be 10ms or more and --grace not negative")}
	}
	ctx, cancel := r.limited(0, *stdin)
	defer cancel()
	fmt.Fprintf(r.Stdout, "the edge node summarises %s in windows of %v\n", iot.Readings, *window)
	return ExitOK, iot.RunEdge(ctx, *addr, iot.EdgeOptions{Window: *window, Grace: *grace, Retry: 2 * time.Second, Log: r.line})
}

func (r *runner) sub(args []string) (int, error) {
	f := r.flags("sub", " FILTER...", "print the messages that match, until Ctrl+C or --count")
	addr, qos := addrFlag(f), qosFlag(f)
	id := f.String("id", "", "name of the client, with which the broker keeps the session (`name`)")
	count := f.Int("count", 0, "messages before it stops; 0 goes on (`n`)")
	limit := f.Duration("for", 0, "stop after this `time`")
	stdin := f.Bool(stdinFlag, false, "also stop when the input ends")
	filters, err := parse(f, args)
	if err == nil {
		err = checkQoS(*qos)
	}
	if err == nil && len(filters) == 0 {
		err = mistake{errors.New("which topics? Give a filter, such as 'spa/#'")}
	}
	for _, filter := range filters {
		if err == nil {
			err = topic.CheckFilter(filter)
		}
	}
	if err != nil {
		return ExitOK, err
	}
	ctx, cancel := r.limited(*limit, *stdin)
	defer cancel()
	seen := 0 // only OnMessage uses it
	connected := make(chan struct{})
	var c *client.Client
	c, err = client.Connect(ctx, *addr, client.Options{ID: *id, Keep: *id != "", KeepAlive: 30 * time.Second,
		OnMessage: func(m client.Message) {
			if *count > 0 && seen == *count {
				<-connected // the message is not shown, so it must not be acknowledged: wait for the end
				<-c.Done()
				return
			}
			seen++
			r.message(m)
			if seen == *count {
				cancel()
			}
		}})
	if err != nil {
		return 0, err
	}
	close(connected)
	defer c.Disconnect()
	var topics []packet.Subscription
	for _, filter := range filters {
		topics = append(topics, packet.Subscription{Filter: filter, QoS: byte(*qos)})
	}
	if _, err := c.Subscribe(ctx, topics...); err != nil && ctx.Err() == nil {
		return 0, err
	}
	select {
	case <-ctx.Done():
		return ExitOK, nil
	case <-c.Done():
		return 0, fmt.Errorf("the connection ended: %w", c.Err())
	}
}

// message prints one message.
func (r *runner) message(m client.Message) {
	marks := fmt.Sprint("q", m.QoS)
	if m.Dup {
		marks += " dup"
	}
	if m.Retain {
		marks += " retained"
	}
	fmt.Fprintf(r.Stdout, "%s %s %s %s\n", r.clock(), r.p.cyan(m.Topic), r.p.dim("["+marks+"]"), m.Payload)
}

func (r *runner) pub(args []string) (int, error) {
	f := r.flags("pub", " TOPIC MESSAGE", "publish one message")
	addr, qos := addrFlag(f), qosFlag(f)
	retain := f.Bool("retain", false, "let the broker keep it for new subscribers; an empty one erases it")
	rest, err := parse(f, args)
	if err == nil {
		err = checkQoS(*qos)
	}
	if err == nil && len(rest) != 2 {
		err = mistake{fmt.Errorf("it takes a topic and a message, and got %d arguments", len(rest))}
	}
	if err == nil {
		err = topic.CheckName(rest[0])
	}
	if err != nil {
		return ExitOK, err
	}
	c, err := client.Connect(r.ctx, *addr, client.Options{})
	if err != nil {
		return 0, err
	}
	defer c.Disconnect()
	ctx, cancel := context.WithTimeout(r.ctx, 10*time.Second)
	defer cancel()
	return ExitOK, c.Publish(ctx, rest[0], []byte(rest[1]), byte(*qos), *retain)
}

func (r *runner) match(args []string) (int, error) {
	f := r.flags("match", " FILTER TOPIC...", "tell whether a filter matches each topic")
	rest, err := parse(f, args)
	if err == nil && len(rest) < 2 {
		err = mistake{errors.New("it takes a filter and at least one topic")}
	}
	if err != nil {
		return ExitOK, err
	}
	if err := topic.CheckFilter(rest[0]); err != nil {
		return 0, err
	}
	status := ExitOK
	for _, name := range rest[1:] {
		if err := topic.CheckName(name); err != nil {
			return 0, err
		}
		if topic.Match(rest[0], name) {
			fmt.Fprintf(r.Stdout, "  %s %s\n", r.p.green("✔"), name)
		} else {
			fmt.Fprintf(r.Stdout, "  %s %s\n", r.p.red("✘"), name)
			status = ExitNo
		}
	}
	return status, nil
}
