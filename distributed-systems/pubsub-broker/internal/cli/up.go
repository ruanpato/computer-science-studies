package cli

import (
	"bufio"
	"context"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"strings"
	"sync"
	"time"
)

// up starts the parts of the system as processes of this same program, and shows what they print with the
// name of each in front. Each child has a pipe as its input and stops when the pipe is closed, which also
// happens when this process dies: nothing is left running, on any system.
func (r *runner) up(args []string) (int, error) {
	f := r.flags("up", "", "start the broker, the sensors, the edge node and a subscriber, until Ctrl+C")
	addr := f.String("addr", "127.0.0.1:0", "`address` of the broker; port 0 lets the system choose")
	n := f.Int("sensors", 10, "number of sensors (`n`)")
	every := f.String("every", "1s", "`time` between readings, also by kind: 1s,noise=250ms")
	window := f.Duration("window", 5*time.Second, "length of a window of the edge node (`time`)")
	filter := f.String("filter", "spa/summary/#", "what the subscriber asks for (`filter`)")
	dashboard := f.Bool("dashboard", false, "show the dashboard instead of the lines of the processes")
	limit := f.Duration("for", 0, "stop after this `time`")
	if err := parseAll(f, args); err != nil {
		return ExitOK, err
	}
	if _, err := rates(*every); err != nil {
		return 0, err
	}
	ctx, cancel := r.limited(*limit, false)
	defer cancel()

	g := &group{r: r, quiet: *dashboard, ended: make(chan string, 10)}
	defer g.stop()
	first, err := g.start("broker", 35, "broker", "--addr", *addr)
	if err != nil {
		return 0, err
	}
	port := strings.TrimPrefix(first, listening)
	if port == first {
		return 0, fmt.Errorf("the broker did not start: %s", first)
	}
	if !*dashboard {
		if _, err := g.start("subscriber", 36, "sub", "--broker", port, *filter); err != nil {
			return 0, err
		}
	}
	if _, err := g.start("edge", 33, "edge", "--broker", port, "--window", window.String()); err != nil {
		return 0, err
	}
	if _, err := g.start("sensors", 32, "sensors", "--broker", port, "--n", fmt.Sprint(*n), "--every", *every); err != nil {
		return 0, err
	}
	if *dashboard {
		child := *r
		child.ctx = ctx
		return child.watch([]string{"--broker", port})
	}
	select {
	case <-ctx.Done():
		return ExitOK, nil
	case name := <-g.ended:
		return 0, fmt.Errorf("the %s process ended by itself", name)
	}
}

// group is the processes that up started, in order.
type group struct {
	r     *runner
	quiet bool
	all   []*process
	ended chan string
}

type process struct {
	cmd      *exec.Cmd
	stdin    io.Closer
	done     chan struct{}
	stopping bool
	mu       sync.Mutex
}

// start runs this program with other arguments. With the broker it waits for the first line, and gives it.
func (g *group) start(name string, colour int, args ...string) (string, error) {
	self, err := os.Executable()
	if err != nil {
		return "", err
	}
	cmd := exec.Command(self, append(args, "--"+stdinFlag)...)
	cmd.Env = append(os.Environ(), "PUBSUB_CHILD=1")
	stdin, err := cmd.StdinPipe()
	if err != nil {
		return "", err
	}
	out, err := cmd.StdoutPipe()
	if err != nil {
		return "", err
	}
	cmd.Stderr = cmd.Stdout
	if err := cmd.Start(); err != nil {
		return "", fmt.Errorf("cannot start the %s: %w", name, err)
	}
	p := &process{cmd: cmd, stdin: stdin, done: make(chan struct{})}
	g.all = append(g.all, p)
	first := make(chan string, 1)
	go func() {
		lines := bufio.NewScanner(out)
		for lines.Scan() {
			select {
			case first <- lines.Text():
			default:
			}
			if !g.quiet {
				fmt.Fprintf(g.r.Stdout, "%s %s\n", g.r.p.code(fmt.Sprint(colour), fmt.Sprintf("%-10s │", name)), lines.Text())
			}
		}
		close(first)
		cmd.Wait()
		close(p.done)
		p.mu.Lock()
		defer p.mu.Unlock()
		if !p.stopping {
			g.ended <- name
		}
	}()
	if name != "broker" {
		return "", nil
	}
	select {
	case line, ok := <-first:
		if !ok {
			return "", errors.New("the broker ended before it said anything")
		}
		return line, nil
	case <-time.After(10 * time.Second):
		return "", errors.New("the broker did not say its address")
	}
}

// stop ends the processes from the last to the first, so that the sensors say goodbye to the edge node and
// the edge node to the broker.
func (g *group) stop() {
	for i := len(g.all) - 1; i >= 0; i-- {
		p := g.all[i]
		p.mu.Lock()
		p.stopping = true
		p.mu.Unlock()
		p.stdin.Close()
		ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
		select {
		case <-p.done:
		case <-ctx.Done():
			p.cmd.Process.Kill()
			<-p.done
		}
		cancel()
	}
}
