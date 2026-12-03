package cli_test

import (
	"bytes"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/term"
	"github.com/ruanpato/computer-science-studies/distributed-systems/replicated-store/internal/cli"
)

func run(text string) (status int, stdout, stderr string) {
	var out, err bytes.Buffer
	status = cli.App.Main(strings.Fields(text), term.Env{Stdout: &out, Stderr: &err, Getenv: func(string) string { return "" }})
	return status, out.String(), err.String()
}

// A mistake in the command line ends with status 2, and the message says what is wrong.
func TestMistakes(t *testing.T) {
	for _, c := range []struct{ args, want string }{
		{"dance", "there is no command"},
		{"run --speed 3", "not defined"},
		{"run --store cloud", "there are quorum, sync and async"},
		{"run --n 0", "from 1 to 9 replicas"},
		{"run --r 4", "from 1 to the number of replicas, 3"},
		{"run --w 0", "from 1 to the number of replicas, 3"},
		{"run --store sync --r 1", "--r is for --store quorum"},
		{"run --store async --clocks", "--clocks is for --store quorum"},
		{"run --anywhere", "--anywhere is for --store sync and async"},
		{"run --skew 5", "goes with --clocks"},
		{"run --loss 1", "from 0 to 0.9"},
		{"run --delay 5-2", "as in 5-20"},
		{"run --delay 5000", "up to 1000 ticks"},
		{"run --clients 9", "1 to 8 clients"},
		{"run --keys 4", "1 to 3 keys"},
		{"run --until 0", "1 to 5000 ticks"},
		{"run --crashes -1", "up to 100 crashes"},
		{"run --splits 101", "up to 100 crashes"},
		{"run write:alice:x=soup", "it needs a time"},
		{"run write:alice:x@5", "a write is like"},
		{"run write:alice:=soup@5", "a write is like"},
		{"run read:alice:x=soup@5", "a read is like"},
		{"run dance:alice@5", "there is no event"},
		{"run crash:r1@5", "no client does anything"},
		{"run read:alice:x@5 crash:r4@6", "there is no process"},
		{"run read:alice:x@20000", "up to 10000 ticks"},
		{"run read:auditor:x@5", "only comes at the end"},
		{"run --crashes 2 read:alice:x@5", "--crashes is for a run without events"},
		{"sweep --runs 0", "from 1 to 10000 runs"},
		{"sweep --r 2", "not defined"},
		{"sweep extra", "1 arguments"},
		{"compare --runs 0", "from 1 to 10000 runs"},
		{"compare extra", "1 arguments"},
		{"compare --n 10", "from 1 to 9 replicas"},
		{"check", "0 arguments"},
		{"check soup", "an operation is like"},
	} {
		if status, _, stderr := run(c.args); status != term.Error || !strings.Contains(stderr, c.want) {
			t.Errorf("%s: status %d, %q; want %q", c.args, status, stderr, c.want)
		}
	}
}

// Every command has help, and the help of the program lists it.
func TestHelp(t *testing.T) {
	_, usage, _ := run("help")
	for _, name := range []string{"run", "sweep", "compare", "check", "demo"} {
		if status, out, _ := run(name + " --help"); status != term.OK || !strings.HasPrefix(out, "replicas "+name) {
			t.Errorf("%s --help: status %d, %q", name, status, out)
		}
		if !strings.Contains(usage, "\n  "+name+" ") {
			t.Errorf("help does not list %s", name)
		}
	}
}

// Scripts whose outcome is known: what each client gets, and which promise breaks.
func TestScripts(t *testing.T) {
	const ok, no = term.OK, term.No
	for _, c := range []struct {
		why, args string
		status    int
		want      []string
	}{
		{"with R + W > N a read gives the latest write that had an answer, also when a replica is down",
			"run write:alice:x=tea@10 crash:r1@35 write:alice:x=soup@50 restart:r1@80 crash:r3@85 read:bob:x@100", ok, []string{"bob reads x: soup"}},
		{"with R = W = 1 it may be one that has missed everything",
			"run --r 1 --w 1 split:alice,r1/bob,r2,r3@5 write:alice:x=soup@10 read:bob:x@40", no, []string{"bob read x: nothing (40 to 50), after alice wrote x=soup"}},
		{"with R = W = 1 a new version may be lower than an old one, and the write is gone",
			"run --r 1 --w 1 split:alice,r1/bob,r2,r3@5 write:alice:x=tea@10 write:alice:x=soup@50 write:bob:x=stew@100", no, []string{"a write is lost", "auditor read x: soup", "after bob wrote x=stew"}},
		{"a read that meets nobody gives up, and that is no mistake",
			"run split:alice/r1,r2,r3@5 read:alice:x@10", ok, []string{"0 of 1 reads", "gave up"}},
		{"a write that never reached anybody certainly did nothing",
			"run split:alice/r1,r2,r3@5 write:alice:x=soup@10", ok, []string{"0 of 1 writes", "gave up", "auditor reads x: nothing"}},
		{"a client that crashes does not know, and the write may be there",
			"run write:alice:x=soup@10 crash:alice@22 read:bob:x@50", ok, []string{"no answer", "bob reads x: soup"}},
		{"the wrong primary sends a client to the right one, and the new primary has the writes of the old one",
			"run --store async write:alice:x=tea@100 crash:r3@150 read:bob:x@400 write:bob:x=soup@500 restart:r3@600 read:alice:x@900", ok, []string{"bob reads x: tea", "alice reads x: soup"}},
		{"a replica that is not the primary sends a client away, also when it was the primary before",
			"run --store async --log crash:r3@50 read:bob:x@300 write:bob:x=tea@350 restart:r3@400 write:bob:x=soup@600 read:alice:x@700", ok,
			[]string{"r2 receives READ x from bob", "r2 sends ELSEWHERE to bob", "r3 receives WRITE x=soup from bob", "2 of 2 writes", "alice reads x: soup"}},
		{"a synchronous primary that crashes before it answers goes on afterwards, and does not write twice",
			"run --store sync --log write:alice:x=tea@100 crash:r3@107 restart:r3@112 read:bob:x@300", ok, []string{"1 of 1 writes", "bob has read x: tea", "r3 sends VALUE x=tea v1 to bob"}},
		{"a replica that comes back gives the new primary what it alone has",
			"run --store async crash:r1@50 crash:r3@50 read:bob:x@300 write:bob:x=tea@350 crash:r2@357 restart:r3@400 restart:r2@500 read:bob:x@700", ok, []string{"1 of 1 writes", "bob reads x: tea"}},
		{"and the primary passes it on to the others",
			"run --store async crash:r1@50 crash:r3@50 read:bob:x@300 write:bob:x=tea@350 crash:r2@357 restart:r3@400 restart:r1@410 restart:r2@500 crash:r2@600 crash:r3@600 read:bob:x@900", ok, []string{"1 of 1 writes", "bob reads x: tea"}},
		{"a primary that comes back passes on what it could not pass on before",
			"run --store async split:alice,r3/bob,r1,r2@50 write:alice:x=soup@60 crash:r3@80 heal@90 restart:r3@100 crash:r3@200 read:bob:x@500", ok, []string{"1 of 1 writes", "bob reads x: soup"}},
		{"a synchronous primary waits until the last backup is back",
			"run --store sync crash:r1@90 write:alice:x=tea@100 restart:r1@140 read:bob:x@200", ok, []string{"1 of 1 writes", "bob reads x: tea"}},
		{"and a backup that has the write before this one does not count",
			"run --store sync write:alice:x=tea@100 write:bob:x=soup@110 crash:r1@117 crash:r2@117", ok, []string{"alice x = tea 100 120", "bob x = soup 110 no answer", "1 of 2 writes"}},
		{"after a write without an answer a client tries another replica, and stays with the one that answers",
			"run --store async crash:r3@50 write:alice:x=tea@200 write:alice:x=soup@900 write:alice:x=stew@1000", ok, []string{"alice x = tea 200 no answer", "alice x = soup 900 920", "alice x = stew 1000 1010"}},
		{"a client that may read anywhere tries another replica when one is silent, and stays with the one that answers",
			"run --store async --anywhere crash:r1@10 read:alice:x@50 crash:r3@80 read:alice:x@100", ok, []string{"alice reads x: nothing 50 75", "alice reads x: nothing 100 110"}},
		{"the disks survive a crash of everybody",
			"run write:alice:x=tea@10 crash:r1@50 crash:r2@50 crash:r3@50 restart:r1@60 restart:r2@60 restart:r3@60 read:bob:x@80", ok, []string{"bob reads x: tea"}},
		{"and without disks nothing does",
			"run --forgetful write:alice:x=tea@10 crash:r1@50 crash:r2@50 crash:r3@50 restart:r1@60 restart:r2@60 restart:r3@60 read:bob:x@80", no, []string{"bob read x: nothing", "a write is lost"}},
		{"a repair brings the new value to a replica that has missed it",
			"run --repair --log crash:r3@5 write:alice:x=tea@10 restart:r3@50 read:bob:x@60", ok, []string{"bob sends PUT x=tea v1 to r3"}},
		{"also when no other answer comes",
			"run --repair --log crash:r1@5 write:alice:x=tea@10 restart:r1@50 crash:r3@55 read:bob:x@60", ok, []string{"bob sends PUT x=tea v1 to r1"}},
	} {
		status, out, stderr := run(c.args)
		for _, want := range c.want {
			if status != c.status || !strings.Contains(term.Squeeze(out), want) {
				t.Errorf("%s: status %d, no %q in\n%s%s", c.why, status, want, out, stderr)
			}
		}
	}
}

// The status of sweep says whether R + W > N kept its promise. It does not with clocks that disagree.
func TestSweep(t *testing.T) {
	if status, out, _ := run("sweep --runs 20 --n 2 --until 1000"); status != term.OK || strings.Count(out, " yes ") != 3 {
		t.Errorf("status %d\n%s", status, out)
	}
	if status, out, _ := run("sweep --runs 20 --clocks --skew 60"); status != term.No || !strings.Contains(out, "✘ where R + W > 3") {
		t.Errorf("status %d\n%s", status, out)
	}
}

// A run that is too long to print shows only what is wrong.
func TestARandomRun(t *testing.T) {
	status, out, _ := run("run --r 1 --w 1")
	if status != term.No || !strings.Contains(out, "gave an old value") || strings.Count(out, "\n") > 40 {
		t.Errorf("status %d\n%s", status, out)
	}
	if status, out, _ := run("run --n 1 --r 1 --w 1 --clients 1 --keys 1 --crashes 0 --splits 0 --until 300"); status != term.OK || !strings.Contains(out, "✔ linearizable") {
		t.Errorf("status %d\n%s", status, out)
	}
}

// The whole tour plays to the end, and it is the same tour every time.
func TestDemo(t *testing.T) {
	status, out, stderr := run("demo")
	if status != term.OK || !strings.Contains(out, "all 11 scenes showed what they describe") {
		t.Errorf("status %d, %s\n%s", status, stderr, out)
	}
	if _, again, _ := run("demo"); again != out {
		t.Error("the second tour is another one")
	}
}
