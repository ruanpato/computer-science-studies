// Package lossy is a link between clients and a broker that loses the packets it is told to lose. TCP does not
// lose a packet in the middle of a connection, so this stands for what does get lost: a program that stops
// between receiving a message and acknowledging it, and a connection that breaks in between.
package lossy

import (
	"bufio"
	"net"
	"sync"

	"github.com/ruanpato/computer-science-studies/distributed-systems/pubsub-broker/packet"
)

// Drop tells whether to lose a packet. up is true on the way to the broker. It is called by one goroutine at
// a time.
type Drop func(up bool, p packet.Packet) bool

// Link is a TCP address that leads to a broker.
type Link struct {
	listener net.Listener
	target   string
	drop     Drop

	mu     sync.Mutex
	closed bool
	conns  map[net.Conn]struct{}
	lost   int
	wg     sync.WaitGroup
}

// New starts a link to target on a port of 127.0.0.1 that the system chooses.
func New(target string, drop Drop) (*Link, error) {
	l, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		return nil, err
	}
	k := &Link{listener: l, target: target, drop: drop, conns: map[net.Conn]struct{}{}}
	k.wg.Go(k.accept)
	return k, nil
}

// Addr is the address for the clients.
func (k *Link) Addr() string { return k.listener.Addr().String() }

// Lost gives the number of packets lost.
func (k *Link) Lost() int {
	k.mu.Lock()
	defer k.mu.Unlock()
	return k.lost
}

// Cut breaks every connection, and takes new ones.
func (k *Link) Cut() {
	k.mu.Lock()
	defer k.mu.Unlock()
	for c := range k.conns {
		c.Close()
	}
}

// Close ends the link and its connections.
func (k *Link) Close() {
	k.mu.Lock()
	k.closed = true
	k.mu.Unlock()
	k.listener.Close()
	k.Cut()
	k.wg.Wait()
}

func (k *Link) accept() {
	for {
		client, err := k.listener.Accept()
		if err != nil {
			return
		}
		broker, err := net.Dial("tcp", k.target)
		if err != nil {
			client.Close()
			continue
		}
		k.mu.Lock()
		if k.closed {
			k.mu.Unlock()
			client.Close()
			broker.Close()
			return
		}
		k.conns[client], k.conns[broker] = struct{}{}, struct{}{}
		k.wg.Go(func() { k.copy(broker, client, true) })
		k.wg.Go(func() { k.copy(client, broker, false) })
		k.mu.Unlock()
	}
}

func (k *Link) copy(to, from net.Conn, up bool) {
	defer func() {
		to.Close()
		from.Close()
		k.mu.Lock()
		delete(k.conns, from)
		k.mu.Unlock()
	}()
	r := bufio.NewReader(from)
	for {
		p, err := packet.Read(r, packet.MaxRemaining)
		if err != nil {
			return
		}
		k.mu.Lock()
		lose := k.drop(up, p)
		if lose {
			k.lost++
		}
		k.mu.Unlock()
		if lose {
			continue
		}
		data, err := packet.Append(nil, p)
		if err != nil {
			return
		}
		if _, err := to.Write(data); err != nil {
			return
		}
	}
}
