package cli

import (
	"bytes"
	"errors"
	"strings"
	"testing"
)

func run(args ...string) (status int, stdout, stderr string, files map[string]string) {
	var out, err bytes.Buffer
	files = map[string]string{}
	status = Main(args, Env{Stdout: &out, Stderr: &err, Getenv: func(string) string { return "" },
		WriteFile: func(name string, data []byte) error { files[name] = string(data); return nil }})
	return status, out.String(), err.String(), files
}

// A mistake in the command line ends with status 2, and the message says what is wrong.
func TestMistakes(t *testing.T) {
	for _, c := range []struct{ args, want string }{
		{"rings", "there is no command"},
		{"ring --bits 9", "too large to draw"},
		{"ring --nodes 65", "do not fit"},
		{"ring --nodes 0", "do not fit"},
		{"fingers x --bits 64", "from 1 to 63 bits"},
		{"ring extra", "1 arguments"},
		{"ring --copies 9", "successors"},
		{"fingers", "0 arguments"},
		{"fingers nobody-1", "there is no node"},
		{"lookup", "0 arguments"},
		{"lookup x --from nobody-1", "there is no node"},
		{"play", "0 arguments"},
		{"play dance", "there is no event"},
		{"play join:", "join needs a name"},
		{"play join:x@y", "is not a place"},
		{"play join:x@64", "does not fit"},
		{"play leave:nobody-1", "there is no node"},
		{"play --nodes 1 leave:otter-0 get:snack-1", "there is no node"},
		{"simulate --rounds 0", "a round at least"},
		{"simulate --nodes 50 --bits 3", "identifier is taken"},
		{"load --virtual 1,2,3,4", "three are the most"},
		{"load --virtual many", "is not a number"},
		{"load --bits 0", "from 1 to 63 bits"},
		{"load --keys 0", "keys"},
		{"hops --nodes 0", "is not a number from 1"},
		{"hops --lookups 0", "0 lookups"},
		{"hops --speed 3", "not defined"},
	} {
		if status, _, stderr, _ := run(strings.Fields(c.args)...); status != ExitError || !strings.Contains(stderr, c.want) {
			t.Errorf("%s: status %d, %q; want %q", c.args, status, stderr, c.want)
		}
	}
}

// Every command has help, and so has the program.
func TestHelp(t *testing.T) {
	if status, out, _, _ := run("help"); status != ExitOK || out != usage {
		t.Errorf("status %d, %q", status, out)
	}
	for _, name := range []string{"ring", "fingers", "lookup", "play", "simulate", "load", "hops", "demo"} {
		if status, out, _, _ := run(name, "--help"); status != ExitOK || !strings.HasPrefix(out, "chord "+name) {
			t.Errorf("%s --help: status %d, %q", name, status, out)
		}
		if !strings.Contains(usage, "\n  "+name) {
			t.Errorf("help does not list %s", name)
		}
	}
}

// The smallest and the fullest rings can be drawn, and every place has a node on the full one.
func TestRing(t *testing.T) {
	if status, out, stderr, _ := run("ring", "--nodes", "1", "--bits", "1"); status != ExitOK || strings.Count(out, "●") != 1 {
		t.Errorf("one node: status %d, %s%s", status, out, stderr)
	}
	if status, out, stderr, _ := run("ring", "--nodes", "16", "--bits", "4"); status != ExitOK || strings.Count(out, "●") != 16 || strings.Contains(out, "·") {
		t.Errorf("a full ring: status %d, %s%s", status, out, stderr)
	}
}

// A network that has not settled gives status 1, and the same events with a settle at the end give 0.
func TestPlay(t *testing.T) {
	if status, out, _, _ := run("play", "join:teapot@40"); status != ExitNo || !strings.Contains(out, "not settled yet") {
		t.Errorf("status %d, %s", status, out)
	}
	status, out, _, _ := run("play", "join:teapot@40", "get:snack-1@teapot", "fail:teapot", "leave:wombat-0", "round", "show", "settle", "check")
	if status != ExitOK || !strings.Contains(out, "✔ every node knows") || !strings.Contains(out, "the value came") {
		t.Errorf("status %d, %s", status, out)
	}
	if status, out, _, _ := run("play", "--copies", "1", "--keys", "0", "get:snack-1"); status != ExitOK || !strings.Contains(out, "snack-1 has no value") {
		t.Errorf("a key that is not there: status %d, %s", status, out)
	}
	// The last node goes and the next one starts again.
	if status, out, _, _ := run("play", "--nodes", "1", "leave:capybara-0", "join:teapot", "settle"); status != ExitOK || !strings.Contains(out, "teapot") {
		t.Errorf("an empty network: status %d, %s", status, out)
	}
}

// The charts are written where they are asked for, and a disk that is full is an error.
func TestCharts(t *testing.T) {
	status, out, _, files := run("load", "--nodes", "20", "--keys", "1000", "--svg", "a.svg")
	if status != ExitOK || !strings.HasPrefix(files["a.svg"], "<svg") || strings.Count(files["a.svg"], "<title>") != 60 || !strings.Contains(out, "a.svg") {
		t.Errorf("load: status %d, %s", status, out)
	}
	status, _, _, files = run("hops", "--nodes", "64,16", "--lookups", "100", "--svg", "b.svg")
	if status != ExitOK || strings.Count(files["b.svg"], `class="dot"`) != 4 {
		t.Errorf("hops: status %d", status)
	}
	var stderr bytes.Buffer
	status = Main([]string{"hops", "--nodes", "16", "--lookups", "10", "--svg", "c.svg"}, Env{Stdout: &bytes.Buffer{}, Stderr: &stderr,
		Getenv: func(string) string { return "" }, WriteFile: func(string, []byte) error { return errors.New("no room for snacks") }})
	if status != ExitError || !strings.Contains(stderr.String(), "no room for snacks") {
		t.Errorf("status %d, %s", status, stderr.String())
	}
}

// Colours are on when they are wanted, and --no-color and NO_COLOR turn them off.
func TestColours(t *testing.T) {
	for _, c := range []struct {
		args    []string
		noColor string
		want    bool
	}{{[]string{"ring"}, "", true}, {[]string{"ring", "--no-color"}, "", false}, {[]string{"ring"}, "1", false}} {
		var out bytes.Buffer
		Main(c.args, Env{Stdout: &out, Stderr: &out, Color: true, Getenv: func(string) string { return c.noColor }})
		if strings.Contains(out.String(), "\x1b[") != c.want {
			t.Errorf("%v with NO_COLOR=%q: %q", c.args, c.noColor, out.String())
		}
	}
}

// The whole tour plays to the end, and it is the same tour every time.
func TestDemo(t *testing.T) {
	status, out, stderr, _ := run("demo")
	if status != ExitOK || !strings.Contains(out, "all 9 scenes showed what they describe") {
		t.Errorf("status %d, %s\n%s", status, stderr, out)
	}
	if _, again, _, _ := run("demo"); again != out {
		t.Error("the second tour is another one")
	}
}
