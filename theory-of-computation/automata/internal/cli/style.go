package cli

import (
	"strings"
	"unicode/utf8"
)

// style adds ANSI colours when they are on.
type style struct{ on bool }

func (s style) wrap(code, text string) string {
	if !s.on || text == "" {
		return text
	}
	return "\x1b[" + code + "m" + text + "\x1b[0m"
}

func (s style) bold(t string) string   { return s.wrap("1", t) }
func (s style) dim(t string) string    { return s.wrap("2", t) }
func (s style) green(t string) string  { return s.wrap("32", t) }
func (s style) red(t string) string    { return s.wrap("31", t) }
func (s style) cyan(t string) string   { return s.wrap("36", t) }
func (s style) yellow(t string) string { return s.wrap("33", t) }

// table lays out rows in aligned columns. Cells are measured before they are coloured, so colour is
// applied by a function per cell.
type table struct {
	header []string
	rows   [][]string
	paint  func(row, col int, text string) string // row -1 is the header
}

func (t table) String() string {
	widths := make([]int, len(t.header))
	for _, row := range append([][]string{t.header}, t.rows...) {
		for c, cell := range row {
			widths[c] = max(widths[c], utf8.RuneCountInString(cell))
		}
	}
	var out strings.Builder
	line := func(r int, row []string) {
		var b strings.Builder
		defer func() { out.WriteString(strings.TrimRight(b.String(), " ") + "\n") }()
		for c, cell := range row {
			pad := strings.Repeat(" ", widths[c]-utf8.RuneCountInString(cell))
			text := cell
			if t.paint != nil {
				text = t.paint(r, c, cell)
			}
			switch {
			case c == 0:
				b.WriteString("  " + text + pad + " │")
			case c == len(row)-1:
				b.WriteString(" " + text)
			default:
				b.WriteString(" " + text + pad + "  ")
			}
		}
	}
	line(-1, t.header)
	out.WriteString("  " + strings.Repeat("─", widths[0]+1) + "┼")
	rest := 0
	for c := 1; c < len(widths); c++ {
		rest += widths[c] + 3
	}
	out.WriteString(strings.Repeat("─", max(rest-2, 1)) + "\n")
	for r, row := range t.rows {
		line(r, row)
	}
	return out.String()
}
