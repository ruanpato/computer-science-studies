package packet

import (
	"encoding/binary"
	"fmt"
	"unicode/utf8"
)

// MaxRemaining is the greatest length that the fixed header can hold: four groups of seven bits.
const MaxRemaining = 1<<28 - 1

// Append writes a packet after dst.
func Append(dst []byte, p Packet) ([]byte, error) {
	body, err := p.body(nil)
	if err != nil {
		return dst, fmt.Errorf("%v: %w", p.Type(), err)
	}
	if len(body) > MaxRemaining {
		return dst, fmt.Errorf("%v: the body has %d bytes, and the most is %d", p.Type(), len(body), MaxRemaining)
	}
	dst = append(dst, byte(p.Type())<<4|p.flags())
	dst = appendLength(dst, len(body))
	return append(dst, body...), nil
}

// appendLength writes a length in groups of seven bits, the lowest first; the high bit of a byte says that
// there is one more.
func appendLength(dst []byte, n int) []byte {
	for n >= 0x80 {
		dst = append(dst, byte(n)|0x80)
		n >>= 7
	}
	return append(dst, byte(n))
}

// appendString writes a text or a block of bytes after its length in two bytes.
func appendString[T string | []byte](dst []byte, s T) ([]byte, error) {
	if len(s) > 0xFFFF {
		return dst, fmt.Errorf("a field of %d bytes does not fit: the most is 65535", len(s))
	}
	dst = binary.BigEndian.AppendUint16(dst, uint16(len(s)))
	return append(dst, s...), nil
}

func appendText(dst []byte, s string) ([]byte, error) {
	if err := checkText(s); err != nil {
		return dst, err
	}
	return appendString(dst, s)
}

// checkText tells whether a text may go in a packet.
func checkText(s string) error {
	if !utf8.ValidString(s) {
		return fmt.Errorf("the text %q is not UTF-8 [MQTT-1.5.3-1]", s)
	}
	for i := range len(s) {
		if s[i] == 0 {
			return fmt.Errorf("the text %q has the character U+0000 [MQTT-1.5.3-2]", s)
		}
	}
	return nil
}

func (*Connect) flags() byte     { return 0 }
func (*Connack) flags() byte     { return 0 }
func (*Puback) flags() byte      { return 0 }
func (*Subscribe) flags() byte   { return 0b0010 }
func (*Suback) flags() byte      { return 0 }
func (*Unsubscribe) flags() byte { return 0b0010 }
func (*Unsuback) flags() byte    { return 0 }
func (*Pingreq) flags() byte     { return 0 }
func (*Pingresp) flags() byte    { return 0 }
func (*Disconnect) flags() byte  { return 0 }

func (p *Publish) flags() byte {
	return bit(p.Dup, 3) | p.QoS<<1 | bit(p.Retain, 0)
}

func (p *Connect) body(dst []byte) ([]byte, error) {
	flags := bit(p.Clean, 1)
	if w := p.Will; w != nil {
		if w.QoS > 2 {
			return nil, fmt.Errorf("a will with QoS %d", w.QoS)
		}
		flags |= 1<<2 | w.QoS<<3 | bit(w.Retain, 5)
	}
	if p.User != nil {
		flags |= 1<<7 | bit(p.Password != nil, 6)
	} else if p.Password != nil {
		return nil, fmt.Errorf("a password without a user name [MQTT-3.1.2-22]")
	}
	dst = append(dst, 0, 4, 'M', 'Q', 'T', 'T', Protocol, flags)
	dst = binary.BigEndian.AppendUint16(dst, p.KeepAlive)
	dst, err := appendText(dst, p.ClientID)
	if err == nil && p.Will != nil {
		if dst, err = appendText(dst, p.Will.Topic); err == nil {
			dst, err = appendString(dst, p.Will.Payload)
		}
	}
	if err == nil && p.User != nil {
		if dst, err = appendText(dst, *p.User); err == nil && p.Password != nil {
			dst, err = appendString(dst, p.Password)
		}
	}
	return dst, err
}

func (p *Connack) body(dst []byte) ([]byte, error) {
	return append(dst, bit(p.SessionPresent, 0), byte(p.Code)), nil
}

func (p *Publish) body(dst []byte) ([]byte, error) {
	if p.QoS > 1 {
		return nil, errQoS2
	}
	dst = make([]byte, 0, 4+len(p.Topic)+len(p.Payload))
	dst, err := appendText(dst, p.Topic)
	if err != nil {
		return nil, err
	}
	if p.QoS > 0 {
		if dst, err = appendID(dst, p.ID); err != nil {
			return nil, err
		}
	} else if p.Dup {
		return nil, fmt.Errorf("DUP with QoS 0 [MQTT-3.3.1-2]")
	}
	return append(dst, p.Payload...), nil
}

func (p *Puback) body(dst []byte) ([]byte, error)   { return appendID(dst, p.ID) }
func (p *Unsuback) body(dst []byte) ([]byte, error) { return appendID(dst, p.ID) }
func (*Pingreq) body(dst []byte) ([]byte, error)    { return dst, nil }
func (*Pingresp) body(dst []byte) ([]byte, error)   { return dst, nil }
func (*Disconnect) body(dst []byte) ([]byte, error) { return dst, nil }

func (p *Subscribe) body(dst []byte) ([]byte, error) {
	dst, err := appendID(dst, p.ID)
	if err == nil && len(p.Topics) == 0 {
		err = fmt.Errorf("no topic filter [MQTT-3.8.3-3]")
	}
	for _, t := range p.Topics {
		if err != nil {
			return nil, err
		}
		if t.QoS > 2 {
			return nil, fmt.Errorf("QoS %d for %q [MQTT-3-8.3-4]", t.QoS, t.Filter)
		}
		dst, err = appendText(dst, t.Filter)
		dst = append(dst, t.QoS)
	}
	return dst, err
}

func (p *Suback) body(dst []byte) ([]byte, error) {
	dst, err := appendID(dst, p.ID)
	return append(dst, p.Codes...), err
}

func (p *Unsubscribe) body(dst []byte) ([]byte, error) {
	dst, err := appendID(dst, p.ID)
	if err == nil && len(p.Filters) == 0 {
		err = fmt.Errorf("no topic filter [MQTT-3.10.3-2]")
	}
	for _, f := range p.Filters {
		if err != nil {
			return nil, err
		}
		dst, err = appendText(dst, f)
	}
	return dst, err
}

func appendID(dst []byte, id uint16) ([]byte, error) {
	if id == 0 {
		return nil, fmt.Errorf("the packet identifier is 0 [MQTT-2.3.1-1]")
	}
	return binary.BigEndian.AppendUint16(dst, id), nil
}
