// Package symtab is the symbol table of Tatu: a tree of nested scopes, from the scope of the program to
// the scope of each function and of each block, and the symbols declared in them. Each symbol keeps
// what the back end needs to place it: the slot of a parameter, of a local variable and of a global, and
// the initial value of a global.
package symtab

import (
	"fmt"
	"strconv"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
)

// Kind says what a symbol names.
type Kind int

const (
	Builtin  Kind = iota // a function the language provides: print
	Function             // a function of the program
	Global               // a variable of the program scope
	Param                // a parameter of a function
	Local                // a variable declared in the body of a function
)

func (k Kind) String() string {
	return [...]string{"built-in", "function", "global", "parameter", "local"}[k]
}

// Symbol is a declared name.
type Symbol struct {
	ID    int // from 1, in the order of declaration; the built-ins have 0
	Name  string
	Kind  Kind
	Type  types.Type       // the type of a variable, or the result of a function
	Sig   *types.Signature // the signature of a function or a built-in
	Pos   parser.Pos       // where the name is declared; the zero position for a built-in
	Scope *Scope           // the scope it is declared in

	// Slot numbers the symbols of one kind from 0: a global among the globals, a function among the
	// functions, a parameter among the parameters of its function, and a local among all the locals
	// of its function, whatever block declares it, so that no two locals of a function share a slot.
	Slot int

	Func   *Symbol   // for a parameter or a local: its function
	Params []*Symbol // for a function: its parameters, in order
	Locals []*Symbol // for a function: its locals, in order of declaration
	Value  int32     // for a global: its initial value
}

// IsVariable reports whether the symbol names a value that can be read and assigned.
func (s *Symbol) IsVariable() bool { return s.Kind == Global || s.Kind == Param || s.Kind == Local }

// IsFunction reports whether the symbol names something that can be called.
func (s *Symbol) IsFunction() bool { return s.Kind == Function || s.Kind == Builtin }

// TypeString is the type of the symbol as the tables write it: the signature of a function, the type
// of a variable.
func (s *Symbol) TypeString() string {
	if s.Sig != nil {
		return s.Sig.String()
	}
	return s.Type.String()
}

// String names the symbol with its kind, as in "local rooms".
func (s *Symbol) String() string { return s.Kind.String() + " " + s.Name }

// Scope is a region of the program where a name means one symbol.
type Scope struct {
	Kind     string  // "program", "function" or "block"
	Parent   *Scope  // nil for the program scope
	Depth    int     // 0 for the program, 1 for a function, one more for each block inside it
	Owner    *Symbol // for a function scope and the blocks inside it: the function
	Pos      parser.Pos
	Symbols  []*Symbol // in the order of declaration
	Children []*Scope
	names    map[string]*Symbol
}

// Lookup finds the symbol that a name means in this scope: the one declared here, or else in the
// nearest scope around it. It returns nil for an undeclared name.
func (s *Scope) Lookup(name string) *Symbol {
	for sc := s; sc != nil; sc = sc.Parent {
		if sym, ok := sc.names[name]; ok {
			return sym
		}
	}
	return nil
}

// Here finds a name among the symbols declared in this scope only.
func (s *Scope) Here(name string) *Symbol { return s.names[name] }

// String names the scope: the program, a function, or a block with its place.
func (s *Scope) String() string {
	switch {
	case s.Kind == "program":
		return "program"
	case s.Kind == "function" && s.Owner != nil:
		return "function " + s.Owner.Name
	}
	return "block " + s.Pos.String()
}

// Table is the symbol table of one program.
type Table struct {
	Program *Scope
	Symbols []*Symbol // the built-ins, then every declared symbol in the order of declaration
	counts  map[Kind]int
}

// Print is the built-in that writes its arguments, one or more ints, separated by spaces and followed
// by a new line.
func Print() *Symbol {
	return &Symbol{Name: "print", Kind: Builtin, Type: types.Void,
		Sig: &types.Signature{Result: types.Void, Params: []types.Type{types.Int}, Variadic: true}}
}

// New makes a table with the program scope, where the built-ins are declared.
func New() *Table {
	t := &Table{Program: &Scope{Kind: "program", names: map[string]*Symbol{}}, counts: map[Kind]int{}}
	p := Print()
	p.Scope = t.Program
	t.Program.names[p.Name] = p
	t.Program.Symbols = append(t.Program.Symbols, p)
	t.Symbols = append(t.Symbols, p)
	return t
}

// Open makes a scope inside parent: "function" for the parameters and body of a function, "block" for
// a block. The scope of a function and its blocks have the function as owner.
func (t *Table) Open(parent *Scope, kind string, owner *Symbol, pos parser.Pos) *Scope {
	s := &Scope{Kind: kind, Parent: parent, Depth: parent.Depth + 1, Owner: owner, Pos: pos,
		names: map[string]*Symbol{}}
	if owner == nil {
		s.Owner = parent.Owner
	}
	parent.Children = append(parent.Children, s)
	return s
}

// Declare puts a symbol in a scope and gives it its ID and slot. When the scope already has a symbol
// of that name, Declare leaves the scope as it is and returns that symbol.
func (t *Table) Declare(s *Scope, sym *Symbol) (previous *Symbol) {
	if prev, ok := s.names[sym.Name]; ok {
		return prev
	}
	sym.Scope = s
	sym.ID = len(t.Symbols)
	switch sym.Kind {
	case Param:
		sym.Slot = len(sym.Func.Params)
		sym.Func.Params = append(sym.Func.Params, sym)
	case Local:
		sym.Slot = len(sym.Func.Locals)
		sym.Func.Locals = append(sym.Func.Locals, sym)
	default:
		sym.Slot = t.counts[sym.Kind]
		t.counts[sym.Kind]++
	}
	s.names[sym.Name] = sym
	s.Symbols = append(s.Symbols, sym)
	t.Symbols = append(t.Symbols, sym)
	return nil
}

// Describe says where a symbol was declared, for a message: "the local at 3:9", "the built-in print".
func Describe(sym *Symbol) string {
	if sym.Kind == Builtin {
		return "the built-in " + sym.Name
	}
	return fmt.Sprintf("the %s at %s", sym.Kind, sym.Pos)
}

// Place names the storage of a variable for the tables: "slot 2".
func Place(sym *Symbol) string { return "slot " + strconv.Itoa(sym.Slot) }
