package cli

import (
	"strings"
	"unicode/utf8"
)

// paint colours text with ANSI codes when colours are on.
type paint bool

func (p paint) code(c, text string) string {
	if !p || text == "" {
		return text
	}
	return "\x1b[" + c + "m" + text + "\x1b[0m"
}

func (p paint) bold(t string) string    { return p.code("1", t) }
func (p paint) dim(t string) string     { return p.code("2", t) }
func (p paint) red(t string) string     { return p.code("31", t) }
func (p paint) green(t string) string   { return p.code("32", t) }
func (p paint) yellow(t string) string  { return p.code("33", t) }
func (p paint) blue(t string) string    { return p.code("34", t) }
func (p paint) magenta(t string) string { return p.code("35", t) }
func (p paint) cyan(t string) string    { return p.code("36", t) }

// grid lays out cells in aligned columns, two spaces apart, with a rule under the header. Columns whose
// index is in right are aligned to the right. colour picks the colour of a cell after its width is
// measured; row -1 is the header.
type grid struct {
	header []string
	rows   [][]string
	right  map[int]bool
	colour func(row, col int, text string) string
}

func (g grid) String() string {
	width := make([]int, len(g.header))
	for _, row := range append([][]string{g.header}, g.rows...) {
		for c, cell := range row {
			width[c] = max(width[c], utf8.RuneCountInString(cell))
		}
	}
	var b strings.Builder
	write := func(r int, row []string) {
		var line strings.Builder
		for c, cell := range row {
			text := cell
			if g.colour != nil {
				text = g.colour(r, c, cell)
			}
			pad := strings.Repeat(" ", width[c]-utf8.RuneCountInString(cell))
			line.WriteString("  ")
			if g.right[c] {
				line.WriteString(pad + text)
			} else {
				line.WriteString(text)
				if c < len(row)-1 {
					line.WriteString(pad)
				}
			}
		}
		b.WriteString(strings.TrimRight(line.String(), " ") + "\n")
	}
	write(-1, g.header)
	total := 0
	for _, w := range width {
		total += w + 2
	}
	b.WriteString("  " + strings.Repeat("─", total-2) + "\n")
	for r, row := range g.rows {
		write(r, row)
	}
	return b.String()
}

// stripANSI removes colour codes, for tests that look for text.
func stripANSI(s string) string {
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
