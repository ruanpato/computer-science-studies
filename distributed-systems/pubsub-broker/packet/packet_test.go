package packet

import (
	"bufio"
	"bytes"
	"errors"
	"io"
	"math/rand/v2"
	"reflect"
	"strings"
	"testing"
)

func text(s string) *string { return &s }

// The bytes follow the tables of the specification, worked out by hand for each packet.
var samples = []struct {
	name   string
	packet Packet
	bytes  string
}{
	{"connect", &Connect{ClientID: "otter", Clean: true, KeepAlive: 10},
		"\x10\x11\x00\x04MQTT\x04\x02\x00\x0a\x00\x05otter"},
	{"connect with a will and credentials", &Connect{ClientID: "a", KeepAlive: 300,
		Will: &Will{Topic: "w", Payload: []byte("bye"), QoS: 1, Retain: true}, User: text("u"), Password: []byte("pw")},
		"\x10\x1c\x00\x04MQTT\x04\xec\x01\x2c\x00\x01a\x00\x01w\x00\x03bye\x00\x01u\x00\x02pw"},
	{"connack", &Connack{SessionPresent: true}, "\x20\x02\x01\x00"},
	{"connack with a refusal", &Connack{Code: BadProtocol}, "\x20\x02\x00\x01"},
	{"publish with QoS 0", &Publish{Topic: "a/b", Payload: []byte("hi")}, "\x30\x07\x00\x03a/bhi"},
	{"publish with QoS 1 again", &Publish{Topic: "a/b", Payload: []byte("hi"), QoS: 1, Dup: true, Retain: true, ID: 10},
		"\x3b\x09\x00\x03a/b\x00\x0ahi"},
	{"publish without a payload", &Publish{Topic: "a", Payload: []byte{}, Retain: true}, "\x31\x03\x00\x01a"},
	{"puback", &Puback{ID: 0x1234}, "\x40\x02\x12\x34"},
	{"subscribe", &Subscribe{ID: 10, Topics: []Subscription{{"a/b", 1}, {"c/+", 2}}},
		"\x82\x0e\x00\x0a\x00\x03a/b\x01\x00\x03c/+\x02"},
	{"suback", &Suback{ID: 10, Codes: []byte{0, 1, 2, Failure}}, "\x90\x06\x00\x0a\x00\x01\x02\x80"},
	{"unsubscribe", &Unsubscribe{ID: 10, Filters: []string{"a/b", "#"}}, "\xa2\x0a\x00\x0a\x00\x03a/b\x00\x01#"},
	{"unsuback", &Unsuback{ID: 10}, "\xb0\x02\x00\x0a"},
	{"pingreq", &Pingreq{}, "\xc0\x00"},
	{"pingresp", &Pingresp{}, "\xd0\x00"},
	{"disconnect", &Disconnect{}, "\xe0\x00"},
}

func read(s string, limit int) (Packet, error) {
	return Read(bufio.NewReader(strings.NewReader(s)), limit)
}

// Each packet becomes the bytes of the specification, and the bytes become the packet again.
func TestBytes(t *testing.T) {
	for _, s := range samples {
		got, err := Append(nil, s.packet)
		if err != nil || string(got) != s.bytes {
			t.Errorf("%s: % x, %v; want % x", s.name, got, err, s.bytes)
		}
		back, err := read(s.bytes, 1000)
		if err != nil || !reflect.DeepEqual(back, s.packet) {
			t.Errorf("%s: read %v, %v", s.name, back, err)
		}
	}
}

// The length of the body takes one byte more at 128, 16384 and 2097152, as in table 2.4 of the specification.
func TestRemainingLength(t *testing.T) {
	for n, want := range map[int]string{
		0: "\x00", 127: "\x7f", 128: "\x80\x01", 321: "\xc1\x02", 16383: "\xff\x7f", 16384: "\x80\x80\x01",
		2097151: "\xff\xff\x7f", 2097152: "\x80\x80\x80\x01", MaxRemaining: "\xff\xff\xff\x7f",
	} {
		if got := string(appendLength(nil, n)); got != want {
			t.Errorf("%d: % x, want % x", n, got, want)
		}
		if got, err := readLength(bufio.NewReader(strings.NewReader(want)), TypePublish); got != n || err != nil {
			t.Errorf("% x: %d, %v; want %d", want, got, err, n)
		}
	}
}

// A connection that breaks at any byte of any packet is noticed: never a packet, and io.EOF only before the
// first byte.
func TestCutAnywhere(t *testing.T) {
	for _, s := range samples {
		for n := range len(s.bytes) {
			p, err := read(s.bytes[:n], 1000)
			want := io.ErrUnexpectedEOF
			if n == 0 {
				want = io.EOF
			}
			if p != nil || err != want {
				t.Errorf("%s cut at %d: %v, %v; want %v", s.name, n, p, err, want)
			}
		}
	}
}

// Packets that break a rule are refused, and the error says which rule.
func TestMalformed(t *testing.T) {
	const head = "\x00\x04MQTT\x04"
	for _, c := range []struct{ name, bytes, want string }{
		{"type 0", "\x00\x00", "no such type"},
		{"type 15", "\xf0\x00", "no such type"},
		{"flags of SUBSCRIBE", "\x80\x06\x00\x01\x00\x01a\x00", "flags are 0000 instead of 0010"},
		{"flags of PINGREQ", "\xc1\x00", "flags are 0001"},
		{"a length of five bytes", "\x30\x80\x80\x80\x80\x01", "more than four bytes"},
		{"QoS 3", "\x36\x05\x00\x01a\x00\x01", "MQTT-3.3.1-4"},
		{"QoS 2", "\x34\x05\x00\x01a\x00\x01", "QoS 2 is not supported"},
		{"PUBREL", "\x62\x02\x00\x01", "QoS 2 is not supported"},
		{"DUP with QoS 0", "\x38\x03\x00\x01a", "MQTT-3.3.1-2"},
		{"identifier 0", "\x32\x05\x00\x01a\x00\x00", "MQTT-2.3.1-1"},
		{"a topic longer than the packet", "\x30\x03\x00\x09a", "ends in the middle of a field"},
		{"a topic that is not UTF-8", "\x30\x04\x00\x02\xff\xfe", "MQTT-1.5.3-1"},
		{"a surrogate in the topic", "\x30\x05\x00\x03\xed\xa0\x80", "MQTT-1.5.3-1"},
		{"U+0000 in the topic", "\x30\x05\x00\x03a\x00b", "MQTT-1.5.3-2"},
		{"SUBSCRIBE without a filter", "\x82\x02\x00\x01", "MQTT-3.8.3-3"},
		{"SUBSCRIBE with QoS 3", "\x82\x06\x00\x01\x00\x01a\x03", "MQTT-3-8.3-4"},
		{"UNSUBSCRIBE without a filter", "\xa2\x02\x00\x01", "MQTT-3.10.3-2"},
		{"bytes after PUBACK", "\x40\x03\x00\x01\x00", "1 bytes are left"},
		{"another protocol", "\x10\x0d\x00\x04MQTD\x04\x02\x00\x00\x00\x01a", "MQTT-3.1.2-1"},
		{"the reserved flag of CONNECT", "\x10\x0d" + head + "\x03\x00\x00\x00\x01a", "MQTT-3.1.2-3"},
		{"a will with QoS 3", "\x10\x13" + head + "\x1e\x00\x00\x00\x01a\x00\x01w\x00\x01m", "MQTT-3.1.2-14"},
		{"the QoS of no will", "\x10\x0d" + head + "\x0a\x00\x00\x00\x01a", "MQTT-3.1.2-13"},
		{"a password without a user", "\x10\x10" + head + "\x42\x00\x00\x00\x01a\x00\x01p", "MQTT-3.1.2-22"},
	} {
		p, err := read(c.bytes, 1000)
		var protocol *ProtocolError
		if p != nil || !errors.As(err, &protocol) || !strings.Contains(err.Error(), c.want) {
			t.Errorf("%s: %v, %v; want %q", c.name, p, err, c.want)
		}
	}
}

// Two mistakes in a CONNECT have an answer of their own before the connection ends.
func TestRefused(t *testing.T) {
	for _, c := range []struct {
		name, bytes string
		code        Code
	}{
		{"MQTT 5", "\x10\x0e\x00\x04MQTT\x05\x02\x00\x00\x00\x00\x01a", BadProtocol},
		{"no name and a session to keep", "\x10\x0c\x00\x04MQTT\x04\x00\x00\x00\x00\x00", IdentifierRejected},
	} {
		_, err := read(c.bytes, 1000)
		var refused *Refused
		if !errors.As(err, &refused) || refused.Code != c.code {
			t.Errorf("%s: %v, want %v", c.name, err, c.code)
		}
	}
}

// A packet that announces 256 MiB is refused at its header, without memory for a body that may never come.
func TestTooLarge(t *testing.T) {
	r := bufio.NewReader(strings.NewReader("\x30\xff\xff\xff\x7f"))
	allocations := testing.Benchmark(func(b *testing.B) {
		b.ReportAllocs()
		for b.Loop() {
			r.Reset(strings.NewReader("\x30\xff\xff\xff\x7f"))
			if _, err := Read(r, 1<<20); !errors.Is(err, ErrTooLarge) {
				b.Fatal(err)
			}
		}
	})
	if got := allocations.AllocedBytesPerOp(); got > 1000 {
		t.Errorf("%d bytes were allocated", got)
	}
}

// What cannot go in a packet is an error of the sender.
func TestUnwritable(t *testing.T) {
	for _, p := range []Packet{
		&Publish{Topic: "a", QoS: 1}, &Publish{Topic: "a", QoS: 2, ID: 1}, &Publish{Topic: "a", Dup: true},
		&Publish{Topic: "a\x00"}, &Publish{Topic: "\xff"}, &Publish{Topic: strings.Repeat("a", 1<<16)},
		&Subscribe{ID: 1}, &Subscribe{Topics: []Subscription{{"a", 0}}}, &Subscribe{ID: 1, Topics: []Subscription{{"a", 3}}},
		&Unsubscribe{ID: 1}, &Puback{}, &Connect{Password: []byte("p")}, &Connect{Will: &Will{Topic: "a", QoS: 3}},
	} {
		if data, err := Append([]byte("before"), p); err == nil || string(data) != "before" {
			t.Errorf("%v: %q, %v", p, data, err)
		}
	}
}

// Property: random packets go through the bytes and come back the same, also one after the other.
func TestRandomPackets(t *testing.T) {
	rng := rand.New(rand.NewPCG(107, 1))
	for range 2000 {
		var packets []Packet
		var data []byte
		for range 1 + rng.IntN(5) {
			p := random(rng)
			var err error
			if data, err = Append(data, p); err != nil {
				t.Fatalf("%v: %v", p, err)
			}
			packets = append(packets, p)
		}
		r := bufio.NewReader(bytes.NewReader(data))
		for _, want := range packets {
			got, err := Read(r, MaxRemaining)
			if err != nil || !reflect.DeepEqual(got, want) {
				t.Fatalf("got %#v, %v; want %#v", got, err, want)
			}
		}
		if _, err := Read(r, MaxRemaining); err != io.EOF {
			t.Fatalf("after the last packet: %v", err)
		}
	}
}

func random(rng *rand.Rand) Packet {
	name := func() string {
		runes := []rune("abz/+#ãç水🦦 ")
		s := make([]rune, rng.IntN(20))
		for i := range s {
			s[i] = runes[rng.IntN(len(runes))]
		}
		return string(s)
	}
	blob := func() []byte {
		b := make([]byte, rng.IntN(300))
		for i := range b {
			b[i] = byte(rng.Uint32())
		}
		return b
	}
	id := uint16(1 + rng.IntN(0xFFFF))
	switch rng.IntN(11) {
	case 0:
		p := &Connect{ClientID: "c" + name(), Clean: rng.IntN(2) == 0, KeepAlive: uint16(rng.Uint32())}
		if rng.IntN(2) == 0 {
			p.Will = &Will{name(), blob(), byte(rng.IntN(3)), rng.IntN(2) == 0}
		}
		if rng.IntN(2) == 0 {
			p.User = text(name())
			if rng.IntN(2) == 0 {
				p.Password = blob()
			}
		}
		return p
	case 1:
		return &Connack{rng.IntN(2) == 0, Code(rng.IntN(6))}
	case 2:
		p := &Publish{Topic: name(), Payload: blob(), QoS: byte(rng.IntN(2)), Retain: rng.IntN(2) == 0}
		if p.QoS == 1 {
			p.ID, p.Dup = id, rng.IntN(2) == 0
		}
		return p
	case 3:
		return &Puback{id}
	case 4:
		p := &Subscribe{ID: id}
		for range 1 + rng.IntN(4) {
			p.Topics = append(p.Topics, Subscription{name(), byte(rng.IntN(3))})
		}
		return p
	case 5:
		return &Suback{id, []byte{0, 1, 2, Failure}[:1+rng.IntN(4)]}
	case 6:
		p := &Unsubscribe{ID: id}
		for range 1 + rng.IntN(4) {
			p.Filters = append(p.Filters, name())
		}
		return p
	case 7:
		return &Unsuback{id}
	case 8:
		return &Pingreq{}
	case 9:
		return &Pingresp{}
	}
	return &Disconnect{}
}

// FuzzRead looks for bytes that make Read panic, or give a packet that cannot be written, or that is another
// one after it is written and read. go test ./packet -fuzz FuzzRead goes on looking.
func FuzzRead(f *testing.F) {
	for _, s := range samples {
		f.Add([]byte(s.bytes))
	}
	f.Fuzz(func(t *testing.T, data []byte) {
		p, err := Read(bufio.NewReader(bytes.NewReader(data)), 1<<16)
		if err != nil {
			if p != nil {
				t.Fatalf("%v with the error %v", p, err)
			}
			return
		}
		again, err := Append(nil, p)
		if err != nil {
			t.Fatalf("% x became %#v, which cannot be written: %v", data, p, err)
		}
		back, err := Read(bufio.NewReader(bytes.NewReader(again)), 1<<16)
		if err != nil || !reflect.DeepEqual(back, p) {
			t.Fatalf("% x became %#v and then %#v, %v", data, p, back, err)
		}
		if p.String() == "" {
			t.Fatal("no text")
		}
	})
}
