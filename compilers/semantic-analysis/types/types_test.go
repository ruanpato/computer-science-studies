package types

import "testing"

// The keywords, the signatures as the tables write them, and the error type that matches anything.
func TestTypes(t *testing.T) {
	for word, want := range map[string]Type{"int": Int, "bool": Bool, "void": Void} {
		if got, ok := Keyword(word); !ok || got != want || got.String() != word {
			t.Errorf("%s: %v", word, got)
		}
	}
	if _, ok := Keyword("float"); ok {
		t.Error("float is a type")
	}
	sigs := map[string]*Signature{
		"int(int, bool)": {Result: Int, Params: []Type{Int, Bool}},
		"void()":         {Result: Void},
		"void(int, ...)": {Result: Void, Params: []Type{Int}, Variadic: true},
	}
	for want, s := range sigs {
		if s.String() != want {
			t.Errorf("%s written %s", want, s)
		}
	}
	if !Matches(Int, Int) || Matches(Int, Bool) || !Matches(Bool, Error) || !Matches(Error, Void) || Error.String() != "?" {
		t.Error("Matches")
	}
}
