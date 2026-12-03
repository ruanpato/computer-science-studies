package term

import (
	"strings"
	"unicode/utf8"
)

// Paint colours text with ANSI codes when colours are on.
type Paint bool

func (p Paint) code(c, text string) string {
	if !p || text == "" {
		return text
	}
	return "\x1b[" + c + "m" + text + "\x1b[0m"
}

// The colours.
func (p Paint) Bold(t string) string   { return p.code("1", t) }
func (p Paint) Dim(t string) string    { return p.code("2", t) }
func (p Paint) Red(t string) string    { return p.code("31", t) }
func (p Paint) Green(t string) string  { return p.code("32", t) }
func (p Paint) Yellow(t string) string { return p.code("33", t) }
func (p Paint) Cyan(t string) string   { return p.code("36", t) }

// Grid lays out cells in aligned columns, two spaces apart, with a rule under the header. The cells may have colours.
type Grid struct {
	Header []string
	Rows   [][]string
	Right  string // the columns to align at the right, as in "01100"; those that it does not have are at the left
}

// Add puts a row at the end.
func (g *Grid) Add(cells ...string) { g.Rows = append(g.Rows, cells) }

func (g Grid) String() string {
	width := make([]int, len(g.Header))
	for _, row := range append([][]string{g.Header}, g.Rows...) {
		for c, cell := range row {
			width[c] = max(width[c], utf8.RuneCountInString(Plain(cell)))
		}
	}
	var b strings.Builder
	write := func(row []string) {
		var line strings.Builder
		for c, cell := range row {
			blank := strings.Repeat(" ", width[c]-utf8.RuneCountInString(Plain(cell)))
			if c < len(g.Right) && g.Right[c] == '1' {
				line.WriteString("  " + blank + cell)
			} else {
				line.WriteString("  " + cell + blank)
			}
		}
		b.WriteString(strings.TrimRight(line.String(), " ") + "\n")
	}
	write(g.Header)
	total := 0
	for _, w := range width {
		total += w + 2
	}
	b.WriteString("  " + strings.Repeat("─", total-2) + "\n")
	for _, row := range g.Rows {
		write(row)
	}
	return b.String()
}

// Plain takes the colour codes out of a text.
func Plain(s string) string {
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
