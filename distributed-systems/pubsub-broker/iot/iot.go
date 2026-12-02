// Package iot has the devices of a spa for capybaras: simulated sensors that publish readings, and an edge
// node that turns them into a summary for each window of time.
//
// The topics are:
//
//	spa/readings/<room>/<kind>/<sensor>   one reading, as JSON
//	spa/status/<sensor>                   online or offline, retained; offline is also the will
//	spa/summary/<room>/<kind>             the summary of the last window, as JSON, retained
package iot

import (
	"encoding/json"
	"errors"
	"fmt"
	"math"
	"math/rand/v2"
	"strings"
	"time"
)

// Readings is the filter for every reading.
const Readings = "spa/readings/+/+/+"

// Sensor is a device that measures one thing in one room.
type Sensor struct {
	ID, Room, Kind string
}

// ReadingTopic is where the sensor publishes.
func (s Sensor) ReadingTopic() string { return "spa/readings/" + s.Room + "/" + s.Kind + "/" + s.ID }

// StatusTopic is where the sensor says whether it is there.
func (s Sensor) StatusTopic() string { return "spa/status/" + s.ID }

// kind is what a sensor can measure: a value that swings around a mean.
type kind struct {
	name, unit         string
	mean, swing, noise float64
	whole              bool
}

var kinds = []kind{
	{"temperature", "°C", 38, 2.5, 0.2, false},
	{"humidity", "%", 82, 9, 1, false},
	{"noise", "dB", 31, 8, 3, false}, // they are quiet guests
	{"guests", "capybaras", 6, 4, 0.8, true},
}

var rooms = []string{"hot-tub", "mud-bath", "steam-room", "nap-room", "orange-pool"}

var names = []string{"otto", "bubbles", "mildred", "gus", "pickle", "duchess", "waffle", "moss", "barnaby", "sir-splash"}

// Kinds gives the names of what can be measured.
func Kinds() []string {
	var out []string
	for _, k := range kinds {
		out = append(out, k.name)
	}
	return out
}

// Spa gives n sensors, spread over the rooms and the kinds.
func Spa(n int) []Sensor {
	out := make([]Sensor, n)
	for i := range out {
		id := names[i%len(names)]
		if i >= len(names) {
			id += fmt.Sprint("-", i/len(names)+1)
		}
		// Five rooms and four kinds have no common factor, so twenty sensors cover every pair.
		out[i] = Sensor{id, rooms[i%len(rooms)], kinds[i%len(kinds)].name}
	}
	return out
}

// Reading is one measurement.
type Reading struct {
	Sensor string    `json:"sensor"`
	Seq    int       `json:"seq"` // 1, 2, 3...: a gap shows a lost reading, and a repetition a duplicate
	Value  float64   `json:"value"`
	Unit   string    `json:"unit"`
	At     time.Time `json:"at"`
}

// Parse reads a message of a reading, and takes the room and the kind from its topic.
func Parse(topic string, payload []byte) (Sensor, Reading, error) {
	levels := strings.Split(topic, "/")
	if len(levels) != 5 || levels[0] != "spa" || levels[1] != "readings" {
		return Sensor{}, Reading{}, fmt.Errorf("%q is not the topic of a reading", topic)
	}
	s := Sensor{levels[4], levels[2], levels[3]}
	var r Reading
	if err := json.Unmarshal(payload, &r); err != nil {
		return s, r, fmt.Errorf("the reading on %s is not valid: %w", topic, err)
	}
	if r.Sensor != s.ID || r.Seq < 1 || r.At.IsZero() {
		return s, r, errors.New("the reading on " + topic + " lacks its sensor, its number or its time")
	}
	return s, r, nil
}

// Signal makes the values of a sensor: a slow wave, different for each sensor, and noise. The same seed gives
// the same values.
type Signal struct {
	kind  kind
	rng   *rand.Rand
	phase float64
	seq   int
}

// NewSignal starts the values of a sensor.
func NewSignal(s Sensor, seed uint64) (*Signal, error) {
	for _, k := range kinds {
		if k.name == s.Kind {
			// The name of the sensor goes into the seed, so that two sensors do not move together.
			h := uint64(14695981039346656037)
			for _, b := range []byte(s.Room + "/" + s.ID) {
				h = (h ^ uint64(b)) * 1099511628211
			}
			rng := rand.New(rand.NewPCG(seed, h))
			return &Signal{kind: k, rng: rng, phase: rng.Float64() * 2 * math.Pi}, nil
		}
	}
	return nil, fmt.Errorf("no sensor measures %q; the kinds are %s", s.Kind, strings.Join(Kinds(), ", "))
}

// Next gives the next reading.
func (g *Signal) Next(s Sensor, at time.Time) Reading {
	g.seq++
	k := g.kind
	v := k.mean + k.swing*math.Sin(g.phase+float64(g.seq)/12) + k.noise*g.rng.NormFloat64()
	if k.whole {
		v = math.Max(0, math.Round(v))
	} else {
		v = math.Round(v*10) / 10
	}
	if k.unit == "%" {
		v = min(v, 100)
	}
	return Reading{s.ID, g.seq, v, k.unit, at}
}
