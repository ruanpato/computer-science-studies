package tac

import (
	"fmt"
	"strconv"
	"strings"
)

// Block is a basic block: a run of instructions that control enters only at the first and leaves only
// after the last.
type Block struct {
	Index  int
	Label  string // the label it starts with, or "" when it has none
	Start  int    // the index in Func.Code of its first instruction
	Code   []*Instr
	Succs  []*Block
	Preds  []*Block
	LiveIn []bool // indexed by Var.ID: the variables whose values the block may read before writing
	Live   []bool // LiveOut: the variables whose values may be read after the block
}

// Name is the label of the block, or B and its index.
func (b *Block) Name() string {
	if b.Label != "" {
		return b.Label
	}
	return "B" + strconv.Itoa(b.Index)
}

// Graph is the control-flow graph of one function.
type Graph struct {
	Func   *Func
	Blocks []*Block // in the order of the code; the first is the entry
}

// Flow splits the code of a function into basic blocks and links them. A block starts at a label and
// after a jump or a return, and ends at a jump or a return or before a label.
func Flow(f *Func) *Graph {
	g := &Graph{Func: f}
	var cur *Block
	start := func(i int) {
		cur = &Block{Index: len(g.Blocks), Start: i}
		g.Blocks = append(g.Blocks, cur)
	}
	for i, in := range f.Code {
		if cur == nil || (in.Op == Label && len(cur.Code) > 0) {
			start(i)
		}
		if in.Op == Label && len(cur.Code) == 0 {
			cur.Label = in.Label
		}
		cur.Code = append(cur.Code, in)
		if in.Jump() || in.Op == Return {
			cur = nil
		}
	}
	if len(g.Blocks) == 0 {
		start(0)
	}
	byLabel := map[string]*Block{}
	for _, b := range g.Blocks {
		for _, in := range b.Code {
			if in.Op == Label {
				byLabel[in.Label] = b
			}
		}
	}
	link := func(from, to *Block) {
		from.Succs = append(from.Succs, to)
		to.Preds = append(to.Preds, from)
	}
	for i, b := range g.Blocks {
		last := b.Code[len(b.Code)-1]
		switch {
		case last.Op == Goto:
			link(b, byLabel[last.Label])
		case last.Op == If:
			link(b, byLabel[last.Label])
			if i+1 < len(g.Blocks) && byLabel[last.Label] != g.Blocks[i+1] {
				link(b, g.Blocks[i+1])
			}
		case last.Op == Return:
		default:
			if i+1 < len(g.Blocks) {
				link(b, g.Blocks[i+1])
			}
		}
	}
	return g
}

// Reachable marks the blocks that control can reach from the entry.
func (g *Graph) Reachable() []bool {
	seen := make([]bool, len(g.Blocks))
	var visit func(b *Block)
	visit = func(b *Block) {
		if seen[b.Index] {
			return
		}
		seen[b.Index] = true
		for _, s := range b.Succs {
			visit(s)
		}
	}
	visit(g.Blocks[0])
	return seen
}

// Liveness computes, for each block, the variables live on entry and on exit: those whose current value
// may be read later, before it is written again. It is a backward data-flow analysis solved by
// iteration until nothing changes:
//
//	out[B] = ∪ in[S] for each successor S of B
//	in[B]  = use[B] ∪ (out[B] − def[B])
func (g *Graph) Liveness() {
	n := len(g.Func.Vars)
	use := make([][]bool, len(g.Blocks))
	def := make([][]bool, len(g.Blocks))
	for i, b := range g.Blocks {
		use[i], def[i] = make([]bool, n), make([]bool, n)
		for _, in := range b.Code {
			for _, v := range in.Uses() {
				if !def[i][v.ID] {
					use[i][v.ID] = true
				}
			}
			if d := in.Def(); d != nil {
				def[i][d.ID] = true
			}
		}
		b.LiveIn, b.Live = make([]bool, n), make([]bool, n)
	}
	for changed := true; changed; {
		changed = false
		for i := len(g.Blocks) - 1; i >= 0; i-- {
			b := g.Blocks[i]
			for _, s := range b.Succs {
				for v := range n {
					if s.LiveIn[v] && !b.Live[v] {
						b.Live[v], changed = true, true
					}
				}
			}
			for v := range n {
				in := use[i][v] || (b.Live[v] && !def[i][v])
				if in && !b.LiveIn[v] {
					b.LiveIn[v], changed = true, true
				}
			}
		}
	}
}

// LiveAfter gives, for every instruction of the function in the order of Func.Code, the set of
// variables live just after it. Liveness must have run.
func (g *Graph) LiveAfter() [][]bool {
	out := make([][]bool, len(g.Func.Code))
	for _, b := range g.Blocks {
		live := append([]bool(nil), b.Live...)
		for j := len(b.Code) - 1; j >= 0; j-- {
			in := b.Code[j]
			out[b.Start+j] = append([]bool(nil), live...)
			if d := in.Def(); d != nil {
				live[d.ID] = false
			}
			for _, v := range in.Uses() {
				live[v.ID] = true
			}
		}
	}
	return out
}

// Names lists the names of the variables set in a set, in the order of their IDs.
func (g *Graph) Names(set []bool) []string {
	var out []string
	for _, v := range g.Func.Vars {
		if set[v.ID] {
			out = append(out, v.Name)
		}
	}
	return out
}

// String writes each block with its predecessors, successors and live variables.
func (g *Graph) String() string {
	var b strings.Builder
	for _, bl := range g.Blocks {
		names := func(bs []*Block) string {
			var s []string
			for _, x := range bs {
				s = append(s, x.Name())
			}
			if len(s) == 0 {
				return "—"
			}
			return strings.Join(s, ", ")
		}
		fmt.Fprintf(&b, "%s  from %s  to %s\n", bl.Name(), names(bl.Preds), names(bl.Succs))
		if bl.LiveIn != nil {
			fmt.Fprintf(&b, "  live in:  %s\n", setString(g.Names(bl.LiveIn)))
		}
		for _, in := range bl.Code {
			if in.Op != Label {
				b.WriteString("    " + in.String() + "\n")
			}
		}
		if bl.Live != nil {
			fmt.Fprintf(&b, "  live out: %s\n", setString(g.Names(bl.Live)))
		}
	}
	return b.String()
}

// Dot writes the graph for Graphviz: one box per block with its instructions, and an edge per jump.
func (g *Graph) Dot() string {
	var b strings.Builder
	fmt.Fprintf(&b, "digraph %s {\n", strconv.Quote(g.Func.Name))
	b.WriteString("  node [shape=box, fontname=\"Courier\", fontsize=10];\n")
	for _, bl := range g.Blocks {
		label := bl.Name() + `:\l`
		for _, in := range bl.Code {
			if in.Op != Label {
				label += "  " + strings.ReplaceAll(in.String(), `"`, `\"`) + `\l`
			}
		}
		fmt.Fprintf(&b, "  b%d [label=\"%s\"];\n", bl.Index, label)
	}
	for _, bl := range g.Blocks {
		for _, s := range bl.Succs {
			style := ""
			last := bl.Code[len(bl.Code)-1]
			if last.Op == If && s.Label != last.Label {
				style = " [style=dashed]"
			}
			fmt.Fprintf(&b, "  b%d -> b%d%s;\n", bl.Index, s.Index, style)
		}
	}
	b.WriteString("}\n")
	return b.String()
}

func setString(names []string) string {
	if len(names) == 0 {
		return "—"
	}
	return strings.Join(names, " ")
}
