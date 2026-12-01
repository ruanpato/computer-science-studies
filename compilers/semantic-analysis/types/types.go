// Package types holds the types of Tatu: int, bool and void, the signatures of functions, and the error
// type that keeps one mistake from causing others.
package types

import "strings"

// Type is the type of a value or of a variable.
type Type int

const (
	// Error is the type of an expression whose mistake was already reported. It matches every type, so
	// that an undeclared name gives one error and not one more for each operator above it.
	Error Type = iota
	Int        // a signed integer of 32 bits, in two's complement, whose operations wrap around
	Bool       // true or false
	Void       // no value: the result of a function that returns nothing
)

func (t Type) String() string {
	switch t {
	case Int:
		return "int"
	case Bool:
		return "bool"
	case Void:
		return "void"
	}
	return "?"
}

// Keyword returns the type that a type keyword names: int, bool or void.
func Keyword(word string) (Type, bool) {
	switch word {
	case "int":
		return Int, true
	case "bool":
		return Bool, true
	case "void":
		return Void, true
	}
	return Error, false
}

// Matches reports whether a value of type got may stand where a value of type want is expected: the
// same type, or the error type on either side.
func Matches(want, got Type) bool { return want == got || want == Error || got == Error }

// Signature is the type of a function: its result and the types of its parameters. A variadic signature,
// as print has, takes one or more arguments, each of the type of its only parameter.
type Signature struct {
	Result   Type
	Params   []Type
	Variadic bool
}

// String writes a signature as its result followed by its parameters: int(int, bool), or void(int, ...)
// for print.
func (s *Signature) String() string {
	params := make([]string, len(s.Params))
	for i, p := range s.Params {
		params[i] = p.String()
	}
	if s.Variadic {
		params = append(params, "...")
	}
	return s.Result.String() + "(" + strings.Join(params, ", ") + ")"
}
