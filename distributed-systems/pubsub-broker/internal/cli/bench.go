package cli

import (
	"context"
	"encoding/binary"
	"errors"
	"fmt"
	"net"
	"slices"
	"strconv"
	"strings"
	"sync"
	"time"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/broker"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/client"
	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
)

// bench measures pairs of a publisher and a subscriber, each with a topic of its own. The first number is how
// many messages go through when every publisher sends as fast as it can; the latencies come from a second
// run, with a fixed and low rate, because with full queues they would only say how long the queues are.
func (r *runner) bench(args []string) (int, error) {
	f := r.flags("bench", "", "messages per second and latency, with pairs of a publisher and a subscriber")
	list := f.String("pairs", "1,10,50,200", "numbers of `pairs` to measure")
	messages := f.Int("messages", 100000, "messages of each throughput run, over all pairs (`n`)")
	rate := f.Int("rate", 1000, "messages per second of each latency run, over all pairs (`n`)")
	seconds := f.Duration("time", 3*time.Second, "length of each latency run (`time`)")
	size := f.Int("size", 100, "`bytes` of each message, 16 at least")
	addr := f.String("broker", "", "`address` of another broker to measure, instead of one in this process")
	if err := parseAll(f, args); err != nil {
		return ExitOK, err
	}
	var pairs []int
	for s := range strings.SplitSeq(*list, ",") {
		n, err := strconv.Atoi(strings.TrimSpace(s))
		if err != nil || n < 1 || n > 5000 {
			return 0, mistake{fmt.Errorf("%q is not a number of pairs from 1 to 5000", s)}
		}
		pairs = append(pairs, n)
	}
	if *messages < 1 || *rate < 1 || *size < 16 || *size > 1<<20 {
		return 0, mistake{errors.New("--messages and --rate have to be 1 or more, and --size from 16 to 1048576")}
	}
	table := grid{header: []string{"QoS", "pairs", "messages/s", "latency: median", "99 %", "greatest"}}
	for _, qos := range []byte{0, 1} {
		for _, n := range pairs {
			row, err := r.measure(*addr, qos, n, *messages, *rate, *size, *seconds)
			if err != nil {
				return 0, err
			}
			table.rows = append(table.rows, row)
		}
	}
	fmt.Fprint(r.Stdout, table.String())
	return ExitOK, nil
}

func (r *runner) measure(addr string, qos byte, pairs, messages, rate, size int, length time.Duration) ([]string, error) {
	if addr == "" {
		l, err := net.Listen("tcp", "127.0.0.1:0")
		if err != nil {
			return nil, err
		}
		// Nothing may be dropped: each subscriber has room for all the messages of its publisher.
		b := broker.New(broker.Options{Queue: messages + 1})
		go b.Serve(l)
		defer b.Close()
		addr = l.Addr().String()
	}
	ctx, cancel := context.WithTimeout(r.ctx, 2*time.Minute+length)
	defer cancel()
	each := max(1, messages/pairs)
	fast, err := play(ctx, addr, qos, pairs, each, size, 0)
	if err != nil {
		return nil, err
	}
	pause := time.Second * time.Duration(pairs) / time.Duration(rate)
	calm, err := play(ctx, addr, qos, pairs, max(1, int(length/pause)), size, pause)
	if err != nil {
		return nil, err
	}
	slices.Sort(calm.latencies)
	at := func(share float64) string {
		return fmt.Sprintf("%.2f ms", calm.latencies[int(share*float64(len(calm.latencies)-1))].Seconds()*1000)
	}
	return []string{fmt.Sprint(qos), fmt.Sprint(pairs), fmt.Sprintf("%.0f", float64(each*pairs)/fast.took.Seconds()),
		at(0.5), at(0.99), at(1)}, nil
}

type result struct {
	took      time.Duration
	latencies []time.Duration
}

// play sends each messages through each pair, with a pause between them or as fast as they go, and ends when
// the last one has arrived.
func play(ctx context.Context, addr string, qos byte, pairs, each, size int, pause time.Duration) (result, error) {
	ctx, cancel := context.WithCancelCause(ctx)
	defer cancel(nil)
	start := time.Now()
	latencies := make([][]time.Duration, pairs)
	var arrived, sent sync.WaitGroup
	publishers := make([]*client.Client, pairs)
	for i := range pairs {
		arrived.Add(1)
		subscriber, err := client.Connect(ctx, addr, client.Options{OnMessage: func(m client.Message) {
			if len(latencies[i]) == each {
				return // one that was sent again
			}
			then := time.Duration(binary.BigEndian.Uint64(m.Payload))
			latencies[i] = append(latencies[i], time.Since(start)-then)
			if len(latencies[i]) == each {
				arrived.Done()
			}
		}})
		if err != nil {
			return result{}, err
		}
		defer subscriber.Abort()
		topic := fmt.Sprintf("bench/%d/%d", start.UnixNano(), i)
		if _, err := subscriber.Subscribe(ctx, packet.Subscription{Filter: topic, QoS: qos}); err != nil {
			return result{}, err
		}
		if publishers[i], err = client.Connect(ctx, addr, client.Options{}); err != nil {
			return result{}, err
		}
		defer publishers[i].Abort()
	}
	begin := time.Now()
	for i, c := range publishers {
		topic := fmt.Sprintf("bench/%d/%d", start.UnixNano(), i)
		sent.Go(func() {
			// With QoS 1, as many messages wait for a PUBACK as the broker lets wait on the other side.
			window := make(chan *client.Delivery, 20)
			var acks sync.WaitGroup
			acks.Go(func() {
				for d := range window {
					select {
					case <-d.Done():
					case <-c.Done():
					}
				}
			})
			// The publishers start at different moments, so that they do not send all at the same time.
			next := time.Now().Add(pause * time.Duration(i) / time.Duration(pairs))
			for range each {
				if pause > 0 {
					time.Sleep(time.Until(next))
					next = next.Add(pause)
				}
				payload := make([]byte, size)
				binary.BigEndian.PutUint64(payload, uint64(time.Since(start)))
				d, err := c.Send(topic, payload, qos, false)
				if err != nil {
					cancel(err)
					break
				}
				if d != nil {
					window <- d
				}
			}
			close(window)
			acks.Wait()
		})
	}
	done := make(chan struct{})
	go func() { arrived.Wait(); close(done) }()
	select {
	case <-done:
	case <-ctx.Done():
		return result{}, fmt.Errorf("the messages did not all arrive: %w", context.Cause(ctx))
	}
	took := time.Since(begin)
	sent.Wait()
	return result{took, slices.Concat(latencies...)}, nil
}
