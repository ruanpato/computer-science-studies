package sat

import "fmt"

// Status is the answer of a solver.
type Status int

// The answers. Unknown comes only from a limit on the decisions.
const (
	Unknown Status = iota
	Satisfiable
	Unsatisfiable
)

func (s Status) String() string { return [...]string{"unknown", "satisfiable", "unsatisfiable"}[s] }

// Branch is the rule that picks the literal of a decision.
type Branch int

const (
	// Weighted picks the literal with the largest sum of 2^-n over the open clauses that have it, where n is the
	// number of literals that are still free in the clause. It is the rule of Jeroslow and Wang.
	Weighted Branch = iota
	// Frequent picks the literal that is in the most open clauses.
	Frequent
	// First picks the free variable with the smallest number and tries true first.
	First
)

// Branches are the names of the rules, in the order of their values.
var Branches = []string{"weighted", "frequent", "first"}

func (b Branch) String() string { return Branches[b] }

// Options change the search of Solve. The zero value is the complete DPLL procedure without a limit.
type Options struct {
	NoUnit bool // do not propagate the clauses with one free literal
	NoPure bool // do not eliminate the pure literals
	Branch Branch
	Limit  int         // the most decisions, after which the answer is Unknown; 0 is no limit
	Trace  func(Event) // called at each step of the search
}

// Kind is the kind of a step of the search.
type Kind int

// The steps of the search.
const (
	Decide   Kind = iota // try a literal
	Flip                 // try the other value of a decision
	Unit                 // a clause has one free literal, which has to be true
	Pure                 // the negation of the literal is in no open clause
	Conflict             // a clause is false
	Done                 // every clause is true
)

// Event is a step of the search. Depth is the number of decisions that are standing. Clause is the number of the
// clause behind a Unit or a Conflict, from 0, and -1 for the other steps.
type Event struct {
	Kind    Kind
	Depth   int
	Literal int
	Clause  int
}

// Stats counts the steps of a search.
type Stats struct {
	Decisions int // literals tried without a reason; the other value of a decision is not counted again
	Units     int // literals set by unit propagation
	Pures     int // literals set because they were pure
	Conflicts int // times that a clause became false
	Depth     int // the most decisions that stood at the same time
}

// Result is the end of a search. Model is nil unless the status is Satisfiable.
type Result struct {
	Status Status
	Model  Model
	Stats
}

// solver keeps, for each clause, how many of its literals are true and how many are not false. With them, setting
// a literal costs time only in the clauses that have it, and can be undone in the same time. An open clause is one
// without a true literal.
type solver struct {
	opts    Options
	clauses []Clause
	origin  []int   // the number of each clause in the formula
	in      [][]int // per literal, the clauses with it
	trues   []int   // per clause, the literals that are true
	rest    []int   // per clause, the literals that are true or free
	live    []int   // per literal, the open clauses with it
	value   []int8  // per variable: 1 true, -1 false, 0 free
	trail   []int   // the literals that are set, in order
	units   []int   // clauses that had one free literal when they were put here
	open    int     // the number of open clauses
	broken  int     // a clause that is false, or -1
	stats   Stats
}

// at is the place of a literal in a slice with one place per literal.
func at(l int) int {
	if l < 0 {
		return -2*l + 1
	}
	return 2 * l
}

// Solve decides whether a formula has a model by the procedure of Davis, Putnam, Logemann and Loveland: it sets
// the literals that are forced by a clause with one free literal and the pure ones, and then tries a literal both
// ways. The model of a satisfiable formula gives false to the variables that do not matter.
func Solve(f *Formula, opts Options) Result {
	s := &solver{
		opts:   opts,
		in:     make([][]int, 2*f.Vars+2),
		live:   make([]int, 2*f.Vars+2),
		value:  make([]int8, f.Vars+1),
		broken: -1,
	}
	for i, c := range f.Clauses {
		normal, always := c.Normal()
		if always {
			continue
		}
		n := len(s.clauses)
		s.clauses, s.origin = append(s.clauses, normal), append(s.origin, i)
		s.trues, s.rest = append(s.trues, 0), append(s.rest, len(normal))
		for _, l := range normal {
			s.in[at(l)] = append(s.in[at(l)], n)
			s.live[at(l)]++
		}
		switch {
		case len(normal) == 0 && s.broken < 0:
			s.broken = n
		case len(normal) == 1:
			s.units = append(s.units, n)
		}
	}
	s.open = len(s.clauses)
	r := Result{Status: s.search(0), Stats: s.stats}
	if r.Status == Satisfiable {
		r.Model = make(Model, f.Vars+1)
		for v := range r.Model {
			r.Model[v] = s.value[v] > 0
		}
		if err := f.Check(r.Model); err != nil {
			panic(fmt.Sprintf("sat: the solver returned a model that is not one: %v", err))
		}
	}
	return r
}

func (s *solver) tell(k Kind, depth, literal, clause int) {
	if s.opts.Trace == nil {
		return
	}
	if clause >= 0 {
		clause = s.origin[clause]
	}
	s.opts.Trace(Event{k, depth, literal, clause})
}

// search decides the formula under the literals that are set. When there is no model, it leaves them as they were.
func (s *solver) search(depth int) Status {
	mark := len(s.trail)
	if !s.simplify(depth) {
		s.stats.Conflicts++
		s.tell(Conflict, depth, 0, s.broken)
		s.undo(mark)
		return Unsatisfiable
	}
	if s.open == 0 {
		s.tell(Done, depth, 0, -1)
		return Satisfiable
	}
	if s.opts.Limit > 0 && s.stats.Decisions >= s.opts.Limit {
		return Unknown
	}
	l := s.choose()
	s.stats.Decisions++
	s.stats.Depth = max(s.stats.Depth, depth+1)
	for i, literal := range []int{l, -l} {
		before := len(s.trail)
		s.tell([]Kind{Decide, Flip}[i], depth+1, literal, -1)
		s.set(literal)
		if status := s.search(depth + 1); status != Unsatisfiable {
			return status
		}
		s.undo(before)
	}
	s.undo(mark)
	return Unsatisfiable
}

// simplify sets the forced and the pure literals until there are none, and returns false when a clause is false.
func (s *solver) simplify(depth int) bool {
	for {
		for s.broken < 0 && len(s.units) > 0 {
			c := s.units[0]
			s.units = s.units[1:]
			if s.opts.NoUnit || s.trues[c] > 0 {
				continue
			}
			for _, l := range s.clauses[c] {
				if s.value[max(l, -l)] == 0 {
					s.stats.Units++
					s.tell(Unit, depth, l, c)
					s.set(l)
					break
				}
			}
		}
		if s.broken >= 0 {
			return false
		}
		if s.opts.NoPure || !s.setPure(depth) {
			return true
		}
	}
}

// setPure sets the literals whose negation is in no open clause, and tells whether there was one. That makes no
// clause false, and it closes clauses, which can make other literals pure.
func (s *solver) setPure(depth int) bool {
	found := false
	for v := 1; v < len(s.value); v++ {
		if s.value[v] != 0 {
			continue
		}
		l := v
		if s.live[at(v)] == 0 {
			l = -v
		}
		if s.live[at(l)] > 0 && s.live[at(-l)] == 0 {
			found = true
			s.stats.Pures++
			s.tell(Pure, depth, l, -1)
			s.set(l)
		}
	}
	return found
}

// set makes a literal true.
func (s *solver) set(l int) {
	s.value[max(l, -l)] = 1
	if l < 0 {
		s.value[-l] = -1
	}
	s.trail = append(s.trail, l)
	for _, c := range s.in[at(l)] {
		if s.trues[c] == 0 {
			s.open--
			for _, k := range s.clauses[c] {
				s.live[at(k)]--
			}
		}
		s.trues[c]++
	}
	for _, c := range s.in[at(-l)] {
		s.rest[c]--
		if s.trues[c] > 0 {
			continue
		}
		switch s.rest[c] {
		case 0:
			if s.broken < 0 {
				s.broken = c
			}
		case 1:
			s.units = append(s.units, c)
		}
	}
}

// undo takes back the literals that were set after the first n.
func (s *solver) undo(n int) {
	for len(s.trail) > n {
		l := s.trail[len(s.trail)-1]
		s.trail = s.trail[:len(s.trail)-1]
		s.value[max(l, -l)] = 0
		for _, c := range s.in[at(-l)] {
			s.rest[c]++
		}
		for _, c := range s.in[at(l)] {
			s.trues[c]--
			if s.trues[c] == 0 {
				s.open++
				for _, k := range s.clauses[c] {
					s.live[at(k)]++
				}
			}
		}
	}
	s.broken, s.units = -1, s.units[:0]
}

// choose picks the literal of a decision. There is an open clause, and an open clause that is not false has a free
// literal.
func (s *solver) choose() int {
	if s.opts.Branch == First {
		for v := 1; v < len(s.value); v++ {
			if s.value[v] == 0 && s.live[at(v)]+s.live[at(-v)] > 0 {
				return v
			}
		}
	}
	weight := make([]float64, len(s.live))
	for c, clause := range s.clauses {
		if s.trues[c] > 0 {
			continue
		}
		w := 1.0
		if s.opts.Branch == Weighted {
			w = 1 / float64(uint64(1)<<min(s.rest[c], 62))
		}
		for _, l := range clause {
			if s.value[max(l, -l)] == 0 {
				weight[at(l)] += w
			}
		}
	}
	best := 0
	for v := 1; v < len(s.value); v++ {
		for _, l := range []int{v, -v} {
			if weight[at(l)] > 0 && (best == 0 || weight[at(l)] > weight[at(best)]) {
				best = l
			}
		}
	}
	return best
}
