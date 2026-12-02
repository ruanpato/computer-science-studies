// Package turing runs Turing machines with one tape or more.
//
// A [Machine] is deterministic, and its tapes have no end on either side. [Parse] reads one from text:
//
//	m, err := turing.Parse(text)
//	word, err := m.Word("111+11")
//	r := m.Run(word, turing.DefaultLimit, nil)
//	r.Verdict     // Accepted, Rejected, Loops or Unsettled
//	r.Output(m)   // what is on the first tape
//
// Nothing can tell for every machine and word whether the machine halts, so a run has a limit of steps. One
// kind of endless run is recognised: when a configuration comes back, the machine does for ever what it did
// since, and the verdict is [Loops].
//
// [Encode] writes a machine with one tape, and a word for it, as a word over 0 and 1. The machine of
// examples/universal.tm reads such a word and does what the encoded machine would do; [DecodeUniversal] reads
// the result back from its tapes.
package turing
