package exercises

import (
	"flag"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"testing"

	"github.com/ruanpato/computer-science-studies/theory-of-computation/automata"
	cfg "github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars"
)

// groups are the texts with the exercises; the README is the index of them.
var groups = []string{"regular-languages", "context-free-languages", "computability"}

var texts = append([]string{"README"}, groups...)

const modules = "github.com/ruanpato/computer-science-studies/theory-of-computation/"

// tools is the folder with fa, cfg and tm, built from the works of the area.
var tools string

func TestMain(m *testing.M) {
	flag.Parse()
	dir, err := os.MkdirTemp("", "exercises")
	if err != nil {
		panic(err)
	}
	for name, module := range map[string]string{"fa": "automata", "cfg": "context-free-grammars", "tm": "turing-machines"} {
		target := filepath.Join(dir, name+os.Getenv("GOEXE"))
		build := exec.Command("go", "build", "-buildvcs=false", "-o", target, modules+module+"/cmd/"+name)
		if out, err := build.CombinedOutput(); err != nil {
			panic(fmt.Sprintf("cannot build %s: %v\n%s", name, err, out))
		}
	}
	tools = dir
	status := m.Run()
	os.RemoveAll(dir)
	os.Exit(status)
}

// block is a fenced block of a text. The comment on the line before it, as in <!-- drawing: regular/alarm.fa -->,
// says where its content comes from.
type block struct {
	line     int // of the opening fence, counted from 0
	language string
	source   string
	body     []string
}

var comment = regexp.MustCompile(`^<!-- (.*) -->$`)

func blocks(t *testing.T, lines []string) []block {
	t.Helper()
	var out []block
	open := false
	for i, line := range lines {
		switch {
		case !strings.HasPrefix(line, "```"):
			if open {
				last := &out[len(out)-1]
				last.body = append(last.body, line)
			}
		case open:
			open = false
		default:
			open = true
			b := block{line: i, language: strings.TrimPrefix(line, "```")}
			if i > 0 {
				if m := comment.FindStringSubmatch(lines[i-1]); m != nil {
					b.source = m[1]
				}
			}
			out = append(out, b)
		}
	}
	if open {
		t.Fatal("a block is not closed")
	}
	return out
}

// split separates the words of a command; '…' keeps blanks together and may be empty.
func split(command string) []string {
	var out []string
	var word strings.Builder
	inWord, inQuotes := false, false
	for _, r := range command {
		switch {
		case r == '\'':
			inQuotes, inWord = !inQuotes, true
		case r == ' ' && !inQuotes:
			if inWord {
				out = append(out, word.String())
			}
			word.Reset()
			inWord = false
		default:
			word.WriteRune(r)
			inWord = true
		}
	}
	if inWord {
		out = append(out, word.String())
	}
	return out
}

// output runs a command of a text, and returns its lines.
func output(t *testing.T, command string) []string {
	t.Helper()
	args := split(command)
	if len(args) == 0 || !slices.Contains([]string{"fa", "cfg", "tm"}, args[0]) {
		t.Fatalf("%q is not a command of fa, cfg or tm", command)
	}
	c := exec.Command(filepath.Join(tools, args[0]+os.Getenv("GOEXE")), args[1:]...)
	out, err := c.Output()
	// Status 1 is an answer, such as a word that is rejected. Status 2 is a mistake in the command or in a file.
	if exit, ok := err.(*exec.ExitError); ok && exit.ExitCode() > 1 || err != nil && !ok {
		t.Fatalf("%s: %v\n%s", command, err, exit.Stderr)
	}
	return strings.Split(strings.TrimRight(string(out), "\n"), "\n")
}

// same compares the output of a command with the lines of a text, where a line with ⋮ stands for any lines.
func same(got, want []string) bool {
	cut := slices.IndexFunc(want, func(s string) bool { return strings.TrimSpace(s) == "⋮" })
	if cut < 0 {
		return slices.Equal(got, want)
	}
	if len(got) < cut || !slices.Equal(got[:cut], want[:cut]) {
		return false
	}
	for i := cut; i <= len(got); i++ {
		if same(got[i:], want[cut+1:]) {
			return true
		}
	}
	return false
}

// commands runs the commands of a block and returns the block as it should be.
func commands(t *testing.T, body []string) []string {
	t.Helper()
	var out []string
	for i := 0; i < len(body); {
		if !strings.HasPrefix(body[i], "$ ") {
			t.Fatalf("the block should begin with a command, not with %q", body[i])
		}
		end := i + 1
		for end < len(body) && !strings.HasPrefix(body[end], "$ ") {
			end++
		}
		want := body[i+1 : end]
		blank := len(want) > 0 && want[len(want)-1] == "" && end < len(body)
		if blank {
			want = want[:len(want)-1]
		}
		got := output(t, strings.TrimPrefix(body[i], "$ "))
		out = append(out, body[i])
		if same(got, want) {
			out = append(out, want...)
		} else {
			out = append(out, got...)
		}
		if blank {
			out = append(out, "")
		}
		i = end
	}
	return out
}

// drawing returns the drawing that a comment asks for: the name of a file; dfa or min and the name of an automaton,
// for the subset construction or the minimal automaton; regex and an expression, for its ε-NFA; tree, a grammar, a
// word and 1 or 2, for one of its parse trees.
func drawing(t *testing.T, source string) string {
	t.Helper()
	args := split(source)
	switch args[0] {
	case "dfa":
		return DrawAutomaton(dfa(t, args[1]).ToNFA())
	case "min":
		return DrawAutomaton(automata.Minimize(dfa(t, args[1])).Rename("q").ToNFA())
	case "regex":
		return DrawAutomaton(automata.Thompson(automata.MustParseRegex(args[1]), nil))
	case "tree":
		g := grammar(t, args[1])
		word, err := g.Tokenize(args[2])
		if err != nil {
			t.Fatal(err)
		}
		which, err := strconv.Atoi(args[3])
		trees := cfg.NewChart(g, word).Trees()
		if err != nil || which > len(trees) {
			t.Fatalf("%s: there are %d trees", source, len(trees))
		}
		return DrawTree(trees[which-1])
	}
	switch filepath.Ext(args[0]) {
	case ".fa":
		return DrawAutomaton(automaton(t, args[0]))
	case ".pda":
		return DrawPDA(stack(t, args[0]))
	case ".tm":
		return DrawMachine(machine(t, args[0]))
	}
	t.Fatalf("do not know how to draw %q", source)
	return ""
}

// content is the block as it should be.
func content(t *testing.T, b block) []string {
	t.Helper()
	kind, rest, _ := strings.Cut(b.source, ": ")
	switch {
	case kind == "drawing":
		return strings.Split(strings.TrimRight(drawing(t, rest), "\n"), "\n")
	case kind == "file":
		lines := slices.DeleteFunc(read(t, rest), func(s string) bool { return strings.HasPrefix(s, "#") || s == "" })
		return lines
	case b.language == "mermaid":
		t.Fatalf("line %d: no comment before the drawing says which file it draws", b.line+1)
	case b.language == "text":
		return commands(t, b.body)
	}
	return b.body // a formula, an algorithm in words, or commands for the shell
}

// The texts show what the tools print and what the files hold: each command runs again, each drawing is made again
// from its file, and each block has to be the same.
func TestTheTextsShowWhatTheToolsPrint(t *testing.T) {
	for _, text := range texts {
		for _, suffix := range []string{".md", ".pt-BR.md"} {
			name := text + suffix
			t.Run(name, func(t *testing.T) {
				lines := read(t, name)
				found := blocks(t, lines)
				ran := 0
				for _, b := range slices.Backward(found) {
					want := content(t, b)
					if b.source != "" || b.language == "text" {
						ran++
					}
					if slices.Equal(want, b.body) {
						continue
					}
					if *update {
						lines = slices.Replace(lines, b.line+1, b.line+1+len(b.body), want...)
						continue
					}
					t.Errorf("line %d: the block should be as follows; go test . -update writes it\n%s",
						b.line+1, strings.Join(want, "\n"))
				}
				if ran == 0 || ran < 10 && text != "README" {
					t.Errorf("only %d blocks were checked", ran)
				}
				if *update {
					if err := os.WriteFile(name, []byte(strings.Join(lines, "\n")), 0o644); err != nil {
						t.Fatal(err)
					}
				}
			})
		}
	}
}

func headings(lines []string) (levels []int, titles []string) {
	inBlock := false
	for _, line := range lines {
		if strings.HasPrefix(line, "```") {
			inBlock = !inBlock
		}
		if hashes := len(line) - len(strings.TrimLeft(line, "#")); hashes > 0 && !inBlock {
			levels = append(levels, hashes)
			titles = append(titles, strings.TrimSpace(line[hashes:]))
		}
	}
	return levels, titles
}

// The two languages of a text have the same sections, the same blocks and the same tables, in the same order.
func TestTheTwoLanguagesHaveTheSameParts(t *testing.T) {
	for _, name := range texts {
		english, portuguese := read(t, name+".md"), read(t, name+".pt-BR.md")
		one, _ := headings(english)
		two, _ := headings(portuguese)
		if !slices.Equal(one, two) {
			t.Errorf("%s: the sections differ: %v and %v", name, one, two)
		}
		a, b := blocks(t, english), blocks(t, portuguese)
		if len(a) != len(b) {
			t.Errorf("%s: %d blocks in English and %d in Portuguese", name, len(a), len(b))
			continue
		}
		for i := range a {
			if a[i].language != b[i].language || a[i].source != b[i].source {
				t.Errorf("%s: block %d is %s %q on line %d and %s %q on line %d of the Portuguese text", name, i+1,
					a[i].language, a[i].source, a[i].line+1, b[i].language, b[i].source, b[i].line+1)
			}
			if a[i].language == "text" && a[i].source == "" && !slices.Equal(a[i].body, b[i].body) {
				t.Errorf("%s: the commands of line %d are not those of line %d of the Portuguese text", name, a[i].line+1, b[i].line+1)
			}
		}
		rows := func(lines []string) (n int) {
			for _, line := range lines {
				if strings.HasPrefix(line, "|") {
					n++
				}
			}
			return n
		}
		if rows(english) != rows(portuguese) {
			t.Errorf("%s: %d rows of tables in English and %d in Portuguese", name, rows(english), rows(portuguese))
		}
	}
}

// anchor is the fragment that GitHub gives to a heading.
func anchor(title string) string {
	title = strings.ToLower(title)
	title = regexp.MustCompile(`[^\p{L}\p{N}\- _]`).ReplaceAllString(title, "")
	return strings.ReplaceAll(title, " ", "-")
}

var link = regexp.MustCompile(`\]\(([^)\s]+)\)`)

// Every relative link of the texts leads to a file, and to a section of it when it names one; the index has every
// exercise; and every file of a solution is linked from its text.
func TestTheLinksLeadSomewhere(t *testing.T) {
	for _, suffix := range []string{".md", ".pt-BR.md"} {
		linked, indexed := map[string]bool{}, map[string]bool{}
		for _, name := range texts {
			for i, line := range read(t, name+suffix) {
				for _, m := range link.FindAllStringSubmatch(line, -1) {
					if strings.Contains(m[1], "://") {
						continue
					}
					path, fragment, _ := strings.Cut(m[1], "#")
					linked[m[1]] = true
					if name == "README" {
						indexed[m[1]] = true
					}
					if path == "" {
						path = name + suffix
					}
					if _, err := os.Stat(path); err != nil {
						t.Errorf("%s:%d: there is no %s", name+suffix, i+1, path)
						continue
					}
					if fragment == "" {
						continue
					}
					_, titles := headings(read(t, path))
					if !slices.ContainsFunc(titles, func(s string) bool { return anchor(s) == fragment }) {
						t.Errorf("%s:%d: %s has no section %s", name+suffix, i+1, path, fragment)
					}
				}
			}
		}
		for _, group := range groups {
			levels, titles := headings(read(t, group+suffix))
			for i, title := range titles {
				if target := group + suffix + "#" + anchor(title); levels[i] == 2 && !indexed[target] {
					t.Errorf("nothing in %s links to %s", "README"+suffix, target)
				}
			}
		}
		for _, folder := range []string{"regular", "context-free", "computability"} {
			entries, err := os.ReadDir(folder)
			if err != nil {
				t.Fatal(err)
			}
			for _, e := range entries {
				if file := folder + "/" + e.Name(); !linked[file] {
					t.Errorf("no text in %s links to %s", suffix, file)
				}
			}
		}
	}
}

// The comparison of outputs takes ⋮ as any number of lines and nothing else.
func TestTheComparisonOfOutputs(t *testing.T) {
	got := []string{"a", "b", "c", "d"}
	for _, c := range []struct {
		want []string
		same bool
	}{
		{got, true}, {[]string{"a", "⋮", "d"}, true}, {[]string{"⋮", "c", "⋮"}, true}, {[]string{"a", "b", "c", "d", "⋮"}, true},
		{[]string{"a", "⋮"}, true}, {[]string{"a", "⋮", "c"}, false}, {[]string{"a", "d"}, false}, {[]string{"⋮", "x", "⋮"}, false},
	} {
		if same(got, c.want) != c.same {
			t.Errorf("%v: want %v", c.want, c.same)
		}
	}
	if args := split("fa equiv 're:(a b)*' '' x"); !slices.Equal(args, []string{"fa", "equiv", "re:(a b)*", "", "x"}) {
		t.Errorf("split: %q", args)
	}
}
