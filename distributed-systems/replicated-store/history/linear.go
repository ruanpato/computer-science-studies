package history

import (
	"cmp"
	"slices"
)

// Linearizable says whether the operations on each key could have happened one after the other, each of them at a moment
// between its start and its end, with every read giving the value of the last write before it. If so, order has such an
// order. A write without an answer may be anywhere after its start, or nowhere.
//
// Each key is checked alone, because a store of registers is linearizable exactly when each register is. The search goes
// back when it is stuck, and never looks twice at the same set of operations with the same value. Its time may still grow
// exponentially with the number of operations at the same time, so it is for small histories.
func Linearizable(ops []Op) (order []Op, ok bool) {
	for _, key := range Keys(ops) {
		some, ok := linearize(filter(ops, func(o Op) bool { return o.Key == key }))
		if !ok {
			return nil, false
		}
		order = append(order, some...)
	}
	return order, true
}

func linearize(ops []Op) ([]Op, bool) {
	// A read without an answer says nothing, and what certainly did nothing neither.
	ops = filter(ops, func(o Op) bool { return o.Outcome == OK || o.Write && o.Outcome == Unknown })
	slices.SortStableFunc(ops, func(a, b Op) int { return cmp.Compare(a.Start, b.Start) })
	s := &search{ops: ops, done: make([]byte, len(ops)), dead: map[string]bool{}}
	for _, o := range ops {
		if o.Outcome == OK {
			s.left++
		}
	}
	if !s.run("") {
		return nil, false
	}
	return s.order, true
}

type search struct {
	ops   []Op
	done  []byte // 1 for each operation that is in the order
	order []Op
	left  int             // operations with an answer that are not in the order yet
	dead  map[string]bool // sets of operations and values from which there is no way
}

// run puts the rest of the operations after those that are done, when the register has a value.
func (s *search) run(value string) bool {
	if s.left == 0 {
		return true
	}
	state := string(s.done) + value
	if s.dead[state] {
		return false
	}
	// The next operation must have begun before the first end among the rest: otherwise the one with that end was over
	// before it.
	end := Forever
	for i, o := range s.ops {
		if s.done[i] == 0 {
			end = min(end, o.End)
		}
	}
	try := func(i int, next string) bool {
		s.put(i, 1)
		ok := s.run(next)
		if !ok {
			s.put(i, 0)
		}
		return ok
	}
	// A read that can come now may as well, because it changes nothing for the others.
	for i, o := range s.ops {
		if s.done[i] == 0 && !o.Write && o.Start <= end && o.Value == value {
			if try(i, value) {
				return true
			}
			s.dead[state] = true
			return false
		}
	}
	for i, o := range s.ops {
		if s.done[i] == 0 && o.Write && o.Start <= end && (o.Outcome == OK || s.wanted(o)) && try(i, o.Value) {
			return true
		}
	}
	s.dead[state] = true
	return false
}

// put takes an operation into the order, or the last one out of it.
func (s *search) put(i int, done byte) {
	s.done[i] = done
	step := 1 - 2*int(done)
	if s.ops[i].Outcome == OK {
		s.left += step
	}
	if done == 1 {
		s.order = append(s.order, s.ops[i])
	} else {
		s.order = s.order[:len(s.order)-1]
	}
}

// wanted says whether somebody is still to read the value of a write. One without an answer is of no use otherwise.
func (s *search) wanted(write Op) bool {
	for i, o := range s.ops {
		if s.done[i] == 0 && !o.Write && o.Value == write.Value {
			return true
		}
	}
	return false
}

// Core gives a small part of a history that is not linearizable, in which each operation is needed: without any of them,
// the rest would be. A write stays as long as somebody reads its value, so that the part can be understood alone.
func Core(ops []Op) []Op {
	for _, key := range Keys(ops) {
		some := filter(ops, func(o Op) bool { return o.Key == key })
		if _, ok := linearize(some); ok {
			continue
		}
		for again := true; again; {
			again = false
			for i := 0; i < len(some); i++ {
				read := slices.ContainsFunc(some, func(o Op) bool { return !o.Write && o.Value == some[i].Value })
				if some[i].Write && read {
					continue
				}
				fewer := slices.Delete(slices.Clone(some), i, i+1)
				if _, ok := linearize(fewer); !ok {
					some, again = fewer, true
					i--
				}
			}
		}
		return some
	}
	return nil
}
