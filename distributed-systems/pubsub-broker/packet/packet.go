// Package packet reads and writes the control packets of MQTT 3.1.1 that a broker with QoS 0 and 1 needs.
//
// A packet is a fixed header, with the type, four flags and the length of what follows, and a body. Errors
// name the statement of the specification that a packet breaks, such as [MQTT-3.3.1-4].
package packet

import "fmt"

// Type is the number of a kind of packet, in the four high bits of its first byte.
type Type byte

// The types of MQTT 3.1.1.
const (
	TypeConnect     Type = 1
	TypeConnack     Type = 2
	TypePublish     Type = 3
	TypePuback      Type = 4
	TypePubrec      Type = 5
	TypePubrel      Type = 6
	TypePubcomp     Type = 7
	TypeSubscribe   Type = 8
	TypeSuback      Type = 9
	TypeUnsubscribe Type = 10
	TypeUnsuback    Type = 11
	TypePingreq     Type = 12
	TypePingresp    Type = 13
	TypeDisconnect  Type = 14
)

var typeNames = [...]string{"", "CONNECT", "CONNACK", "PUBLISH", "PUBACK", "PUBREC", "PUBREL", "PUBCOMP",
	"SUBSCRIBE", "SUBACK", "UNSUBSCRIBE", "UNSUBACK", "PINGREQ", "PINGRESP", "DISCONNECT"}

func (t Type) String() string {
	if t == 0 || int(t) >= len(typeNames) {
		return fmt.Sprintf("type %d", byte(t))
	}
	return typeNames[t]
}

// Packet is one control packet.
type Packet interface {
	Type() Type
	String() string
	// flags gives the four low bits of the first byte.
	flags() byte
	// body appends the variable header and the payload.
	body(dst []byte) ([]byte, error)
}

// Protocol is the number of MQTT 3.1.1 in a CONNECT packet.
const Protocol = 4

// Code is the answer to a CONNECT packet.
type Code byte

// The answers of a broker to a CONNECT packet.
const (
	Accepted           Code = 0
	BadProtocol        Code = 1
	IdentifierRejected Code = 2
	ServerUnavailable  Code = 3
	BadCredentials     Code = 4
	NotAuthorized      Code = 5
)

func (c Code) String() string {
	switch c {
	case Accepted:
		return "accepted"
	case BadProtocol:
		return "unacceptable protocol version"
	case IdentifierRejected:
		return "identifier rejected"
	case ServerUnavailable:
		return "server unavailable"
	case BadCredentials:
		return "bad user name or password"
	case NotAuthorized:
		return "not authorized"
	}
	return fmt.Sprintf("code %d", byte(c))
}

// Failure is the code of a SUBACK for a filter that the broker did not accept.
const Failure = 0x80

// Will is the message that the broker publishes for a client that goes away without a DISCONNECT.
type Will struct {
	Topic   string
	Payload []byte
	QoS     byte
	Retain  bool
}

// Connect is the first packet of a client.
type Connect struct {
	ClientID  string
	Clean     bool   // start without the session of the last time, and leave none behind
	KeepAlive uint16 // seconds; 0 turns it off
	Will      *Will
	// The broker of this work accepts any credentials, and its trace does not show them.
	User     *string
	Password []byte // sent only with a user name
}

// Connack is the answer to a Connect.
type Connack struct {
	SessionPresent bool // the broker kept the session of an earlier connection
	Code           Code
}

// Publish carries a message, from a client to the broker or from the broker to a client.
type Publish struct {
	Topic   string
	Payload []byte
	QoS     byte
	Retain  bool
	Dup     bool   // this packet may have been sent before
	ID      uint16 // only with QoS 1
}

// Puback says that the Publish with this ID, and QoS 1, arrived.
type Puback struct{ ID uint16 }

// Subscription is a topic filter and the highest QoS that the client wants for it.
type Subscription struct {
	Filter string
	QoS    byte
}

// Subscribe asks for the messages of some topic filters.
type Subscribe struct {
	ID     uint16
	Topics []Subscription
}

// Suback answers a Subscribe, with the QoS granted to each filter or Failure.
type Suback struct {
	ID    uint16
	Codes []byte
}

// Unsubscribe takes topic filters back.
type Unsubscribe struct {
	ID      uint16
	Filters []string
}

// Unsuback answers an Unsubscribe.
type Unsuback struct{ ID uint16 }

// Pingreq shows that a client without anything to say is still there.
type Pingreq struct{}

// Pingresp answers a Pingreq.
type Pingresp struct{}

// Disconnect is the last packet of a client that leaves on purpose: the broker forgets its will.
type Disconnect struct{}

func (*Connect) Type() Type     { return TypeConnect }
func (*Connack) Type() Type     { return TypeConnack }
func (*Publish) Type() Type     { return TypePublish }
func (*Puback) Type() Type      { return TypePuback }
func (*Subscribe) Type() Type   { return TypeSubscribe }
func (*Suback) Type() Type      { return TypeSuback }
func (*Unsubscribe) Type() Type { return TypeUnsubscribe }
func (*Unsuback) Type() Type    { return TypeUnsuback }
func (*Pingreq) Type() Type     { return TypePingreq }
func (*Pingresp) Type() Type    { return TypePingresp }
func (*Disconnect) Type() Type  { return TypeDisconnect }

func (p *Connect) String() string {
	s := fmt.Sprintf("CONNECT client=%q clean=%d keep-alive=%ds", p.ClientID, bit(p.Clean, 0), p.KeepAlive)
	if p.Will != nil {
		s += fmt.Sprintf(" will=%s qos=%d retain=%d", p.Will.Topic, p.Will.QoS, bit(p.Will.Retain, 0))
	}
	return s
}

func (p *Connack) String() string {
	return fmt.Sprintf("CONNACK %v session-present=%d", p.Code, bit(p.SessionPresent, 0))
}

func (p *Publish) String() string {
	s := fmt.Sprintf("PUBLISH %s qos=%d", p.Topic, p.QoS)
	if p.QoS > 0 {
		s += fmt.Sprintf(" id=%d", p.ID)
	}
	if p.Dup {
		s += " DUP"
	}
	if p.Retain {
		s += " RETAIN"
	}
	return s + fmt.Sprintf(" (%d bytes)", len(p.Payload))
}

func (p *Puback) String() string { return fmt.Sprintf("PUBACK id=%d", p.ID) }

func (p *Subscribe) String() string {
	s := fmt.Sprintf("SUBSCRIBE id=%d", p.ID)
	for _, t := range p.Topics {
		s += fmt.Sprintf(" %s(qos=%d)", t.Filter, t.QoS)
	}
	return s
}

func (p *Suback) String() string {
	s := fmt.Sprintf("SUBACK id=%d", p.ID)
	for _, c := range p.Codes {
		if c == Failure {
			s += " refused"
		} else {
			s += fmt.Sprintf(" granted=%d", c)
		}
	}
	return s
}

func (p *Unsubscribe) String() string {
	s := fmt.Sprintf("UNSUBSCRIBE id=%d", p.ID)
	for _, f := range p.Filters {
		s += " " + f
	}
	return s
}

func (p *Unsuback) String() string { return fmt.Sprintf("UNSUBACK id=%d", p.ID) }
func (*Pingreq) String() string    { return "PINGREQ" }
func (*Pingresp) String() string   { return "PINGRESP" }
func (*Disconnect) String() string { return "DISCONNECT" }

// bit gives 1 moved n places to the left when on is true, and 0 when it is not.
func bit(on bool, n int) byte {
	if on {
		return 1 << n
	}
	return 0
}
