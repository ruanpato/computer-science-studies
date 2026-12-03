package history

// Stale is a read that gave an old value: the write Missed had its answer before the read began, and the write that gave
// the value was over before Missed began. In whatever order the operations happened, the read cannot be right.
type Stale struct {
	Read   Op
	Missed Op // the latest such write
}

// Report is what a check found.
type Report struct {
	Reads, Writes       int // with an answer, without the final reads
	AllReads, AllWrites int // without the final reads
	// Stale has the reads that missed a write. The final reads are not among them.
	Stale []Stale
	// Lost has the final reads that missed a write: no replica has it any more, or those that do believe in an older one.
	Lost []Stale
	// Invented has the reads of a value that nobody wrote, or wrote only later.
	Invented []Op
}

// Check looks for reads that cannot be right. It finds only what is wrong about one read at a time; Linearizable looks at
// all of them together, and misses nothing.
//
// A write without an answer proves nothing: it may happen at any later time. So a value from such a write is never stale,
// and nobody has to see it.
func Check(ops []Op) Report {
	var r Report
	for _, o := range ops {
		if o.Final && !o.Write {
			continue
		}
		answer := 0
		if o.Outcome == OK {
			answer = 1
		}
		if o.Write {
			r.AllWrites++
			r.Writes += answer
		} else {
			r.AllReads++
			r.Reads += answer
		}
	}
	for _, o := range ops {
		if o.Write || o.Outcome != OK {
			continue
		}
		missed, source := judge(ops, o)
		switch {
		case !source:
			r.Invented = append(r.Invented, o)
		case missed == nil:
		case o.Final:
			r.Lost = append(r.Lost, Stale{o, *missed})
		default:
			r.Stale = append(r.Stale, Stale{o, *missed})
		}
	}
	return r
}

// judge gives the latest write that a read missed, if there is one, and whether the value can come from anywhere. When
// several writes gave the same value, the read gets the benefit of the doubt.
func judge(ops []Op, read Op) (missed *Op, source bool) {
	after := func(seen *Op) *Op { // the latest write between the one that was seen and the read
		var latest *Op
		for i, w := range ops {
			if w.Write && w.Key == read.Key && w.Outcome == OK && w.before(read) && (seen == nil || seen.before(w)) && (latest == nil || w.End > latest.End) {
				latest = &ops[i]
			}
		}
		return latest
	}
	if read.Value == "" {
		return after(nil), true
	}
	for i, w := range ops {
		if w.Write && w.Key == read.Key && w.Value == read.Value && w.Outcome != Failed && w.Start <= read.End {
			m := after(&ops[i])
			if m == nil {
				return nil, true
			}
			missed, source = m, true
		}
	}
	return missed, source
}
