// Package chart draws line charts as SVG, with the standard library only. The colours follow the light or dark theme of
// the reader, and each point has its values as a tooltip.
package chart

import (
	"cmp"
	"fmt"
	"html"
	"math"
	"slices"
	"strings"
)

// Point is a place in the data.
type Point struct{ X, Y float64 }

// Series is one line. Up to three have colours that can be told apart.
type Series struct {
	Name   string
	Points []Point
	Dots   bool // a dot on each point, for a few of them
}

// Chart is what to draw.
type Chart struct {
	Title, Subtitle string
	XLabel, YLabel  string
	Log2X           bool // each step to the right doubles X
	Series          []Series
	// Reference is a thin grey line to compare with.
	Reference Series
}

const (
	width, height            = 760, 460
	left, right, top, bottom = 64, 150, 92, 56
	plotWidth, plotHeight    = width - left - right, height - top - bottom
)

const style = `
  .chart { --surface: #fcfcfb; --ink: #0b0b0b; --muted: #52514e; --line: #e1e0dc; --s0: #2a78d6; --s1: #eb6834; --s2: #1baf7a; }
  @media (prefers-color-scheme: dark) {
    .chart { --surface: #1a1a19; --ink: #f0efec; --muted: #c3c2b7; --line: #383835; --s0: #3987e5; --s1: #d95926; --s2: #199e70; }
  }
  .chart { font-family: system-ui, sans-serif; font-size: 13px; }
  .title { font-size: 17px; font-weight: 600; fill: var(--ink); }
  .text { fill: var(--muted); }
  .name { fill: var(--ink); }
  .grid { stroke: var(--line); stroke-width: 1; }
  .reference { stroke: var(--muted); stroke-width: 1; fill: none; }
  .series { stroke-width: 2; stroke-linejoin: round; stroke-linecap: round; fill: none; }
  .dot { stroke: var(--surface); stroke-width: 2; }
  .hit { fill: transparent; }
`

// SVG gives the drawing.
func (c Chart) SVG() string {
	all := append(slices.Clone(c.Series), c.Reference)
	minX, maxX, maxY := math.Inf(1), math.Inf(-1), 0.0
	for _, s := range all {
		for _, p := range s.Points {
			minX, maxX, maxY = min(minX, p.X), max(maxX, p.X), max(maxY, p.Y)
		}
	}
	step := nice(maxY / 5)
	topY := max(math.Ceil(maxY/step), 1) * step
	scale := func(x float64) float64 {
		if c.Log2X {
			return math.Log2(x)
		}
		return x
	}
	px := func(x float64) float64 {
		return left + (scale(x)-scale(minX))/cmp.Or(scale(maxX)-scale(minX), 1)*plotWidth
	}
	py := func(y float64) float64 { return top + plotHeight - y/topY*plotHeight }

	var b strings.Builder
	out := func(format string, args ...any) { fmt.Fprintf(&b, format+"\n", args...) }
	out(`<svg class="chart" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">`,
		width, height, width, height, html.EscapeString(c.Title))
	out("<style>%s</style>", style)
	out(`<rect width="%d" height="%d" fill="var(--surface)"/>`, width, height)
	out(`<text class="title" x="%d" y="28">%s</text>`, left, html.EscapeString(c.Title))
	out(`<text class="text" x="%d" y="48">%s</text>`, left, html.EscapeString(c.Subtitle))

	// The legend, in the order of the series.
	x := left
	for i, s := range c.Series {
		out(`<line class="series" x1="%d" y1="70" x2="%d" y2="70" stroke="var(--s%d)"/>`, x, x+18, i)
		out(`<text class="name" x="%d" y="74">%s</text>`, x+24, html.EscapeString(s.Name))
		x += 40 + 7*len([]rune(s.Name))
	}

	for y := 0.0; y <= topY+step/2; y += step {
		out(`<line class="grid" x1="%d" y1="%.1f" x2="%d" y2="%.1f"/>`, left, py(y), left+plotWidth, py(y))
		out(`<text class="text" x="%d" y="%.1f" text-anchor="end">%s</text>`, left-8, py(y)+4, number(y))
	}
	for _, x := range c.ticks(minX, maxX) {
		out(`<text class="text" x="%.1f" y="%d" text-anchor="middle">%s</text>`, px(x), top+plotHeight+20, number(x))
	}
	out(`<text class="text" x="%d" y="%d" text-anchor="middle">%s</text>`, left+plotWidth/2, height-12, html.EscapeString(c.XLabel))
	out(`<text class="text" x="16" y="%d" text-anchor="middle" transform="rotate(-90 16 %d)">%s</text>`,
		top+plotHeight/2, top+plotHeight/2, html.EscapeString(c.YLabel))

	path := func(points []Point) string {
		parts := make([]string, len(points))
		for i, p := range points {
			parts[i] = fmt.Sprintf("%.1f,%.1f", px(p.X), py(p.Y))
		}
		return strings.Join(parts, " ")
	}
	if r := c.Reference.Points; len(r) > 0 {
		out(`<polyline class="reference" points="%s"/>`, path(r))
		last := r[len(r)-1]
		out(`<text class="text" x="%.1f" y="%.1f">%s</text>`, px(last.X)+8, py(last.Y)+4, html.EscapeString(c.Reference.Name))
	}
	for i, s := range c.Series {
		out(`<polyline class="series" stroke="var(--s%d)" points="%s"/>`, i, path(s.Points))
		for _, p := range s.Points {
			tip := html.EscapeString(fmt.Sprintf("%s: %s at %s", s.Name, number(p.Y), number(p.X)))
			if s.Dots {
				out(`<circle class="dot" cx="%.1f" cy="%.1f" r="5" fill="var(--s%d)"/>`, px(p.X), py(p.Y), i)
			}
			out(`<circle class="hit" cx="%.1f" cy="%.1f" r="10"><title>%s</title></circle>`, px(p.X), py(p.Y), tip)
		}
	}
	out("</svg>")
	return b.String()
}

// ticks gives round places for the horizontal axis.
func (c Chart) ticks(from, to float64) []float64 {
	var out []float64
	if c.Log2X {
		every := 2.0
		if to/from > 1<<9 {
			every = 4
		}
		for x := math.Exp2(math.Ceil(math.Log2(from))); x <= to; x *= every {
			out = append(out, x)
		}
		return out
	}
	step := nice((to - from) / 6)
	for x := math.Ceil(from/step) * step; x <= to; x += step {
		out = append(out, x)
	}
	return out
}

// nice rounds a step up to 1, 2 or 5 times a power of ten.
func nice(step float64) float64 {
	if step <= 0 {
		return 1
	}
	base := math.Pow(10, math.Floor(math.Log10(step)))
	for _, m := range []float64{1, 2, 5, 10} {
		if step <= m*base*1.0000001 {
			return m * base
		}
	}
	return 10 * base
}

// number writes a number with commas and at most two decimals.
func number(x float64) string {
	text := fmt.Sprintf("%.2f", x)
	text = strings.TrimSuffix(strings.TrimRight(text, "0"), ".")
	whole, decimals, _ := strings.Cut(text, ".")
	for i := len(whole) - 3; i > 0; i -= 3 {
		whole = whole[:i] + "," + whole[i:]
	}
	if decimals != "" {
		return whole + "." + decimals
	}
	return whole
}
