// Package diagram draws the log of a run: as a table with a lane for each process, as a Mermaid graph of causes, and as a
// space-time diagram in SVG.
package diagram

import (
	"fmt"
	"html"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/clock"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/term"
)

// Options says what a timeline shows.
type Options struct {
	From   simnet.Time               // the first tick to show
	Clocks bool                      // the labels of the events and the values of the clocks
	Label  func(simnet.Event) string // for a drawing without clocks: a word about an event, or nothing
	Hide   func(simnet.Event) bool   // events that are in the log and not in the table; nil hides none
	Paint  term.Paint
}

// Timeline gives a table with a line for each event, in the order of the simulation, and a lane for each process: ● for
// an event that the process notices, ✕ for a crash, and a blank while it is down.
func Timeline(w *simnet.Network, h *clock.History, o Options) string {
	p := o.Paint
	g := term.Grid{Header: []string{"time", "", "what happens"}, Right: "100"}
	tags := make([]string, len(h.Names))
	up := make([]bool, len(h.Names))
	for i, name := range h.Names {
		tags[i], up[i] = clock.Tag(name), true
	}
	g.Header[1] = strings.Join(tags, " ")
	if o.Clocks {
		g.Header = append(g.Header, "event", "Lamport", "vector")
		g.Right = "100010"
	}
	lanes := func(at simnet.ID, mark string) string {
		cells := make([]string, len(tags))
		for i, tag := range tags {
			cell := " "
			if up[i] {
				cell = p.Dim("│")
			}
			if simnet.ID(i) == at {
				cell = mark
			}
			cells[i] = cell + strings.Repeat(" ", len([]rune(tag))-1)
		}
		return strings.Join(cells, " ")
	}
	next := 0 // the place in the history of the next event that a process notices
	skip := 0
	for i, e := range w.Log {
		at := -1
		if e.Kind.Noticed() {
			at = next
			next++
		}
		if e.Kind == simnet.Crash || e.Kind == simnet.Restart {
			up[e.Node] = e.Kind == simnet.Restart
		}
		if e.Time < o.From || i < skip || o.Hide != nil && o.Hide(e) {
			continue
		}
		text, row := w.String(e), ""
		switch e.Kind {
		case simnet.Crash:
			row, text = lanes(e.Node, p.Red("✕")), p.Red(h.Names[e.Node]+" "+text)
		case simnet.Drop:
			row, text = lanes(-1, ""), p.Yellow(text)
		case simnet.Split, simnet.Heal:
			row, text = lanes(-1, ""), p.Cyan(text)
		default:
			if e.Kind == simnet.Send && !o.Clocks {
				// Without labels, the same message to several processes is one line.
				for skip = i + 1; skip < len(w.Log); skip++ {
					n := w.Log[skip]
					if n.Kind != e.Kind || n.Node != e.Node || n.Time != e.Time || n.Message.Kind != e.Message.Kind {
						break
					}
					text += ", " + h.Names[n.Message.To]
				}
			}
			row, text = lanes(e.Node, p.Green("●")), h.Names[e.Node]+" "+text
			if o.Clocks && e.Kind == simnet.Receive {
				text += p.Dim(" (" + h.Events[h.Events[at].Cause].Label + ")")
			}
		}
		cells := []string{strconv.Itoa(int(e.Time)), row, text}
		if o.Clocks && at >= 0 {
			s := h.Events[at].Stamp()
			cells = append(cells, p.Cyan(h.Events[at].Label), strconv.Itoa(int(s.Lamport)), fmt.Sprint(s.Vector))
		}
		g.Add(cells...)
	}
	return g.String()
}

// Mermaid gives the events as a graph: a row for each process, and an arrow from each event to the next one of the same
// process and from each sending to its receipt. One event happened before another when a path of arrows leads there.
func Mermaid(h *clock.History) string {
	var b strings.Builder
	b.WriteString("flowchart LR\n")
	for p, name := range h.Names {
		fmt.Fprintf(&b, "    subgraph P%d[\"%s\"]\n", p, escape(name))
		for i, e := range h.Events {
			if int(e.Node) != p {
				continue
			}
			s := e.Stamp()
			fmt.Fprintf(&b, "        e%d[\"%s<br/>%d<br/>%s\"]\n", i, escape(e.Label), s.Lamport, strings.Trim(fmt.Sprint(s.Vector), "[]"))
			if e.Previous >= 0 {
				fmt.Fprintf(&b, "        e%d --> e%d\n", e.Previous, i)
			}
		}
		b.WriteString("    end\n")
	}
	for i, e := range h.Events {
		if e.Cause >= 0 {
			fmt.Fprintf(&b, "    e%d -.->|\"%s\"| e%d\n", e.Cause, escape(e.Message.Kind), i)
		}
	}
	return b.String()
}

func escape(s string) string { return strings.ReplaceAll(s, `"`, "#quot;") }

const style = `
  .run { --surface: #fcfcfb; --ink: #0b0b0b; --muted: #52514e; --line: #c9c8c3; --own: #52514e; --send: #2a78d6; --receive: #168a5f; --lost: #c8372d; }
  @media (prefers-color-scheme: dark) {
    .run { --surface: #1a1a19; --ink: #f0efec; --muted: #c3c2b7; --line: #55544f; --own: #c3c2b7; --send: #5a9ff0; --receive: #2fbf8b; --lost: #f0685e; }
  }
  .run { font-family: system-ui, sans-serif; font-size: 12px; }
  .title { font-size: 16px; font-weight: 600; fill: var(--ink); }
  .name { font-size: 14px; font-weight: 600; fill: var(--ink); }
  .text { fill: var(--muted); }
  .life { stroke: var(--line); stroke-width: 2; }
  .message { stroke: var(--send); stroke-width: 1.5; fill: none; marker-end: url(#tip); }
  .lost { stroke: var(--lost); stroke-width: 1.5; stroke-dasharray: 4 3; }
  .tip { fill: var(--send); }
  .cross { stroke: var(--lost); stroke-width: 2.5; fill: none; }
`

const (
	left, top, lane, plot = 110, 92, 84, 820
	mostWide              = 6000
)

// SVG gives a space-time diagram: time goes to the right, each process has a line, which is interrupted while it is down,
// and the messages go across. Each event has its text and its clocks as a tooltip. A message that is still on its way at the end
// has a short line.
func SVG(w *simnet.Network, h *clock.History, title string, o Options) string {
	shown := func(e simnet.Event) bool { return e.Time >= o.From && (o.Hide == nil || !o.Hide(e)) }
	end := max(w.Now(), o.From+1)
	room := 4.0
	if o.Clocks {
		room = 26
	}
	// Two events of a process need some room between them, for their labels.
	scale := float64(plot) / float64(end-o.From)
	last := make([]simnet.Time, len(h.Names))
	for i := range last {
		last[i] = -1
	}
	for _, e := range h.Events {
		if shown(e.Event) {
			if l := last[e.Node]; l >= 0 && e.Time > l {
				scale = max(scale, room/float64(e.Time-l))
			}
			last[e.Node] = e.Time
		}
	}
	scale = min(scale, mostWide/float64(end-o.From))
	x := func(t simnet.Time) float64 { return left + float64(max(t, o.From)-o.From)*scale }
	y := func(id simnet.ID) float64 { return top + lane*float64(id) }
	width, height := x(end)+40, top+lane*len(h.Names)

	var b strings.Builder
	out := func(format string, args ...any) { fmt.Fprintf(&b, format+"\n", args...) }
	out(`<svg class="run" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.0f %d" width="%.0f" height="%d" role="img" aria-label="%s">`,
		width, height, width, height, html.EscapeString(title))
	out("<style>%s</style>", style)
	out(`<defs><marker id="tip" viewBox="0 0 8 8" refX="12" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path class="tip" d="M0,0 L8,4 L0,8 z"/></marker></defs>`)
	out(`<rect width="%.0f" height="%d" fill="var(--surface)"/>`, width, height)
	out(`<text class="title" x="16" y="26">%s</text>`, html.EscapeString(title))
	at := 16.0
	for _, l := range []struct{ colour, text string }{{"own", "does something"}, {"send", "sends"}, {"receive", "receives"}, {"lost", "crash, or a lost message"}} {
		out(`<circle cx="%.0f" cy="46" r="5" fill="var(--%s)"/><text class="text" x="%.0f" y="50">%s</text>`, at+5, l.colour, at+15, l.text)
		at += 34 + 6.5*float64(len(l.text))
	}

	// The lives of the processes.
	since := make([]simnet.Time, len(h.Names)) // -1 while it is down
	life := func(id simnet.ID, to simnet.Time) {
		out(`<line class="life" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>`, x(since[id]), y(id), x(to), y(id))
	}
	for id, name := range h.Names {
		out(`<text class="name" x="16" y="%.1f">%s</text>`, y(simnet.ID(id))+5, html.EscapeString(name))
	}
	for _, e := range w.Log {
		switch e.Kind {
		case simnet.Crash:
			life(e.Node, e.Time)
			since[e.Node] = -1
		case simnet.Restart:
			since[e.Node] = e.Time
		case simnet.Split, simnet.Heal:
			out(`<line class="life" stroke-dasharray="2 4" x1="%.1f" y1="%d" x2="%.1f" y2="%d"><title>%d: %s</title></line>`,
				x(e.Time), top-24, x(e.Time), height-24, e.Time, html.EscapeString(w.String(e)))
		}
	}
	for id := range h.Names {
		if since[id] >= 0 {
			life(simnet.ID(id), end)
		}
	}
	// The messages, and then the events over them.
	ended := map[int]bool{}
	for _, e := range w.Log {
		if e.Kind == simnet.Receive || e.Kind == simnet.Drop {
			ended[e.Message.Number] = true
		}
	}
	for _, e := range w.Log {
		m := e.Message
		if !shown(e) {
			continue
		}
		switch e.Kind {
		case simnet.Send:
			if !ended[m.Number] {
				down := (y(m.To) - y(m.From)) * 0.25
				out(`<line class="message" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"><title>%s, still on its way</title></line>`,
					x(m.Sent), y(m.From), x(m.Sent)+20, y(m.From)+down, html.EscapeString(m.Kind))
			}
		case simnet.Receive:
			out(`<line class="message" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"><title>%s, from %d to %d</title></line>`,
				x(m.Sent), y(m.From), x(e.Time), y(m.To), html.EscapeString(m.Kind), m.Sent, e.Time)
		case simnet.Drop:
			// A message that was never on its way ends near its sender.
			toX, toY := x(e.Time), y(m.To)
			if e.Time == m.Sent {
				toX, toY = x(m.Sent)+14, y(m.From)+(y(m.To)-y(m.From))*0.3
			}
			out(`<line class="lost" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>`, x(m.Sent), y(m.From), toX, toY)
			out(`<path class="cross" d="M%.1f,%.1f l8,8 m0,-8 l-8,8"><title>%d: %s</title></path>`, toX-4, toY-4, e.Time, html.EscapeString(w.String(e)))
		case simnet.Crash:
			out(`<path class="cross" d="M%.1f,%.1f l12,12 m0,-12 l-12,12"><title>%d: %s crashes</title></path>`, x(e.Time)-6, y(e.Node)-6, e.Time, html.EscapeString(h.Names[e.Node]))
		}
	}
	for _, e := range h.Events {
		if !shown(e.Event) {
			continue
		}
		colour := map[simnet.Kind]string{simnet.Send: "send", simnet.Receive: "receive"}[e.Kind]
		if colour == "" {
			colour = "own"
		}
		tip := fmt.Sprintf("%d: %s %s", e.Time, h.Names[e.Node], w.String(e.Event))
		if s, ok := e.Event.Stamp.(clock.Stamp); ok {
			tip += fmt.Sprintf("; %s, Lamport %d, vector %v", e.Label, s.Lamport, s.Vector)
		}
		if o.Clocks {
			s := e.Stamp()
			out(`<text class="text" x="%.1f" y="%.1f" text-anchor="middle">%s</text>`, x(e.Time), y(e.Node)-10, html.EscapeString(e.Label))
			out(`<text class="text" x="%.1f" y="%.1f" text-anchor="middle">%d</text>`, x(e.Time), y(e.Node)+20, s.Lamport)
		} else if o.Label != nil {
			out(`<text class="name" x="%.1f" y="%.1f" text-anchor="middle">%s</text>`, x(e.Time), y(e.Node)+22, html.EscapeString(o.Label(e.Event)))
		}
		out(`<circle cx="%.1f" cy="%.1f" r="5" fill="var(--%s)" stroke="var(--surface)" stroke-width="1.5"><title>%s</title></circle>`,
			x(e.Time), y(e.Node), colour, html.EscapeString(tip))
	}
	out("</svg>")
	return b.String()
}
