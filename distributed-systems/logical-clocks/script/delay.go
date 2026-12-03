package script

import (
	"fmt"
	"strconv"
	"strings"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/simnet"
)

// Delay is a flag for the time that a message takes, as in 5-20, or 5 for always the same.
type Delay struct{ Least, Most simnet.Time }

func (d *Delay) String() string { return fmt.Sprintf("%d-%d", d.Least, d.Most) }

// Set reads the text of the flag.
func (d *Delay) Set(text string) error {
	least, most, ok := strings.Cut(text, "-")
	if !ok {
		most = least
	}
	a, err1 := strconv.ParseInt(least, 10, 32)
	b, err2 := strconv.ParseInt(most, 10, 32)
	if err1 != nil || err2 != nil || a < 1 || b < a {
		return fmt.Errorf("the delays go from a number of 1 or more to another one, as in 5-20")
	}
	d.Least, d.Most = simnet.Time(a), simnet.Time(b)
	return nil
}
