package tatu_test

import (
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator/tatu"
)

var update = flag.Bool("update", false, "write the expected token streams again")

// stream writes one token per line, with its position, kind and text, and then the errors.
func stream(src string) string {
	tokens, errs := tatu.Tokenize(src)
	var b strings.Builder
	for _, t := range tokens {
		fmt.Fprintf(&b, "%-6s %-8s %q\n", t.Pos, t.Kind, t.Text)
	}
	for _, e := range errs {
		fmt.Fprintf(&b, "error  %s\n", e)
	}
	return b.String()
}

// Each Tatu program in testdata and in the examples is scanned by the generated lexer, and its token
// stream compared with the .tokens file next to it.
func TestGoldenTokenStreams(t *testing.T) {
	programs, _ := filepath.Glob("testdata/*.tatu")
	examples, _ := filepath.Glob("../examples/*.tatu")
	for _, name := range append(programs, examples...) {
		t.Run(filepath.Base(name), func(t *testing.T) {
			src, err := os.ReadFile(name)
			if err != nil {
				t.Fatal(err)
			}
			got := stream(string(src))
			golden := filepath.Join("testdata", strings.TrimSuffix(filepath.Base(name), ".tatu")+".tokens")
			if *update {
				if err := os.WriteFile(golden, []byte(got), 0o644); err != nil {
					t.Fatal(err)
				}
			}
			want, err := os.ReadFile(golden)
			if err != nil {
				t.Fatalf("%v; run go test ./tatu -update to write it", err)
			}
			if got != string(want) {
				t.Errorf("the tokens of %s differ from %s:\n%s", name, golden, got)
			}
		})
	}
}

// The scanner reports a lexical error, skips one character and goes on; at the end it keeps returning
// EOF.
func TestScannerGoesOnAfterAnError(t *testing.T) {
	s := tatu.NewScanner("a # b")
	var seen []string
	for range 6 {
		tok, err := s.Next()
		if err != nil {
			seen = append(seen, "error "+err.Error())
			continue
		}
		seen = append(seen, tok.Kind.String()+" "+tok.Text)
	}
	want := "IDENT a|error line 1, column 3: unexpected '#'|IDENT b|EOF |EOF |EOF "
	if got := strings.Join(seen, "|"); got != want {
		t.Errorf("got  %s\nwant %s", got, want)
	}
	if !tatu.SPACE.Skipped() || tatu.IDENT.Skipped() || tatu.EOF.String() != "EOF" {
		t.Error("kinds")
	}
}
