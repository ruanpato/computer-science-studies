package cli

import (
	"bytes"
	"context"
	"fmt"
	"io"
	"os"
	"regexp"
	"strings"
	"sync"
	"testing"
	"time"
)

// pubsub up starts copies of its own program, and here that is the program of the tests: with this variable it
// is the command instead.
func TestMain(m *testing.M) {
	if os.Getenv("PUBSUB_CHILD") != "" {
		os.Exit(Main(context.Background(), os.Args[1:], Env{Stdin: os.Stdin, Stdout: os.Stdout, Stderr: os.Stderr, Getenv: os.Getenv}))
	}
	os.Exit(m.Run())
}

func run(t *testing.T, args ...string) (status int, stdout, stderr string) {
	t.Helper()
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	defer cancel()
	var out, err transcript
	status = Main(ctx, args, Env{Stdin: strings.NewReader(""), Stdout: &out, Stderr: &err, Getenv: func(string) string { return "" }})
	return status, out.String(), err.String()
}

// A mistake in the command line ends with status 2, and the message says what is wrong.
func TestMistakes(t *testing.T) {
	for _, c := range []struct {
		args, want string
	}{
		{"brokr", "there is no command"},
		{"sub", "Give a filter"},
		{"sub spa/#/x", "4.7.1-2"},
		{"sub --qos 2 spa/#", "use 0 or 1"},
		{"sub --count many spa/#", "invalid value"},
		{"pub spa/x", "got 1 arguments"},
		{"pub spa/+ hello", "has a wildcard"},
		{"match a+ a", "4.7.1-3"},
		{"match a", "at least one topic"},
		{"sensors --every 1s,regret=2s", "no sensor measures"},
		{"sensors --every soon", "not a time between readings"},
		{"sensors --n 0", "--n has to be"},
		{"sensors ten", `"ten" is not a flag`},
		{"edge --window 1ms", "--window has to be"},
		{"broker --window 0", "--window from 1"},
		{"broker --addr nowhere:x", "--addr"},
		{"watch --every 1ms", "--every has to be"},
		{"bench --pairs 1,x", "not a number of pairs"},
		{"bench --size 1", "--size from 16"},
		{"pub --broker 127.0.0.1:1 spa/x hello", "no broker at 127.0.0.1:1"},
	} {
		status, _, stderr := run(t, strings.Fields(c.args)...)
		if status != ExitError || !strings.Contains(stderr, c.want) {
			t.Errorf("%s: status %d, %q; want %q", c.args, status, stderr, c.want)
		}
	}
}

// Every command has help, and so has the program.
func TestHelp(t *testing.T) {
	if status, out, _ := run(t, "help"); status != ExitOK || !strings.Contains(out, "pubsub COMMAND") {
		t.Errorf("status %d, %q", status, out)
	}
	for _, name := range []string{"up", "broker", "sensors", "edge", "watch", "sub", "pub", "match", "bench", "demo"} {
		if status, out, _ := run(t, name, "--help"); status != ExitOK || !strings.HasPrefix(out, "pubsub "+name) {
			t.Errorf("%s --help: status %d, %q", name, status, out)
		}
		if !strings.Contains(usage, "\n  "+name) {
			t.Errorf("help does not list %s", name)
		}
	}
}

// The status of match says whether every topic matches.
func TestMatch(t *testing.T) {
	if status, out, _ := run(t, "match", "spa/+", "spa/pool", "spa/bar"); status != ExitOK || strings.Count(out, "✔") != 2 {
		t.Errorf("status %d, %q", status, out)
	}
	if status, out, _ := run(t, "match", "spa/+", "spa/pool", "spa/pool/depth"); status != ExitNo || strings.Count(out, "✘") != 1 {
		t.Errorf("status %d, %q", status, out)
	}
}

// Colours are on when they are wanted, and --no-color and NO_COLOR turn them off.
func TestColours(t *testing.T) {
	for _, c := range []struct {
		args    []string
		noColor string
		want    bool
	}{
		{[]string{"match", "a", "a"}, "", true},
		{[]string{"match", "--no-color", "a", "a"}, "", false},
		{[]string{"match", "a", "a"}, "1", false},
	} {
		var out bytes.Buffer
		Main(context.Background(), c.args, Env{Stdout: &out, Stderr: &out, Color: true, Getenv: func(string) string { return c.noColor }})
		if strings.Contains(out.String(), "\x1b[") != c.want {
			t.Errorf("%v with NO_COLOR=%q: %q", c.args, c.noColor, out.String())
		}
	}
}

// Rates are given for every kind of sensor and for some of them.
func TestRates(t *testing.T) {
	every, err := rates("250ms,noise=2s")
	if err != nil || every("noise") != 2*time.Second || every("humidity") != 250*time.Millisecond {
		t.Errorf("%v", err)
	}
	if every, err = rates("noise=2s"); err != nil || every("guests") != time.Second {
		t.Errorf("%v", err)
	}
}

// End to end: a broker, a subscriber, sensors and an edge node as commands. The subscriber stops after the
// messages that it waits for, and the broker when its input ends.
func TestCommands(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	defer cancel()
	stdin, stop := io.Pipe()
	var out transcript
	env := Env{Stdin: stdin, Stdout: &out, Stderr: &out, Getenv: func(string) string { return "" }}
	var wg sync.WaitGroup
	wg.Go(func() {
		if status := Main(ctx, []string{"broker", "--addr", "127.0.0.1:0", "--trace", "--until-stdin-ends"}, env); status != ExitOK {
			t.Errorf("the broker ended with %d", status)
		}
	})
	defer wg.Wait()
	defer stop.Close()
	until := func(what string, ok func(text string) bool) {
		t.Helper()
		for !ok(out.String()) {
			select {
			case <-time.After(time.Millisecond):
			case <-ctx.Done():
				t.Fatalf("%s did not happen:\n%s", what, out.String())
			}
		}
	}
	until("the start", func(s string) bool { return strings.Contains(s, "\n") })
	addr := regexp.MustCompile(`127\.0\.0\.1:\d+`).FindString(out.String())

	var heard transcript
	wg.Go(func() {
		Main(ctx, []string{"sub", "--broker", addr, "--count", "3", "spa/note", "spa/summary/#"},
			Env{Stdin: stdin, Stdout: &heard, Stderr: &heard, Getenv: env.Getenv})
	})
	wg.Go(func() {
		Main(ctx, []string{"edge", "--broker", addr, "--window", "50ms", "--grace", "0s"},
			Env{Stdin: stdin, Stdout: io.Discard, Stderr: io.Discard, Getenv: env.Getenv})
	})
	until("the subscriptions", func(s string) bool { return strings.Count(s, "SUBACK") == 2 })
	if status, _, stderr := run(t, "pub", "--broker", addr, "--retain", "spa/note", "closed for a nap"); status != ExitOK {
		t.Fatal(stderr)
	}
	if status, stdout, _ := run(t, "sensors", "--broker", addr, "--n", "2", "--every", "5ms", "--count", "5"); status != ExitOK || !strings.Contains(stdout, "2 sensors publish") {
		t.Fatalf("status %d, %q", status, stdout)
	}
	for strings.Count(heard.String(), "\n") < 3 {
		select {
		case <-time.After(time.Millisecond):
		case <-ctx.Done():
			t.Fatalf("the subscriber heard only %q", heard.String())
		}
	}
	if text := heard.String(); !strings.Contains(text, "spa/note [q1] closed for a nap") || !strings.Contains(text, `"room":"hot-tub"`) {
		t.Errorf("the subscriber heard %q", text)
	}
	status, stdout, _ := run(t, "sub", "--broker", addr, "--count", "1", "spa/note")
	if status != ExitOK || !strings.Contains(stdout, "[q1 retained] closed for a nap") {
		t.Errorf("a late subscriber: status %d, %q", status, stdout)
	}
	cancel()
}

// The dashboard shows what it was told, and counts the readings that were jumped over but not the duplicates.
func TestBoard(t *testing.T) {
	now := time.Date(2026, time.March, 14, 15, 0, 0, 0, time.UTC)
	b := newBoard(now)
	for i, seq := range []int{1, 2, 2, 5} {
		at := now.Add(time.Duration(seq) * time.Second)
		b.add(now.Add(time.Duration(i)*time.Second), "spa/readings/hot-tub/noise/otto",
			fmt.Appendf(nil, `{"sensor":"otto","seq":%d,"value":%d,"unit":"dB","at":%q}`, seq, 30+seq, at.Format(time.RFC3339)))
	}
	b.add(now, "spa/readings/hot-tub/noise/otto", []byte("static"))
	b.add(now, "spa/status/otto", []byte("online"))
	b.add(now, "$SYS/broker/clients/connected", []byte("7"))
	text := squeeze(b.render(false, "here", now.Add(4*time.Second)))
	for _, want := range []string{"clients 7,", "● otto hot-tub noise 35 dB 1.0 s ▁▂█ 2", "1.5 messages/s"} {
		if !strings.Contains(text, want) {
			t.Errorf("%q is not in %q", want, text)
		}
	}
	if empty := newBoard(now).render(false, "here", now); !strings.Contains(empty, "clients ?") {
		t.Errorf("without a message: %q", empty)
	}
}

// The benchmark gives a row for each QoS and number of pairs.
func TestBench(t *testing.T) {
	status, out, stderr := run(t, "bench", "--pairs", "1,4", "--messages", "400", "--rate", "400", "--time", "50ms")
	if status != ExitOK || strings.Count(out, " ms") != 12 {
		t.Errorf("status %d, %q, %q", status, out, stderr)
	}
}

// The whole tour plays to the end, with its processes.
func TestDemo(t *testing.T) {
	status, out, stderr := run(t, "demo")
	if status != ExitOK || !strings.Contains(out, "all 10 scenes showed what they describe") {
		t.Errorf("status %d, %s\n%s", status, stderr, out)
	}
}
