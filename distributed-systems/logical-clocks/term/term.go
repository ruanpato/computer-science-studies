// Package term is what the commands of the simulations have in common: colours, tables, flags, errors that say what to do
// next, and demonstrations that play by themselves and check what they show.
package term

import (
	"bytes"
	"errors"
	"flag"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"
	"unicode/utf8"
)

// The exit statuses.
const (
	OK    = 0
	No    = 1 // the program ran, and what it checked does not hold
	Error = 2
)

// Env is what a command has around it.
type Env struct {
	Stdout, Stderr io.Writer
	Getenv         func(string) string
	WriteFile      func(name string, data []byte) error
	Color          bool // colours are wanted; --no-color and NO_COLOR still turn them off
}

// System gives the environment of a real command. Output that is not a terminal gets no colours.
func System() Env {
	info, err := os.Stdout.Stat()
	terminal := err == nil && info.Mode()&os.ModeCharDevice != 0
	return Env{Stdout: os.Stdout, Stderr: os.Stderr, Getenv: os.Getenv, Color: terminal, WriteFile: func(name string, data []byte) error {
		if err := os.MkdirAll(filepath.Dir(name), 0o755); err != nil {
			return err
		}
		return os.WriteFile(name, data, 0o644)
	}}
}

// App is a program with commands.
type App struct {
	Name, Usage string
	Commands    map[string]func(r *Run, args []string) (int, error)
	Scenes      []Scene // of the command demo
}

// Run is a command that is running.
type Run struct {
	Env
	Paint
	App *App
}

type mistake struct{ error }

// Wrong gives an error in the command line, to which the help is the answer.
func Wrong(format string, args ...any) error { return mistake{fmt.Errorf(format, args...)} }

// Main runs a command and gives its exit status.
func (a *App) Main(args []string, env Env) int {
	var rest []string
	for _, arg := range args {
		if arg == "--no-color" || arg == "-no-color" {
			env.Color = false
		} else {
			rest = append(rest, arg)
		}
	}
	if len(rest) == 0 {
		fmt.Fprint(env.Stdout, a.Usage)
		return Error
	}
	r := &Run{Env: env, Paint: Paint(env.Color && env.Getenv("NO_COLOR") == ""), App: a}
	name := rest[0]
	var status int
	var err error
	switch command := a.Commands[name]; {
	case name == "help" || name == "--help" || name == "-h":
		fmt.Fprint(env.Stdout, a.Usage)
	case name == "demo":
		status, err = r.demo(rest[1:])
	case command != nil:
		status, err = command(r, rest[1:])
	default:
		fmt.Fprintf(env.Stderr, "%s: there is no command %q; %s help lists them\n", a.Name, name, a.Name)
		return Error
	}
	if err == nil || errors.Is(err, flag.ErrHelp) {
		return status
	}
	hint := ""
	if _, ok := errors.AsType[mistake](err); ok {
		hint = fmt.Sprintf("; %s %s --help lists the flags", a.Name, name)
	}
	fmt.Fprintf(env.Stderr, "%s %s: %v%s\n", a.Name, name, err, hint)
	return Error
}

// Flags makes the flags of a command. more is a text for the end of its help.
func (r *Run) Flags(name, arguments, about, more string) *flag.FlagSet {
	f := flag.NewFlagSet(name, flag.ContinueOnError)
	f.SetOutput(io.Discard)
	f.Usage = func() {
		fmt.Fprintf(r.Stdout, "%s %s%s: %s\n\n", r.App.Name, name, arguments, about)
		f.VisitAll(func(v *flag.Flag) {
			kind, text := flag.UnquoteUsage(v)
			line := fmt.Sprintf("  %-20s %s", strings.TrimSpace("--"+v.Name+" "+strings.ToUpper(kind)), text)
			if v.DefValue != "" && v.DefValue != "0" && v.DefValue != "false" {
				line += " (" + v.DefValue + ")"
			}
			fmt.Fprintln(r.Stdout, line)
		})
		if more != "" {
			fmt.Fprintf(r.Stdout, "\n%s", more)
		}
	}
	return f
}

// Parse reads the flags, which may come after the arguments, and checks the number of arguments. A negative most means
// any number.
func Parse(f *flag.FlagSet, args []string, least, most int) ([]string, error) {
	var rest []string
	for {
		if err := f.Parse(args); err != nil {
			if errors.Is(err, flag.ErrHelp) {
				return nil, err
			}
			return nil, mistake{err}
		}
		if f.NArg() == 0 {
			break
		}
		rest = append(rest, f.Arg(0))
		args = f.Args()[1:]
	}
	if len(rest) < least || most >= 0 && len(rest) > most {
		return nil, Wrong("it got %d arguments", len(rest))
	}
	return rest, nil
}

// Verdict prints a line with a tick or a cross.
func (r *Run) Verdict(good bool, format string, args ...any) {
	mark := r.Green("✔")
	if !good {
		mark = r.Red("✘")
	}
	fmt.Fprintf(r.Stdout, "%s %s\n", mark, fmt.Sprintf(format, args...))
}

// Scene is a step of a demonstration.
type Scene struct {
	Title, Explain string
	Args           []string
	Status         int
	Expect         []string // text that the output must have, whatever its blanks
}

// demo plays every scene, and stops with an error at the first one that does not show what it describes.
func (r *Run) demo(args []string) (int, error) {
	if _, err := Parse(r.Flags("demo", "", "a scripted tour, without input", ""), args, 0, 0); err != nil {
		return OK, err
	}
	for i, s := range r.App.Scenes {
		fmt.Fprintf(r.Stdout, "%s %s\n%s\n", r.Cyan(fmt.Sprintf("━━ %d/%d", i+1, len(r.App.Scenes))), r.Bold(s.Title), r.Dim(Wrap(s.Explain, 100, "   ")))
		fmt.Fprintf(r.Stdout, "%s %s %s\n", r.Cyan("$"), r.App.Name, strings.Join(s.Args, " "))
		var out bytes.Buffer
		env := r.Env
		env.Stdout, env.Stderr, env.Color = &out, &out, bool(r.Paint)
		status := r.App.Main(s.Args, env)
		fmt.Fprintln(r.Stdout, out.String())
		plain := Squeeze(Plain(out.String()))
		for _, want := range s.Expect {
			if !strings.Contains(plain, Squeeze(want)) {
				return Error, fmt.Errorf("scene %d did not print %q", i+1, want)
			}
		}
		if status != s.Status {
			return Error, fmt.Errorf("scene %d ended with %d instead of %d", i+1, status, s.Status)
		}
	}
	fmt.Fprintf(r.Stdout, "%s all %d scenes showed what they describe.\n", r.Green("✔"), len(r.App.Scenes))
	return OK, nil
}

// Wrap breaks a text into indented lines.
func Wrap(text string, width int, indent string) string {
	var lines []string
	line := indent
	for _, word := range strings.Fields(text) {
		if utf8.RuneCountInString(line)+utf8.RuneCountInString(word) > width && line != indent {
			lines = append(lines, strings.TrimRight(line, " "))
			line = indent
		}
		line += word + " "
	}
	return strings.Join(append(lines, strings.TrimRight(line, " ")), "\n")
}

// Squeeze turns every run of blanks into one space.
func Squeeze(s string) string { return strings.Join(strings.Fields(s), " ") }
