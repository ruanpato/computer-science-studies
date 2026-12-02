package sat

import (
	"fmt"
	"math/rand/v2"
	"strings"
)

// Sudoku is a puzzle with boxes of Side rows and Side columns. A cell without a number is 0.
type Sudoku struct {
	Side  int
	Cells [][]int
}

// NewSudoku returns an empty puzzle.
func NewSudoku(side int) *Sudoku {
	s := &Sudoku{Side: side, Cells: make([][]int, side*side)}
	for r := range s.Cells {
		s.Cells[r] = make([]int, side*side)
	}
	return s
}

// ParseSudoku reads a puzzle of 4×4 or 9×9 cells, row by row: a digit, or a dot or 0 for an empty cell. Blanks and
// the characters | - + between the cells do not matter, and a line that starts with # is a comment.
func ParseSudoku(text string) (*Sudoku, error) {
	type cell struct{ line, number int }
	var cells []cell
	lines := strings.Split(text, "\n")
	for i, line := range lines {
		if strings.HasPrefix(strings.TrimSpace(line), "#") {
			continue
		}
		for _, r := range line {
			switch {
			case r == '.':
				cells = append(cells, cell{i + 1, 0})
			case r >= '0' && r <= '9':
				cells = append(cells, cell{i + 1, int(r - '0')})
			case !strings.ContainsRune(" \t\r|-+", r):
				return nil, wrong(i+1, "%q is not a cell: write a digit, or a dot for an empty one", r)
			}
		}
	}
	side := map[int]int{16: 2, 81: 3}[len(cells)]
	if side == 0 {
		return nil, wrong(max(len(lines)-1, 1), "the puzzle has %d cells, and it needs 16 (4×4) or 81 (9×9)", len(cells))
	}
	s := NewSudoku(side)
	n := side * side
	for i, c := range cells {
		if c.number > n {
			return nil, wrong(c.line, "the number %d does not fit in a puzzle of %d×%d", c.number, n, n)
		}
		s.Cells[i/n][i%n] = c.number
	}
	return s, nil
}

// String draws the puzzle with lines between the boxes, in a form that ParseSudoku reads.
func (s *Sudoku) String() string {
	var b strings.Builder
	for r, row := range s.Cells {
		if r > 0 && r%s.Side == 0 {
			parts := make([]string, s.Side)
			for i := range parts {
				parts[i] = strings.Repeat("-", 2*s.Side)
			}
			parts[s.Side-1] = parts[s.Side-1][1:]
			b.WriteString(strings.Join(parts, "+-") + "\n")
		}
		for c, number := range row {
			switch {
			case c > 0 && c%s.Side == 0:
				b.WriteString(" | ")
			case c > 0:
				b.WriteString(" ")
			}
			if number == 0 {
				b.WriteString(".")
			} else {
				fmt.Fprint(&b, number)
			}
		}
		b.WriteString("\n")
	}
	return b.String()
}

func (s *Sudoku) variable(row, col, number int) int {
	n := len(s.Cells)
	return (row*n+col)*n + number
}

// groups calls each with the cells of every row, column and box.
func (s *Sudoku) groups(each func(name string, cells [][2]int)) {
	n := len(s.Cells)
	for g := range n {
		row, col, box := make([][2]int, n), make([][2]int, n), make([][2]int, n)
		for i := range n {
			row[i], col[i] = [2]int{g, i}, [2]int{i, g}
			box[i] = [2]int{g/s.Side*s.Side + i/s.Side, g%s.Side*s.Side + i%s.Side}
		}
		each(fmt.Sprintf("row %d", g+1), row)
		each(fmt.Sprintf("column %d", g+1), col)
		each(fmt.Sprintf("box %d", g+1), box)
	}
}

// ToSAT returns a formula whose models are the solutions of the puzzle: exactly one number in each cell, each
// number exactly once in each row, column and box, and the numbers that are given.
func (s *Sudoku) ToSAT() *Formula {
	n := len(s.Cells)
	f := &Formula{Vars: n * n * n}
	vars := make([]int, n)
	for row, cells := range s.Cells {
		for col, given := range cells {
			for i := range vars {
				vars[i] = s.variable(row, col, i+1)
			}
			f.exactlyOne(vars)
			if given > 0 {
				f.Clauses = append(f.Clauses, Clause{s.variable(row, col, given)})
			}
		}
	}
	s.groups(func(_ string, cells [][2]int) {
		for number := 1; number <= n; number++ {
			for i, c := range cells {
				vars[i] = s.variable(c[0], c[1], number)
			}
			f.exactlyOne(vars)
		}
	})
	return f
}

// Back turns a model of the formula of ToSAT into the filled puzzle.
func (s *Sudoku) Back(m Model) *Sudoku {
	out := NewSudoku(s.Side)
	for row, cells := range out.Cells {
		for col := range cells {
			for number := 1; number <= len(cells); number++ {
				if m[s.variable(row, col, number)] {
					cells[col] = number
				}
			}
		}
	}
	return out
}

// Check returns an error unless solution is filled, keeps the given numbers and repeats none in a row, column or
// box.
func (s *Sudoku) Check(solution *Sudoku) error {
	for row, cells := range s.Cells {
		for col, given := range cells {
			if got := solution.Cells[row][col]; given > 0 && got != given {
				return fmt.Errorf("row %d, column %d has %d and not the given %d", row+1, col+1, got, given)
			}
		}
	}
	var err error
	solution.groups(func(name string, cells [][2]int) {
		seen := make([]bool, len(cells)+1)
		for _, c := range cells {
			number := solution.Cells[c[0]][c[1]]
			if number < 1 || seen[number] {
				err = fmt.Errorf("%s misses a number", name)
				return
			}
			seen[number] = true
		}
	})
	return err
}

// Solve returns a solution, or nil, and whether it is the only one, with the result of the first search. To know
// whether it is the only one, it asks for a model that differs from the first in a cell.
func (s *Sudoku) Solve(opts Options) (solution *Sudoku, only bool, first Result) {
	f := s.ToSAT()
	first = Solve(f, opts)
	if first.Status != Satisfiable {
		return nil, false, first
	}
	solution = s.Back(first.Model)
	another := Clause{}
	for row, cells := range solution.Cells {
		for col, number := range cells {
			another = append(another, -s.variable(row, col, number))
		}
	}
	f.Clauses = append(f.Clauses, another)
	opts.Trace = nil
	return solution, Solve(f, opts).Status == Unsatisfiable, first
}

// RandomSudoku returns a puzzle that has one solution. It shuffles the rows, the columns and the numbers of a
// filled one, and then empties the cells in a random order as long as the solution stays the only one.
func RandomSudoku(r *rand.Rand, side int) *Sudoku {
	n := side * side
	order := func() []int {
		var out []int
		for _, band := range r.Perm(side) {
			for _, i := range r.Perm(side) {
				out = append(out, band*side+i)
			}
		}
		return out
	}
	rows, cols, numbers := order(), order(), r.Perm(n)
	s := NewSudoku(side)
	for i, row := range rows {
		for j, col := range cols {
			s.Cells[i][j] = numbers[(row%side*side+row/side+col)%n] + 1
		}
	}
	for _, cell := range r.Perm(n * n) {
		given := s.Cells[cell/n][cell%n]
		s.Cells[cell/n][cell%n] = 0
		if _, only, _ := s.Solve(Options{}); !only {
			s.Cells[cell/n][cell%n] = given
		}
	}
	return s
}
