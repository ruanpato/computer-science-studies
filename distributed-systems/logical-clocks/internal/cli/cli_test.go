package cli_test

import (
	"bytes"
	"errors"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/internal/cli"
	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/term"
)

func run(args ...string) (status int, stdout, stderr string, files map[string]string) {
	var out, err bytes.Buffer
	files = map[string]string{}
	status = cli.App.Main(args, term.Env{Stdout: &out, Stderr: &err, Getenv: func(string) string { return "" },
		WriteFile: func(name string, data []byte) error { files[name] = string(data); return nil }})
	return status, out.String(), err.String(), files
}

// A mistake in the command line ends with status 2, and the message says what is wrong.
func TestMistakes(t *testing.T) {
	for _, c := range []struct{ args, want string }{
		{"dance", "there is no command"},
		{"timeline --speed 3", "not defined"},
		{"timeline --processes 0", "from 1 to 8 processes"},
		{"timeline --processes 9", "from 1 to 8 processes"},
		{"timeline --until 0", "from 1 to 10000 ticks"},
		{"timeline --crashes -1", "crashes"},
		{"timeline --loss 2", "between 0 and 1"},
		{"timeline --delay 5-2", "as in 5-20"},
		{"timeline --delay 0", "as in 5-20"},
		{"timeline nap", "it needs a time"},
		{"timeline nap@3", "there is no event"},
		{"timeline do:otter@3", "3 parts"},
		{"timeline do:otter:@3", "none is empty"},
		{"timeline do:otter:naps@soon", "not a time"},
		{"timeline do:otter:naps@-1", "not a time"},
		{"timeline do:otter:naps@3+4", "not a time"},
		{"timeline send:otter:wombat:soup@3+0", "not a delay"},
		{"timeline send:otter:otter:soup@3", "does not write to itself"},
		{"timeline split:a,b/a@3", "in one group"},
		{"timeline split:a,/b@3", "no group is empty"},
		{"timeline do:otter:naps@1 do:oliver:naps@2", "another first letter"},
		{"relations --why o1", "labels of two events"},
		{"relations --why o1,x9", "labels of two events"},
		{"election --algorithm loud", "bully and ring"},
		{"election --processes 0", "from 1 to 20"},
		{"election --limit 0", "from 1 to 10000"},
		{"election --heartbeat 0", "from 1 to 10000"},
		{"election --until 200000", "up to 100000 ticks"},
		{"election crash:6@5", "there is no process"},
		{"election crash:0@5", "there is no process"},
		{"election crash:otter@5", "there is no process"},
		{"election crash", "it needs a time"},
		{"storm --runs 0", "one of each"},
		{"storm --limits x", "not a limit"},
		{"storm --limits 0", "from 1 to 10000"},
		{"storm extra", "1 arguments"},
		{"messages --processes 2", "from 3 to 200"},
		{"messages extra", "1 arguments"},
	} {
		if status, _, stderr, _ := run(strings.Fields(c.args)...); status != term.Error || !strings.Contains(stderr, c.want) {
			t.Errorf("%s: status %d, %q; want %q", c.args, status, stderr, c.want)
		}
	}
}

// Every command has help, and the help of the program lists it.
func TestHelp(t *testing.T) {
	status, usage, _, _ := run("help")
	if status != term.OK {
		t.Errorf("status %d", status)
	}
	if status, out, _, _ := run(); status != term.Error || out != usage {
		t.Errorf("without a command: status %d", status)
	}
	for _, name := range []string{"timeline", "order", "relations", "diagram", "election", "storm", "messages", "demo"} {
		if status, out, _, _ := run(name, "--help"); status != term.OK || !strings.HasPrefix(out, "clocks "+name) {
			t.Errorf("%s --help: status %d, %q", name, status, out)
		}
		if !strings.Contains(usage, "\n  "+name+" ") {
			t.Errorf("help does not list %s", name)
		}
	}
}

// The random runs of every size work, also with crashes and lost messages, and their clocks are right.
func TestRandomRuns(t *testing.T) {
	for _, args := range []string{"--processes 1", "--processes 8 --until 300 --crashes 10 --loss 0.2", "--until 1", "--seed 9 --delay 1", "--until 5000"} {
		for _, command := range []string{"timeline", "order", "relations", "diagram"} {
			if status, out, stderr, _ := run(append([]string{command}, strings.Fields(args)...)...); status != term.OK || strings.Contains(out, "✘") {
				t.Errorf("%s %s: status %d, %s", command, args, status, stderr)
			}
		}
	}
}

// Events of a process that is down do not happen, and one that it sent before its crash arrives.
func TestAScriptWithACrash(t *testing.T) {
	_, out, _, _ := run("timeline", "send:otter:wombat:soup@1+9", "crash:otter@3", "do:otter:naps@4", "send:otter:wombat:more@5", "restart:otter@12", "do:otter:hums@13", "send:wombat:otter:thanks@20")
	if !strings.Contains(out, "wombat receives soup") || strings.Contains(out, "naps") || strings.Contains(out, "more") || !strings.Contains(out, "otter receives thanks") {
		t.Error(out)
	}
	if !strings.Contains(term.Squeeze(out), "13 ● │ otter hums o3 3 [3 0]") {
		t.Errorf("the clock of the otter should have survived:\n%s", out)
	}
}

// --why gives the path in either direction, and says when there is none.
func TestWhy(t *testing.T) {
	script := []string{"send:otter:wombat:soup@1+2", "do:tapir:hums@2", "do:wombat:naps@5"}
	for _, c := range []struct{ why, want string }{
		{"o1,w2", "o1 happened before w2"}, {"w2,o1", "o1 happened before w2"}, {"o1,t1", "They are concurrent. t1 knows of 0 events of otter, and o1 is number 1"}, {"o1,o1", "the same event"},
	} {
		if status, out, _, _ := run(append([]string{"relations", "--why", c.why}, script...)...); status != term.OK || !strings.Contains(out, c.want) {
			t.Errorf("%s: status %d, %s", c.why, status, out)
		}
	}
}

// The status of an election is 1 when somebody took the lead who should not have, or when they do not agree in the end.
func TestTheStatusOfAnElection(t *testing.T) {
	for _, c := range []struct {
		args string
		want int
	}{
		{"--processes 1", term.OK},
		{"--processes 2 --algorithm ring --delay 1 --limit 1 --heartbeat 1", term.OK},
		{"--algorithm ring crash:1@100 crash:3@105 crash:5@110 restart:1@300", term.OK},
		{"--processes 2 crash:p1@0 crash:p2@0", term.OK},
		{"--until 1", term.No},
		{"split:1,2/3,4,5@100", term.No},
	} {
		if status, out, stderr, _ := run(append([]string{"election"}, strings.Fields(c.args)...)...); status != c.want {
			t.Errorf("%s: status %d\n%s%s", c.args, status, out, stderr)
		}
	}
	if _, out, _, _ := run("election", "--all", "--processes", "2", "--from", "0"); !strings.Contains(out, "HEARTBEAT") {
		t.Error("--all shows no heartbeats")
	}
}

// The drawings are written where they are asked for, and a disk that is full is an error.
func TestDrawings(t *testing.T) {
	status, out, _, files := run("diagram", "--svg", "a.svg", "send:otter:wombat:soup@1+2", "crash:otter@5", "send:wombat:otter:a <sock>@6+2", "split:otter/wombat@9", "send:wombat:otter:gossip@10")
	svg := files["a.svg"]
	if status != term.OK || !strings.HasPrefix(svg, "<svg") || !strings.Contains(out, "a.svg") {
		t.Errorf("status %d, %s", status, out)
	}
	if strings.Count(svg, `class="message"`) != 1 || strings.Count(svg, `class="lost"`) != 2 || strings.Contains(svg, "<sock>") || !strings.Contains(svg, "&lt;sock&gt;") {
		t.Error(svg)
	}
	status, _, _, files = run("election", "crash:5@150", "--svg", "b.svg")
	if status != term.OK || strings.Count(files["b.svg"], ">leads<") != 1 {
		t.Errorf("status %d, %s", status, files["b.svg"])
	}
	var stderr bytes.Buffer
	status = cli.App.Main([]string{"diagram", "--svg", "c.svg"}, term.Env{Stdout: &bytes.Buffer{}, Stderr: &stderr,
		Getenv: func(string) string { return "" }, WriteFile: func(string, []byte) error { return errors.New("no room for soup") }})
	if status != term.Error || !strings.Contains(stderr.String(), "no room for soup") {
		t.Errorf("status %d, %s", status, stderr.String())
	}
}

// Colours are on when they are wanted, and --no-color and NO_COLOR turn them off.
func TestColours(t *testing.T) {
	for _, c := range []struct {
		args    []string
		noColor string
		want    bool
	}{{[]string{"timeline"}, "", true}, {[]string{"timeline", "--no-color"}, "", false}, {[]string{"timeline"}, "1", false}} {
		var out bytes.Buffer
		cli.App.Main(c.args, term.Env{Stdout: &out, Stderr: &out, Color: true, Getenv: func(string) string { return c.noColor }})
		if strings.Contains(out.String(), "\x1b[") != c.want {
			t.Errorf("%v with NO_COLOR=%q: %q", c.args, c.noColor, out.String())
		}
	}
}

// The whole tour plays to the end, and it is the same tour every time. A scene that does not show what it says ends it.
func TestDemo(t *testing.T) {
	status, out, stderr, _ := run("demo")
	if status != term.OK || !strings.Contains(out, "all 12 scenes showed what they describe") {
		t.Errorf("status %d, %s\n%s", status, stderr, out)
	}
	if _, again, _, _ := run("demo"); again != out {
		t.Error("the second tour is another one")
	}
	broken := *cli.App
	broken.Scenes = []term.Scene{{Title: "x", Args: []string{"help"}, Expect: []string{"a unicorn"}}}
	var buffer bytes.Buffer
	if status := broken.Main([]string{"demo"}, term.Env{Stdout: &buffer, Stderr: &buffer, Getenv: func(string) string { return "" }}); status != term.Error || !strings.Contains(buffer.String(), "a unicorn") {
		t.Errorf("status %d, %s", status, buffer.String())
	}
	broken.Scenes = []term.Scene{{Title: "x", Args: []string{"help"}, Status: term.No}}
	if status := broken.Main([]string{"demo"}, term.Env{Stdout: &buffer, Stderr: &buffer, Getenv: func(string) string { return "" }}); status != term.Error {
		t.Errorf("status %d", status)
	}
}
