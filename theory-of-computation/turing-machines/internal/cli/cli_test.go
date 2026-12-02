package cli

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func env(out *bytes.Buffer) Env {
	return Env{Stdout: out, Stderr: out, Getenv: func(string) string { return "" }, Sleep: func(time.Duration) {}}
}

func run(t *testing.T, args ...string) (string, int) {
	t.Helper()
	var out bytes.Buffer
	status := Main(args, env(&out))
	return out.String(), status
}

// The tour plays from start to end, and each step prints what it describes.
func TestDemo(t *testing.T) {
	out, status := run(t, "demo")
	if status != ExitOK {
		t.Fatalf("demo failed:\n%s", out)
	}
	if strings.Contains(out, "\x1b[") {
		t.Error("control codes in an output that is not a terminal")
	}
}

// Colours are on when they are wanted, and --no-color and NO_COLOR turn them off.
func TestColours(t *testing.T) {
	const add = "../../examples/unary-addition.tm"
	for _, c := range []struct {
		args     []string
		noColor  string
		coloured bool
	}{
		{[]string{"run", "--trace", add, "1+1"}, "", true},
		{[]string{"run", "--trace", "--no-color", add, "1+1"}, "", false},
		{[]string{"run", "--trace", add, "1+1"}, "1", false},
		{[]string{"demo", "--no-color"}, "", false},
	} {
		var out bytes.Buffer
		e := env(&out)
		e.Color, e.Getenv = true, func(string) string { return c.noColor }
		Main(c.args, e)
		if strings.Contains(out.String(), "\x1b[") != c.coloured {
			t.Errorf("%v with NO_COLOR=%q: %q", c.args, c.noColor, out.String())
		}
		if c.coloured {
			plain, _ := run(t, c.args...)
			if got := stripANSI(out.String()); got != plain {
				t.Errorf("the colours changed the text:\n%s\n%s", got, plain)
			}
		}
	}
}

// In a terminal, play goes up over the lines of the step before, one for the state and one per tape, and
// waits between the steps.
func TestPlay(t *testing.T) {
	var out bytes.Buffer
	e := env(&out)
	e.Terminal = true
	var slept time.Duration
	e.Sleep = func(d time.Duration) { slept += d }
	status := Main([]string{"play", "--delay", "10", "../../examples/copy-two-tapes.tm", "a"}, e)
	if status != ExitOK || strings.Count(out.String(), "\x1b[3A") != 6 || slept != 60*time.Millisecond {
		t.Errorf("status %d, slept %s:\n%q", status, slept, out.String())
	}
	long, _ := run(t, "play", "--limit", "60", "../../examples/coffee.tm", strings.Repeat(".", 50))
	for _, line := range strings.Split(long, "\n") {
		if strings.Contains(line, "[") && len([]rune(line)) > 2+2*window+1 {
			t.Errorf("the line is %d wide: %q", len([]rune(line)), line)
		}
	}
}

// What encode prints is a word that the universal machine accepts exactly when the machine accepts its own.
func TestEncodeIsAnInput(t *testing.T) {
	for word, want := range map[string]int{"1+1": ExitOK, "11": ExitNo} {
		code, status := run(t, "encode", "../../examples/unary-addition.tm", word)
		if status != ExitOK {
			t.Fatal(code)
		}
		if out, status := run(t, "run", "../../examples/universal.tm", strings.TrimSpace(code)); status != want {
			t.Errorf("%s: %s", word, out)
		}
	}
}

// Mistakes on the command line and in files say what to do next and exit with status 2.
func TestMistakes(t *testing.T) {
	const add, two = "../../examples/unary-addition.tm", "../../examples/copy-two-tapes.tm"
	bad := filepath.Join(t.TempDir(), "bad.tm")
	if err := os.WriteFile(bad, []byte("alphabet a\nstart q\naccept y\nq a -> q a UP\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	for _, c := range []struct {
		args []string
		want string
	}{
		{[]string{"frobnicate"}, `unknown command "frobnicate"`},
		{[]string{"run"}, "run needs a machine, a file whose name ends in .tm, as in: tm run examples/unary-addition.tm 11+1"},
		{[]string{"run", add}, "run needs a word ('' is the empty one)"},
		{[]string{"run", add, two, "1"}, "run takes fewer arguments"},
		{[]string{"info", add, "1"}, "info takes fewer arguments"},
		{[]string{"run", add, "1-1"}, "'-' is not in the alphabet of the machine: 1+"},
		{[]string{"encode", two}, "this one has 2"},
		{[]string{"diagonal", add}, "does not read words over 0 and 1"},
		{[]string{"run", "--limit", "soon", add, "1"}, `--limit takes a whole number from 0 up, not "soon"`},
		{[]string{"run", "--limit"}, "--limit needs a value"},
		{[]string{"run", "--loud", add}, "unknown option --loud"},
		{[]string{"info", "missing.tm"}, "cannot read missing.tm"},
		{[]string{"info", bad}, "bad.tm:4: error: \"UP\" is not a move: write L, R or S\n  q a -> q a UP\n"},
		{nil, "Usage: tm"},
	} {
		out, status := run(t, c.args...)
		if status != ExitError || !strings.Contains(out, c.want) {
			t.Errorf("%v: status %d, output:\n%s\nwant %q", c.args, status, out, c.want)
		}
	}
	if out, status := run(t, "help"); status != ExitOK || !strings.Contains(out, "Usage: tm") {
		t.Errorf("help: %d %s", status, out)
	}
}
