// Package chord simulates a distributed hash table of the Chord kind: nodes on a ring of identifiers that
// find the owner of a key by asking a few others, while nodes join, leave and fail.
//
// The nodes are values in one program, and each question of a node to another goes through a Network, which
// counts it and answers nothing for a node that is gone. Everything follows from a seed, so a run can be
// repeated.
package chord

import (
	"crypto/sha1"
	"encoding/binary"
	"fmt"
)

// ID is a place on the ring.
type ID uint64

// Space is a ring of 2^Bits identifiers, from 0 to 2^Bits-1, after which comes 0 again.
type Space struct{ Bits uint }

// MaxBits leaves room to add without an overflow.
const MaxBits = 63

// CheckBits tells whether a ring may have this size.
func CheckBits(bits uint) error {
	if bits < 1 || bits > MaxBits {
		return fmt.Errorf("a ring has from 1 to %d bits, and not %d", MaxBits, bits)
	}
	return nil
}

// Size is the number of identifiers.
func (s Space) Size() ID { return 1 << s.Bits }

// Hash gives the place of a name: the first bits of its SHA-1.
func (s Space) Hash(name string) ID {
	sum := sha1.Sum([]byte(name))
	return ID(binary.BigEndian.Uint64(sum[:8]) >> (64 - s.Bits))
}

// Add goes n places clockwise.
func (s Space) Add(a, n ID) ID { return (a + n) & (s.Size() - 1) }

// Distance is the number of steps clockwise from a to b.
func (s Space) Distance(a, b ID) ID { return (b - a) & (s.Size() - 1) }

// Within tells whether x is in the interval (a, b], which goes clockwise from a. With a = b it is the whole
// ring.
func (s Space) Within(x, a, b ID) bool {
	return a == b || x != a && s.Distance(a, x) <= s.Distance(a, b)
}

// Between tells whether x is in the interval (a, b), without both ends. With a = b it is the ring without a.
func (s Space) Between(x, a, b ID) bool {
	return x != a && x != b && s.Within(x, a, b)
}
