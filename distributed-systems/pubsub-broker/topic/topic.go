// Package topic has the rules of MQTT 3.1.1 for topic names and topic filters, and a tree that finds the
// filters that match a name.
//
// A topic is a path with levels between slashes, such as spa/readings/mud-bath. A filter may have wildcards:
// + stands for exactly one level and # for any number of levels, none included, and only at the end.
package topic

import (
	"fmt"
	"strings"
)

// MaxBytes is the greatest length of a topic: what fits in the two bytes of its length.
const MaxBytes = 0xFFFF

// CheckName tells whether a message can be published to a topic.
func CheckName(name string) error {
	if err := check(name, "topic"); err != nil {
		return err
	}
	if strings.ContainsAny(name, "+#") {
		return fmt.Errorf("the topic %q has a wildcard, which only a filter may have [MQTT-3.3.2-2]", name)
	}
	return nil
}

// CheckFilter tells whether a client can subscribe to a filter.
func CheckFilter(filter string) error {
	if err := check(filter, "filter"); err != nil {
		return err
	}
	levels := strings.Split(filter, "/")
	for i, level := range levels {
		switch {
		case level == "#" && i < len(levels)-1:
			return fmt.Errorf("the filter %q has # before its last level [MQTT-4.7.1-2]", filter)
		case level != "#" && strings.Contains(level, "#"):
			return fmt.Errorf("the filter %q has # next to other characters: it takes a level of its own [MQTT-4.7.1-2]", filter)
		case level != "+" && strings.Contains(level, "+"):
			return fmt.Errorf("the filter %q has + next to other characters: it takes a level of its own [MQTT-4.7.1-3]", filter)
		}
	}
	return nil
}

func check(s, what string) error {
	switch {
	case s == "":
		return fmt.Errorf("the %s is empty [MQTT-4.7.3-1]", what)
	case len(s) > MaxBytes:
		return fmt.Errorf("the %s has %d bytes, and the most is %d [MQTT-4.7.3-3]", what, len(s), MaxBytes)
	case strings.ContainsRune(s, 0):
		return fmt.Errorf("the %s %q has the character U+0000 [MQTT-4.7.3-2]", what, s)
	}
	return nil
}

// Match tells whether a message published to name goes to a subscription to filter. Both have to be valid.
func Match(filter, name string) bool {
	// Topics that start with $ belong to the broker, and a wildcard in the first level does not reach them.
	if name[0] == '$' && (filter[0] == '+' || filter[0] == '#') {
		return false
	}
	for {
		f, filterRest, filterMore := strings.Cut(filter, "/")
		if f == "#" {
			return true
		}
		n, nameRest, nameMore := strings.Cut(name, "/")
		if f != "+" && f != n {
			return false
		}
		switch {
		case !nameMore && !filterMore:
			return true
		case !nameMore:
			return filterRest == "#" // sport/# also matches sport
		case !filterMore:
			return false
		}
		filter, name = filterRest, nameRest
	}
}
