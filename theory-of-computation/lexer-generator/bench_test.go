package lexgen

import (
	"os"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/internal/handwritten"
	"github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/tatu"
)

// The benchmarks scan the same Tatu input, examples/fibonacci.tatu two hundred times over, with four
// lexers: the table run by this package, the generated package tatu, the lexer written by hand, and
// the reference tokenizer of the property tests, built on Go's regexp package. The first three call
// Next until EOF without keeping the tokens, so that they measure the scanning and not the growth of a
// slice. Run them with
//
//	go test -run '^$' -bench . -benchmem

func benchInput(b *testing.B) string {
	b.Helper()
	data, err := os.ReadFile("examples/fibonacci.tatu")
	if err != nil {
		b.Fatal(err)
	}
	return strings.Repeat(string(data), 200)
}

func BenchmarkTatu(b *testing.B) {
	src := benchInput(b)
	l := compileFile(b, "examples/tatu.lex")
	want := len(tatuTokens(src))
	check := func(b *testing.B, n int) {
		if n != want {
			b.Fatalf("%d tokens, want %d", n, want)
		}
	}
	b.Run("table", func(b *testing.B) {
		b.SetBytes(int64(len(src)))
		for b.Loop() {
			s, n := l.Scanner(src), 0
			for tok, _ := s.Next(); tok.Rule != EOF; tok, _ = s.Next() {
				n++
			}
			check(b, n)
		}
	})
	b.Run("generated", func(b *testing.B) {
		b.SetBytes(int64(len(src)))
		for b.Loop() {
			s, n := tatu.NewScanner(src), 0
			for tok, _ := s.Next(); tok.Kind != tatu.EOF; tok, _ = s.Next() {
				n++
			}
			check(b, n)
		}
	})
	b.Run("handwritten", func(b *testing.B) {
		b.SetBytes(int64(len(src)))
		for b.Loop() {
			s, n := handwritten.NewScanner(src), 0
			for tok, _ := s.Next(); tok.Kind != tatu.EOF; tok, _ = s.Next() {
				n++
			}
			check(b, n)
		}
	})
	b.Run("regexp", func(b *testing.B) {
		ref := newReference(l.Spec)
		b.SetBytes(int64(len(src)))
		for b.Loop() {
			ref.tokenize(src)
		}
	})
}

func tatuTokens(src string) []tatu.Token {
	tokens, _ := tatu.Tokenize(src)
	return tokens[:len(tokens)-1]
}

func BenchmarkCompileTatu(b *testing.B) {
	data, err := os.ReadFile("examples/tatu.lex")
	if err != nil {
		b.Fatal(err)
	}
	for b.Loop() {
		spec, _ := ParseSpec(string(data))
		if _, err := Compile(spec); err != nil {
			b.Fatal(err)
		}
	}
}
