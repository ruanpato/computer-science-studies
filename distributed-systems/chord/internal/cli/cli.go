// Package cli is the chord command: it draws a ring, follows lookups, plays changes one by one, simulates many of them,
// and measures the load and the hops.
package cli

import (
	"cmp"
	"errors"
	"flag"
	"fmt"
	"io"
	"math"
	"os"
	"path/filepath"
	"slices"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/distributed-systems/chord"
	"github.com/ruanpato/computer-science-studies/distributed-systems/chord/internal/chart"
)

// The exit statuses.
const (
	ExitOK    = 0
	ExitNo    = 1 // a network that should have settled is not right
	ExitError = 2
)

// Env is what the command has around it.
type Env struct {
	Stdout, Stderr io.Writer
	Getenv         func(string) string
	WriteFile      func(name string, data []byte) error
	Color          bool // colours are wanted; --no-color and NO_COLOR still turn them off
}

// WriteFile writes a file, and the folder that it is in.
func WriteFile(name string, data []byte) error {
	if err := os.MkdirAll(filepath.Dir(name), 0o755); err != nil {
		return err
	}
	return os.WriteFile(name, data, 0o644)
}

const usage = `chord: a simulation of a distributed hash table on a ring of identifiers

Usage: chord COMMAND [FLAGS] [ARGUMENTS]

  ring              draw a small ring, with the owner of each key
  fingers NODE      the finger table of a node, each entry explained
  lookup KEY        the way of a lookup, node by node
  play EVENT...     joins, goodbyes, failures and rounds, one by one
  simulate          many changes and lookups from a seed
  load              how the keys are spread over the nodes, with virtual nodes too (--svg FILE: a chart)
  hops              how many nodes a lookup asks as the network grows (--svg FILE: a chart)
  demo              a scripted tour, without input
  help              this text; COMMAND --help lists the flags of a command

--no-color, or the NO_COLOR variable, turns the colours off.
`

type runner struct {
	Env
	p paint
}

// mistake is an error in the command line.
type mistake struct{ error }

func wrong(format string, args ...any) error { return mistake{fmt.Errorf(format, args...)} }

// Main runs the command and gives its exit status.
func Main(args []string, env Env) int {
	var rest []string
	for _, a := range args {
		if a == "--no-color" || a == "-no-color" {
			env.Color = false
		} else {
			rest = append(rest, a)
		}
	}
	r := &runner{Env: env, p: paint(env.Color && env.Getenv("NO_COLOR") == "")}
	if len(rest) == 0 {
		fmt.Fprint(env.Stdout, usage)
		return ExitError
	}
	help := func([]string) (int, error) { fmt.Fprint(env.Stdout, usage); return ExitOK, nil }
	run := map[string]func([]string) (int, error){
		"ring": r.ring, "fingers": r.fingers, "lookup": r.lookup, "play": r.play, "simulate": r.simulate,
		"load": r.load, "hops": r.hops, "demo": r.demo, "help": help, "--help": help, "-h": help,
	}[rest[0]]
	if run == nil {
		fmt.Fprintf(env.Stderr, "chord: there is no command %q; chord help lists them\n", rest[0])
		return ExitError
	}
	status, err := run(rest[1:])
	if err == nil || errors.Is(err, flag.ErrHelp) {
		return status
	}
	hint := ""
	if _, ok := errors.AsType[mistake](err); ok {
		hint = fmt.Sprintf("; chord %s --help lists the flags", rest[0])
	}
	fmt.Fprintf(env.Stderr, "chord %s: %v%s\n", rest[0], err, hint)
	return ExitError
}

// flags makes the flags of a command.
func (r *runner) flags(name, arguments, about string) *flag.FlagSet {
	f := flag.NewFlagSet(name, flag.ContinueOnError)
	f.SetOutput(io.Discard)
	f.Usage = func() {
		fmt.Fprintf(r.Stdout, "chord %s%s: %s\n\n", name, arguments, about)
		f.VisitAll(func(v *flag.Flag) {
			kind, text := flag.UnquoteUsage(v)
			line := fmt.Sprintf("  %-18s %s", "--"+v.Name+" "+strings.ToUpper(kind), text)
			if v.DefValue != "" && v.DefValue != "0" {
				line += " (" + v.DefValue + ")"
			}
			fmt.Fprintln(r.Stdout, line)
		})
	}
	return f
}

// parse reads the flags, which may come after the arguments, and checks the number of arguments.
func parse(f *flag.FlagSet, args []string, least, most int) ([]string, error) {
	var rest []string
	for {
		if err := f.Parse(args); err != nil {
			if errors.Is(err, flag.ErrHelp) {
				return nil, err
			}
			return nil, mistake{err}
		}
		if f.NArg() == 0 {
			break
		}
		rest = append(rest, f.Arg(0))
		args = f.Args()[1:]
	}
	if len(rest) < least || most >= 0 && len(rest) > most {
		return nil, wrong("it got %d arguments", len(rest))
	}
	return rest, nil
}

// sizes are the flags that describe a network.
type sizes struct {
	nodes, successors, copies, keys *int
	bits                            *uint
	seed                            *uint64
}

func sizeFlags(f *flag.FlagSet, nodes int, bits uint, keys int) sizes {
	return sizes{
		nodes:      f.Int("nodes", nodes, "`number` of nodes"),
		bits:       f.Uint("bits", bits, "`number` of bits of an identifier"),
		keys:       f.Int("keys", keys, "`number` of keys"),
		successors: f.Int("successors", 4, "`number` of successors that a node knows"),
		copies:     f.Int("copies", 3, "`number` of nodes that have a key, its owner among them"),
		seed:       f.Uint64("seed", 1, "seed (`number`)"),
	}
}

func (s sizes) options() chord.Options {
	return chord.Options{Bits: *s.bits, Successors: *s.successors, Copies: *s.copies}
}

// network makes a settled network, with its keys. A name whose place is taken gives way to the next one, so that a small
// ring can be full of nodes.
func (s sizes) network() (*chord.Network, error) {
	if err := chord.CheckBits(*s.bits); err != nil {
		return nil, mistake{err}
	}
	space := chord.Space{Bits: *s.bits}
	if *s.nodes < 1 || *s.nodes > 100000 || chord.ID(*s.nodes) > space.Size() {
		return nil, wrong("%d nodes do not fit on a ring of %d bits; there may be from 1 to 2^bits, and 100000 at most", *s.nodes, *s.bits)
	}
	if *s.keys < 0 {
		return nil, wrong("%d keys", *s.keys)
	}
	var names []string
	taken := map[chord.ID]bool{}
	for i := 0; len(names) < *s.nodes; i++ {
		if id := space.Hash(chord.NodeName(i)); !taken[id] {
			taken[id] = true
			names = append(names, chord.NodeName(i))
		}
	}
	w, err := chord.Bootstrap(s.options(), *s.seed, names)
	if err != nil {
		return nil, mistake{err}
	}
	for i := range *s.keys {
		if _, err := w.Put(w.IDs()[0], chord.KeyName(i), "crumbs"); err != nil {
			return nil, err
		}
	}
	w.Messages, w.Timeouts, w.Moved = 0, 0, 0
	return w, nil
}

// find gives a node by its name or its identifier.
func find(w *chord.Network, text string) (*chord.Node, error) {
	for _, id := range w.IDs() {
		if n := w.Node(id); n.Name == text || fmt.Sprint(id) == text {
			return n, nil
		}
	}
	return nil, wrong("there is no node %q; chord ring lists them", text)
}

func (r *runner) say(format string, args ...any) { fmt.Fprintf(r.Stdout, "  "+format+"\n", args...) }

// name writes a node as its name and its place.
func (r *runner) name(w *chord.Network, id chord.ID) string {
	if n := w.Node(id); n != nil {
		return fmt.Sprintf("%s (%d)", n.Name, id)
	}
	return fmt.Sprintf("somebody who is gone (%d)", id)
}

func (r *runner) ring(args []string) (int, error) {
	f := r.flags("ring", "", "draw a small ring, with the owner of each key")
	s := sizeFlags(f, 8, 6, 12)
	if _, err := parse(f, args, 0, 0); err != nil {
		return ExitOK, err
	}
	if *s.bits > 8 {
		return 0, wrong("a ring of %d bits is too large to draw: 8 is the most", *s.bits)
	}
	w, err := s.network()
	if err != nil {
		return 0, err
	}
	fmt.Fprint(r.Stdout, r.draw(w))
	table := grid{header: []string{"node", "place", "owns the places", "keys, with their places"}, colour: r.heading}
	for _, id := range w.IDs() {
		n := w.Node(id)
		from := id
		if before, ok := n.Predecessor(); ok {
			from = before
		}
		var keys []string
		for _, k := range n.Keys() {
			keys = append(keys, fmt.Sprintf("%s (%d)", k, w.Hash(k)))
		}
		table.rows = append(table.rows, []string{n.Name, fmt.Sprint(id),
			fmt.Sprintf("%d to %d", w.Add(from, 1), id), strings.Join(keys, ", ")})
	}
	fmt.Fprint(r.Stdout, "\n"+table.String())
	return ExitOK, nil
}

func (r *runner) heading(row, _ int, text string) string {
	if row < 0 {
		return r.p.bold(text)
	}
	return text
}

// draw puts the places of the ring on an ellipse, clockwise from the top, with the nodes as dots and their places next to
// them.
func (r *runner) draw(w *chord.Network) string {
	const rows, columns = 21, 64
	var canvas [rows][columns]string
	put := func(angle, scale float64, text string) {
		y := float64(rows-1)/2 - math.Cos(angle)*scale*(rows-5)/2
		x := float64(columns-1)/2 + math.Sin(angle)*scale*(columns-16)/2
		column := int(math.Round(x - float64(len([]rune(text))-1)/2))
		for i, c := range []rune(text) {
			canvas[int(math.Round(y))][column+i] = string(c)
		}
	}
	size := float64(w.Size())
	for id := range w.Size() {
		put(2*math.Pi*float64(id)/size, 1, "·")
	}
	for _, id := range w.IDs() {
		angle := 2 * math.Pi * float64(id) / size
		put(angle, 1, "●")
		put(angle, 1.22, fmt.Sprint(id))
	}
	put(0, 0.8, "0")
	var b strings.Builder
	for _, row := range canvas {
		var line strings.Builder
		for _, c := range row {
			switch c {
			case "":
				line.WriteString(" ")
			case "●":
				line.WriteString(r.p.green(c))
			case "·":
				line.WriteString(r.p.dim(c))
			default:
				line.WriteString(c)
			}
		}
		b.WriteString(strings.TrimRight("  "+line.String(), " ") + "\n")
	}
	return strings.Trim(b.String(), "\n") + "\n"
}

func (r *runner) fingers(args []string) (int, error) {
	f := r.flags("fingers", " NODE", "the finger table of a node, given by its name or its place")
	s := sizeFlags(f, 8, 6, 0)
	rest, err := parse(f, args, 1, 1)
	if err != nil {
		return ExitOK, err
	}
	w, err := s.network()
	if err != nil {
		return 0, err
	}
	n, err := find(w, rest[0])
	if err != nil {
		return 0, err
	}
	table := grid{header: []string{"finger", "first node from", "which is"}, colour: r.heading}
	for i, id := range n.Fingers() {
		table.rows = append(table.rows, []string{fmt.Sprint(i),
			fmt.Sprintf("%d + %d = %d", n.ID, chord.ID(1)<<i, w.Add(n.ID, 1<<i)), r.name(w, id)})
	}
	fmt.Fprint(r.Stdout, table.String())
	before, _ := n.Predecessor()
	r.say("different nodes among the %d fingers: %d; the successors: %v; the predecessor: %d", len(n.Fingers()),
		len(slices.Compact(slices.Sorted(slices.Values(n.Fingers())))), n.Successors(), before)
	return ExitOK, nil
}

func (r *runner) lookup(args []string) (int, error) {
	f := r.flags("lookup", " KEY", "the way of a lookup; KEY is any text, and a place when it is a number")
	s := sizeFlags(f, 8, 6, 0)
	from := f.String("from", "", "`node` that looks, by its name or its place; otherwise the first one")
	rest, err := parse(f, args, 1, 1)
	if err != nil {
		return ExitOK, err
	}
	w, err := s.network()
	if err != nil {
		return 0, err
	}
	start := w.Node(w.IDs()[0])
	if *from != "" {
		if start, err = find(w, *from); err != nil {
			return 0, err
		}
	}
	return ExitOK, r.way(w, start, rest[0])
}

// place gives the place of a key, which is itself when it is a number.
func place(w *chord.Network, key string) chord.ID {
	if n, err := strconv.ParseUint(key, 10, 64); err == nil && chord.ID(n) < w.Size() {
		return chord.ID(n)
	}
	return w.Hash(key)
}

// way prints a lookup, with the reason of each step.
func (r *runner) way(w *chord.Network, start *chord.Node, key string) error {
	id := place(w, key)
	route, err := w.Find(start.ID, id)
	if err != nil {
		return err
	}
	r.say("%s looks for the place %d", r.name(w, start.ID), id)
	for i, at := range route.Path[:len(route.Path)-1] {
		next := route.Path[i+1]
		n := w.Node(at)
		what := ""
		switch finger := slices.Index(n.Fingers(), next); {
		case w.Distance(start.ID, next) < w.Distance(start.ID, at):
			what = fmt.Sprintf("%s joined before it, and is nearer to %d", r.name(w, next), id)
		case w.Within(id, at, next):
			what = fmt.Sprintf("its successor is %s, and %d is between the two", r.name(w, next), id)
		default:
			what = fmt.Sprintf("its nearest node before %d is %s", id, r.name(w, next))
			if finger >= 0 {
				what += fmt.Sprintf(", finger %d", finger)
			}
		}
		r.say("%-22s %s", r.name(w, at), what)
	}
	r.say("%s it is at %s, after %d hops and %d questions to nodes that are gone", r.p.green("✔"), r.name(w, route.Owner), route.Hops(), route.Timeouts)
	return nil
}

func (r *runner) play(args []string) (int, error) {
	f := r.flags("play", " EVENT...", "events, in order: join:NAME, join:NAME@PLACE, leave:NODE, fail:NODE, get:KEY, get:KEY@NODE, round, settle, show, check")
	s := sizeFlags(f, 5, 6, 10)
	events, err := parse(f, args, 1, -1)
	if err != nil {
		return ExitOK, err
	}
	w, err := s.network()
	if err != nil {
		return 0, err
	}
	r.state(w)
	for _, e := range events {
		fmt.Fprintf(r.Stdout, "%s %s\n", r.p.cyan("▸"), r.p.bold(e))
		if err := r.event(w, e); err != nil {
			return 0, err
		}
	}
	if wrong := w.Check(); len(wrong) > 0 {
		r.say("%s %d things are not settled yet; a settle at the end finishes them", r.p.red("!"), len(wrong))
		return ExitNo, nil
	}
	return ExitOK, nil
}

func (r *runner) event(w *chord.Network, e string) error {
	verb, what, _ := strings.Cut(e, ":")
	what, where, hasWhere := strings.Cut(what, "@")
	moved := w.Moved
	switch verb {
	case "join":
		id := w.Hash(what)
		if hasWhere {
			n, err := strconv.ParseUint(where, 10, 64)
			if err != nil {
				return wrong("%q is not a place", where)
			}
			id = chord.ID(n)
		}
		if what == "" {
			return wrong("join needs a name, as in join:teapot")
		}
		var via chord.ID
		if w.Len() > 0 {
			via = w.IDs()[0]
		}
		n, err := w.JoinAt(what, id, via)
		if err != nil {
			return err
		}
		r.say("%s is there, and got %d keys", r.name(w, n.ID), w.Moved-moved)
	case "leave", "fail":
		n, err := find(w, what)
		if err != nil {
			return err
		}
		if verb == "leave" {
			if err := w.Leave(n.ID); err != nil {
				return err
			}
			r.say("%s said goodbye, and left %d keys with its successor", n.Name, w.Moved-moved)
		} else {
			if err := w.Fail(n.ID); err != nil {
				return err
			}
			r.say("%s is gone without a word, with %d keys", n.Name, len(n.Keys()))
		}
	case "get":
		if w.Len() == 0 {
			return chord.ErrEmpty
		}
		from := w.Node(w.IDs()[0])
		if hasWhere {
			var err error
			if from, err = find(w, where); err != nil {
				return err
			}
		}
		if err := r.way(w, from, what); err != nil {
			return err
		}
		if id := place(w, what); id != w.Hash(what) {
			return nil // a place, and not a key
		}
		_, found, _, err := w.Get(from.ID, what)
		if err != nil {
			return err
		}
		if found {
			r.say("  the value came")
		} else {
			r.say("  %s has no value", what)
		}
		return nil
	case "round":
		w.Round()
	case "settle":
		rounds, ok := w.Settle(1000)
		if !ok {
			return errors.New("the network did not come to rest in 1000 rounds")
		}
		r.say("the last change came in round %d", rounds)
	case "show":
	case "check":
		wrong := w.Check()
		for _, line := range wrong {
			r.say("%s %s", r.p.red("✘"), line)
		}
		if len(wrong) == 0 {
			r.say("%s every node knows what the whole list says", r.p.green("✔"))
		}
		return nil
	default:
		return wrong("there is no event %q", e)
	}
	r.state(w)
	return nil
}

// state prints what each node knows of its neighbours, and marks what is not right.
func (r *runner) state(w *chord.Network) {
	ring := w.Ring()
	table := grid{header: []string{"node", "place", "before it", "after it", "keys", "copies"}, colour: func(row, col int, text string) string {
		if strings.HasSuffix(text, "!") {
			return r.p.red(text)
		}
		return r.heading(row, col, text)
	}}
	for _, id := range w.IDs() {
		n := w.Node(id)
		before := "?"
		if p, ok := n.Predecessor(); ok {
			before = fmt.Sprint(p)
		}
		if want := ring.Previous(id); want != id && before != fmt.Sprint(want) {
			before += " !"
		}
		var after []string
		for _, s := range n.Successors() {
			after = append(after, fmt.Sprint(s))
		}
		list := strings.Join(after, " ")
		if want := ring.Next(id, 1); len(want) > 0 && n.Successor() != want[0] {
			list += " !"
		}
		table.rows = append(table.rows, []string{n.Name, fmt.Sprint(id), before, list, fmt.Sprint(len(n.Keys())), fmt.Sprint(n.Copies())})
	}
	fmt.Fprint(r.Stdout, table.String())
}

func (r *runner) simulate(args []string) (int, error) {
	f := r.flags("simulate", "", "in each round nodes join, say goodbye and fail, and others look keys up; then every node does its maintenance once")
	s := sizeFlags(f, 100, 32, 2000)
	rounds := f.Int("rounds", 200, "`number` of rounds")
	lookups := f.Int("lookups", 50, "`number` of lookups in each round")
	joins := f.Float64("joins", 2, "joins in each round, on `average`")
	leaves := f.Float64("leaves", 1, "goodbyes in each round, on `average`")
	fails := f.Float64("fails", 1, "failures in each round, on `average`")
	if _, err := parse(f, args, 0, 0); err != nil {
		return ExitOK, err
	}
	out, err := chord.Scenario{Options: s.options(), Seed: *s.seed, Nodes: *s.nodes, Keys: *s.keys, Rounds: *rounds, Lookups: *lookups,
		Joins: *joins, Leaves: *leaves, Fails: *fails}.Run()
	if err != nil {
		return 0, mistake{err}
	}
	table := grid{header: []string{"rounds", "joined", "left", "failed", "nodes", "lookups", "right owner", "found", "hops", "most", "gone", "questions per node and round"}, colour: r.heading}
	first := 1
	for _, t := range out.Tallies {
		looked := float64(max(t.Lookups, 1))
		table.rows = append(table.rows, []string{fmt.Sprintf("%d–%d", first, first+t.Rounds-1), fmt.Sprint(t.Joins), fmt.Sprint(t.Leaves), fmt.Sprint(t.Fails),
			fmt.Sprint(t.Nodes), fmt.Sprint(t.Lookups), fmt.Sprintf("%.1f %%", 100*float64(t.Right)/looked), fmt.Sprintf("%.1f %%", 100*float64(t.Found)/looked),
			fmt.Sprintf("%.2f", float64(t.Hops)/looked), fmt.Sprint(t.MaxHops), fmt.Sprint(t.Timeouts), fmt.Sprintf("%.1f", float64(t.Maintenance)/float64(t.NodeRounds))})
		first += t.Rounds
	}
	fmt.Fprint(r.Stdout, table.String())
	r.say("then, without changes, the last one to settle came in round %d; %d keys changed owner in all", out.Rounds, out.Moved)
	if out.Lost > 0 {
		r.say("%s %d of %d keys are lost: all the nodes that had them failed between two rounds", r.p.red("!"), out.Lost, *s.keys)
	} else {
		r.say("%s no key was lost", r.p.green("✔"))
	}
	if !out.Settled || len(out.Wrong) > 0 {
		r.say("%s %d things are wrong in the end", r.p.red("✘"), len(out.Wrong))
		return ExitNo, nil
	}
	r.say("%s in the end every node knows what the whole list says, and every key is at its owner, with its copies", r.p.green("✔"))
	return ExitOK, nil
}

func numbers(text string, least, most int) ([]int, error) {
	var out []int
	for part := range strings.SplitSeq(text, ",") {
		n, err := strconv.Atoi(strings.TrimSpace(part))
		if err != nil || n < least || n > most {
			return nil, wrong("%q is not a number from %d to %d", part, least, most)
		}
		out = append(out, n)
	}
	return out, nil
}

func (r *runner) load(args []string) (int, error) {
	f := r.flags("load", "", "the keys of each node, when a node has one place on the ring or several")
	nodes := f.Int("nodes", 100, "`number` of nodes")
	keys := f.Int("keys", 100000, "`number` of keys")
	bits := f.Uint("bits", 48, "`number` of bits of an identifier")
	list := f.String("virtual", "1,8,64", "up to three numbers of places for each node (`list`)")
	svg := f.String("svg", "", "write a chart to a `file`")
	if _, err := parse(f, args, 0, 0); err != nil {
		return ExitOK, err
	}
	virtual, err := numbers(*list, 1, 1000)
	if err == nil && len(virtual) > 3 {
		err = wrong("%d numbers of places: three are the most", len(virtual))
	}
	if err == nil {
		err = chord.CheckBits(*bits)
	}
	if err == nil && (*nodes < 1 || *nodes > 10000 || *keys < 1 || *keys > 10000000) {
		err = wrong("there may be from 1 to 10000 nodes, and from 1 to 10000000 keys")
	}
	if err != nil {
		return 0, err
	}
	drawing := chart.Chart{Title: "Keys of each node, from the fullest to the emptiest",
		Subtitle: fmt.Sprintf("%d keys on %d nodes, with 1 or more places on the ring for each node", *keys, *nodes),
		XLabel:   "nodes, in order of their load", YLabel: "keys"}
	table := grid{header: []string{"places", "least", "median", "most", "most ÷ mean", "deviation ÷ mean", "1/√places"}, colour: r.heading}
	var loads []chord.Load
	for _, v := range virtual {
		l, err := chord.Spread(chord.Space{Bits: *bits}, *nodes, v, *keys)
		if err != nil {
			return 0, mistake{err}
		}
		loads = append(loads, l)
		table.rows = append(table.rows, []string{fmt.Sprint(v), fmt.Sprint(l.Each[*nodes-1]), fmt.Sprint(l.Each[*nodes/2]), fmt.Sprint(l.Each[0]),
			fmt.Sprintf("%.2f", float64(l.Each[0])/l.Mean()), fmt.Sprintf("%.2f", l.Deviation()), fmt.Sprintf("%.2f", 1/math.Sqrt(float64(v)))})
		s := chart.Series{Name: places(v)}
		for i, n := range l.Each {
			s.Points = append(s.Points, chart.Point{X: float64(i + 1), Y: float64(n)})
		}
		drawing.Series = append(drawing.Series, s)
	}
	fmt.Fprint(r.Stdout, table.String())
	most := slices.MaxFunc(loads, func(a, b chord.Load) int { return cmp.Compare(a.Each[0], b.Each[0]) }).Each[0]
	for _, l := range loads {
		r.say("")
		r.say("%s", r.p.bold(places(l.Virtual)+" for each node: how many nodes have how many keys"))
		r.histogram(l.Each, most)
	}
	drawing.Reference = chart.Series{Name: "the mean", Points: []chart.Point{{X: 1, Y: loads[0].Mean()}, {X: float64(*nodes), Y: loads[0].Mean()}}}
	return ExitOK, r.save(*svg, drawing)
}

func places(n int) string {
	if n == 1 {
		return "1 place"
	}
	return fmt.Sprint(n, " places")
}

// histogram draws how many values are in each tenth of the way to most.
func (r *runner) histogram(values []int, most int) {
	const bars = 10
	width := max(1, (most+bars)/bars)
	count := make([]int, bars)
	for _, v := range values {
		count[min(v/width, bars-1)]++
	}
	widest := slices.Max(count)
	for i, n := range count {
		length := (n*40 + widest - 1) / widest
		r.say("%7d to %7d %4d %s", i*width, (i+1)*width-1, n, r.p.cyan(strings.Repeat("█", length)))
	}
}

func (r *runner) hops(args []string) (int, error) {
	f := r.flags("hops", "", "how many nodes a lookup asks as the network grows")
	list := f.String("nodes", "16,64,256,1024,4096", "numbers of nodes (`list`)")
	lookups := f.Int("lookups", 20000, "`number` of lookups in each network")
	seed := f.Uint64("seed", 1, "seed (`number`)")
	svg := f.String("svg", "", "write a chart to a `file`")
	if _, err := parse(f, args, 0, 0); err != nil {
		return ExitOK, err
	}
	sizes, err := numbers(*list, 1, 65536)
	if err == nil && *lookups < 1 {
		err = wrong("%d lookups", *lookups)
	}
	if err != nil {
		return 0, err
	}
	table := grid{header: []string{"nodes", "hops: mean", "½ log₂ nodes", "99 %", "most", "successor by successor"}, colour: r.heading}
	mean, high := chart.Series{Name: "mean", Dots: true}, chart.Series{Name: "99 % of the lookups", Dots: true}
	half := chart.Series{Name: "½ log₂ of the nodes"}
	for _, n := range sizes {
		h, err := chord.CountHops(chord.Options{Bits: 40}, *seed, n, *lookups)
		if err != nil {
			return 0, mistake{err}
		}
		log := math.Log2(float64(n)) / 2
		table.rows = append(table.rows, []string{fmt.Sprint(n), fmt.Sprintf("%.2f", h.Mean), fmt.Sprintf("%.2f", log), fmt.Sprint(h.High), fmt.Sprint(h.Max),
			fmt.Sprintf("%.0f", float64(n)/2)})
		mean.Points = append(mean.Points, chart.Point{X: float64(n), Y: h.Mean})
		high.Points = append(high.Points, chart.Point{X: float64(n), Y: float64(h.High)})
		half.Points = append(half.Points, chart.Point{X: float64(n), Y: log})
	}
	fmt.Fprint(r.Stdout, table.String())
	slices.SortFunc(mean.Points, byX)
	slices.SortFunc(high.Points, byX)
	slices.SortFunc(half.Points, byX)
	return ExitOK, r.save(*svg, chart.Chart{Title: "Nodes that a lookup asks", Subtitle: fmt.Sprintf("%d lookups in each network, from random nodes to random places", *lookups),
		XLabel: "nodes in the network", YLabel: "nodes asked", Log2X: true, Series: []chart.Series{mean, high}, Reference: half})
}

func byX(a, b chart.Point) int { return cmp.Compare(a.X, b.X) }

// save writes a chart, if it was asked for.
func (r *runner) save(name string, c chart.Chart) error {
	if name == "" {
		return nil
	}
	if err := r.WriteFile(name, []byte(c.SVG())); err != nil {
		return fmt.Errorf("cannot write the chart: %w", err)
	}
	r.say("the chart is in %s", name)
	return nil
}
