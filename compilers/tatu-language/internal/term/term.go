// Package term writes text for a terminal: colours that can be turned off, and tables with aligned columns.
package term

import (
	"strings"
	"unicode/utf8"
)

// Paint colours text with ANSI codes when it is true.
type Paint bool

func (p Paint) code(c, text string) string {
	if !p || text == "" {
		return text
	}
	return "\x1b[" + c + "m" + text + "\x1b[0m"
}

func (p Paint) Bold(t string) string    { return p.code("1", t) }
func (p Paint) Dim(t string) string     { return p.code("2", t) }
func (p Paint) Red(t string) string     { return p.code("31", t) }
func (p Paint) Green(t string) string   { return p.code("32", t) }
func (p Paint) Yellow(t string) string  { return p.code("33", t) }
func (p Paint) Blue(t string) string    { return p.code("34", t) }
func (p Paint) Magenta(t string) string { return p.code("35", t) }
func (p Paint) Cyan(t string) string    { return p.code("36", t) }

// Table lays out cells in aligned columns, two spaces apart, with a rule under the header. The columns
// from Right on are aligned to the right, and Right 0 aligns every column to the left. Colour, when it is
// not nil, paints a cell after its width is measured; row -1 is the header.
type Table struct {
	Header []string
	Rows   [][]string
	Right  int
	Colour func(row, col int, text string) string
}

func (t Table) String() string {
	width := make([]int, len(t.Header))
	for _, row := range append([][]string{t.Header}, t.Rows...) {
		for c, cell := range row {
			width[c] = max(width[c], utf8.RuneCountInString(cell))
		}
	}
	var b strings.Builder
	write := func(r int, row []string) {
		var line strings.Builder
		for c, cell := range row {
			text := cell
			if t.Colour != nil {
				text = t.Colour(r, c, cell)
			}
			pad := strings.Repeat(" ", width[c]-utf8.RuneCountInString(cell))
			line.WriteString("  ")
			switch {
			case t.Right > 0 && c >= t.Right:
				line.WriteString(pad + text)
			case c < len(row)-1:
				line.WriteString(text + pad)
			default:
				line.WriteString(text)
			}
		}
		b.WriteString(strings.TrimRight(line.String(), " ") + "\n")
	}
	write(-1, t.Header)
	total := -2
	for _, w := range width {
		total += w + 2
	}
	b.WriteString("  " + strings.Repeat("─", total) + "\n")
	for r, row := range t.Rows {
		write(r, row)
	}
	return b.String()
}

// Strip removes the colour codes of a text.
func Strip(s string) string {
	var b strings.Builder
	for i := 0; i < len(s); i++ {
		if s[i] == 0x1b {
			for i < len(s) && s[i] != 'm' {
				i++
			}
			continue
		}
		b.WriteByte(s[i])
	}
	return b.String()
}
