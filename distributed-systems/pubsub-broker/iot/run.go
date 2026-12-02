package iot

import (
	"context"
	"encoding/json"
	"fmt"
	"sync"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/client"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
)

// keepAlive is how often a device shows that it is there. The broker publishes its will when it was silent for
// half as much again.
const keepAlive = 5 * time.Second

// farewell limits the wait for the last PUBACKs of a device that stops.
const farewell = 2 * time.Second

// SensorOptions tell how a sensor works.
type SensorOptions struct {
	Every time.Duration // between two readings
	Count int           // readings before it stops; 0 goes on until the context ends
	QoS   byte
	Retry time.Duration // for a QoS 1 reading without a PUBACK
	Seed  uint64
	Log   func(line string)
}

// RunSensor publishes the readings of a sensor until ctx ends. Without a broker it goes on measuring, and what
// it measures in that time is lost; the numbers of the readings show the gap.
func RunSensor(ctx context.Context, addr string, s Sensor, o SensorOptions) error {
	signal, err := NewSignal(s, o.Seed)
	if err != nil {
		return err
	}
	ticker := time.NewTicker(o.Every)
	defer ticker.Stop()
	opts := client.Options{
		ID: "sensor-" + s.ID, Keep: true, KeepAlive: keepAlive, Retry: o.Retry,
		Will: &packet.Will{Topic: s.StatusTopic(), Payload: []byte("offline"), QoS: 1, Retain: true},
		OnDown: func(why error, wait time.Duration) {
			o.Log(fmt.Sprintf("%s has no broker (%v) and tries again in %v", s.ID, why, wait))
		},
	}
	opts.State = &client.State{}
	return client.Stay(ctx, addr, opts, func(ctx context.Context, c *client.Client) error {
		if _, err := c.Send(s.StatusTopic(), []byte("online"), 1, true); err != nil {
			return err
		}
		for o.Count == 0 || signal.seq < o.Count {
			select {
			case now := <-ticker.C:
				payload, err := json.Marshal(signal.Next(s, now))
				if err != nil {
					return err
				}
				if _, err := c.Send(s.ReadingTopic(), payload, o.QoS, false); err != nil {
					return err
				}
				continue
			case <-c.Done():
				return c.Err()
			case <-ctx.Done():
			}
			break
		}
		return leave(ctx, c, opts.State, s.StatusTopic(), o.Log)
	})
}

// leave waits until the broker has every message, and only then says offline: an "online" without a PUBACK could
// otherwise be sent again after it, and stay as the retained message. A device that cannot say goodbye breaks the
// connection, and the broker publishes its will, which says the same.
func leave(ctx context.Context, c *client.Client, state *client.State, status string, log func(string)) error {
	ctx, cancel := context.WithTimeout(context.WithoutCancel(ctx), farewell)
	defer cancel()
	err := settle(ctx, c, state)
	if err == nil {
		err = c.Publish(ctx, status, []byte("offline"), 1, true)
	}
	if err != nil {
		log(fmt.Sprintf("%s: no goodbye, and %d messages without a PUBACK: %v", status, state.Pending(), err))
		c.Abort()
	}
	return err
}

// settle waits until the broker has every message.
func settle(ctx context.Context, c *client.Client, state *client.State) error {
	for state.Pending() > 0 {
		select {
		case <-time.After(5 * time.Millisecond):
		case <-c.Done():
			return c.Err()
		case <-ctx.Done():
			return ctx.Err()
		}
	}
	return nil
}

// EdgeOptions tell how an edge node works.
type EdgeOptions struct {
	Window time.Duration
	Grace  time.Duration // how late a reading may be
	Retry  time.Duration // for a QoS 1 summary without a PUBACK
	Log    func(line string)
}

// RunEdge subscribes to the readings and publishes a summary of each window until ctx ends, and then of the
// windows that are still open. The broker keeps its session, so that a reading with QoS 1 is not lost while
// the edge node connects again.
func RunEdge(ctx context.Context, addr string, o EdgeOptions) error {
	var mu sync.Mutex
	a := NewAggregator(o.Window, o.Grace)
	opts := client.Options{
		ID: "edge", Keep: true, KeepAlive: keepAlive, Retry: o.Retry, State: &client.State{},
		Will: &packet.Will{Topic: "spa/status/edge", Payload: []byte("offline"), QoS: 1, Retain: true},
		OnMessage: func(m client.Message) {
			s, r, err := Parse(m.Topic, m.Payload)
			if err != nil {
				o.Log(err.Error())
				return
			}
			mu.Lock()
			a.Add(s, r)
			mu.Unlock()
		},
		OnDown: func(why error, wait time.Duration) {
			o.Log(fmt.Sprintf("the edge node has no broker (%v) and tries again in %v", why, wait))
		},
	}
	// publish goes on after an error: the state keeps what was not sent for the next connection. It waits for the
	// PUBACK of the last summary of the same topic, so that the retained one is never an older one sent again.
	last := map[string]*client.Delivery{}
	publish := func(c *client.Client, summaries []Summary) (failed error) {
		for _, s := range summaries {
			payload, err := json.Marshal(s)
			if err != nil {
				return err
			}
			if d := last[s.Topic()]; d != nil {
				select {
				case <-d.Done():
				case <-c.Done():
				}
			}
			d, err := c.Send(s.Topic(), payload, 1, true)
			if err != nil {
				failed = err
			}
			last[s.Topic()] = d
			o.Log(s.String())
		}
		return failed
	}
	return client.Stay(ctx, addr, opts, func(ctx context.Context, c *client.Client) error {
		if _, err := c.Subscribe(ctx, packet.Subscription{Filter: Readings, QoS: 1}); err != nil {
			return err
		}
		if _, err := c.Send("spa/status/edge", []byte("online"), 1, true); err != nil {
			return err
		}
		ticker := time.NewTicker(max(o.Window/10, 10*time.Millisecond))
		defer ticker.Stop()
		for ctx.Err() == nil {
			select {
			case now := <-ticker.C:
				mu.Lock()
				ready := a.Close(now)
				mu.Unlock()
				if err := publish(c, ready); err != nil {
					return err
				}
			case <-c.Done():
				return c.Err()
			case <-ctx.Done():
			}
		}
		mu.Lock()
		rest := a.CloseAll()
		late := a.Late
		mu.Unlock()
		if err := publish(c, rest); err != nil {
			return err
		}
		if late > 0 {
			o.Log(fmt.Sprintf("%d readings came after their window was closed", late))
		}
		return leave(ctx, c, opts.State, "spa/status/edge", o.Log)
	})
}

func (s Summary) String() string {
	sensors := "1 sensor"
	if s.Sensors != 1 {
		sensors = fmt.Sprint(s.Sensors, " sensors")
	}
	text := fmt.Sprintf("%s–%s %s/%s: %d readings of %s, %.1f to %.1f, mean %.2f %s",
		s.From.Format("15:04:05.0"), s.To.Format("15:04:05.0"), s.Room, s.Kind, s.Readings, sensors, s.Min, s.Max, s.Mean, s.Unit)
	if s.Duplicates > 0 {
		text += fmt.Sprintf(" (%d duplicates taken out)", s.Duplicates)
	}
	return text
}
