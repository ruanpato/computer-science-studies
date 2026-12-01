package symtab

import (
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
)

// Nested scopes: a name is found in the nearest scope that declares it; a second declaration in the
// same scope is refused; slots count the symbols of each kind, the locals of a function across its
// blocks.
func TestScopes(t *testing.T) {
	tab := New()
	if p := tab.Program.Lookup("print"); p == nil || p.Kind != Builtin || p.ID != 0 || p.TypeString() != "void(int, ...)" {
		t.Fatalf("print: %v", p)
	}
	g := &Symbol{Name: "acorns", Kind: Global, Type: types.Int}
	f := &Symbol{Name: "stash", Kind: Function, Type: types.Int, Sig: &types.Signature{Result: types.Int}}
	if tab.Declare(tab.Program, g) != nil || tab.Declare(tab.Program, f) != nil {
		t.Fatal("refused")
	}
	if g.ID != 1 || f.ID != 2 || g.Slot != 0 || f.Slot != 0 {
		t.Errorf("ids %d %d, slots %d %d", g.ID, f.ID, g.Slot, f.Slot)
	}
	fs := tab.Open(tab.Program, "function", f, parser.Pos{Line: 4, Column: 5})
	param := &Symbol{Name: "acorns", Kind: Param, Type: types.Int, Func: f}
	tab.Declare(fs, param)
	inner := tab.Open(fs, "block", nil, parser.Pos{Line: 6, Column: 5})
	a := &Symbol{Name: "hidden", Kind: Local, Type: types.Int, Func: f}
	b := &Symbol{Name: "acorns", Kind: Local, Type: types.Bool, Func: f}
	tab.Declare(fs, a)
	tab.Declare(inner, b)
	switch {
	case inner.Owner != f || inner.Depth != 2 || fs.Depth != 1:
		t.Errorf("owner %v, depths %d %d", inner.Owner, fs.Depth, inner.Depth)
	case inner.Lookup("acorns") != b || fs.Lookup("acorns") != param || tab.Program.Lookup("acorns") != g:
		t.Error("lookup does not take the nearest scope")
	case inner.Lookup("hidden") != a || inner.Here("hidden") != nil || inner.Lookup("nobody") != nil:
		t.Error("lookup through the parents")
	case a.Slot != 0 || b.Slot != 1 || param.Slot != 0 || len(f.Locals) != 2 || len(f.Params) != 1:
		t.Errorf("slots %d %d %d", a.Slot, b.Slot, param.Slot)
	}
	again := &Symbol{Name: "hidden", Kind: Local, Type: types.Int, Func: f}
	if prev := tab.Declare(fs, again); prev != a || len(f.Locals) != 2 {
		t.Errorf("a second hidden in the same scope gave %v", prev)
	}
	if Describe(a) != "the local at 0:0" || Describe(tab.Program.Lookup("print")) != "the built-in print" {
		t.Errorf("%s / %s", Describe(a), Describe(tab.Program.Lookup("print")))
	}
	if fs.String() != "function stash" || inner.String() != "block 6:5" || tab.Program.String() != "program" {
		t.Error("scope names")
	}
}
