package sema

import (
	"strconv"

	"github.com/ruanpato/computer-science-studies/compilers/front-end/parser"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/annotated"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/symtab"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/types"
)

// rules is the syntax-directed definition of Tatu: the semantic rules of each production of
// examples/tatu.grammar in the front end, in the same order. The equations are the specification; the
// eval function of each rule carries them out. In the equations:
//
//   - scope(s, …) is a new scope inside s; lookup(s, x) finds the symbol x means in s;
//   - declare(s, x, kind, t) puts x in s, which is an error when s already has an x;
//   - fold(op, a, b) is the value of a op b when a and b are known, and ⊥ otherwise;
//   - check … reports a semantic error when the condition does not hold;
//   - Kind(…) makes a node of the annotated tree with those children.
var rules = []*Rule{
	{Production: `program' → program`, Copy: true,
		Equations: []string{`program'.node = program.node`},
		eval:      func(e *evaluator, n *parser.Node, in inh) syn { return e.visit(n.Children[0], in) }},

	{Production: `program → decls`,
		Equations: []string{
			`decls.env = scope(program, print, decls.sigs)`,
			`program.node = Program(decls.nodes)`,
			`check main ∈ decls.sigs, with no parameters, returning int or void`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			e.note("pass 1: decls.sigs, the names and types of the declarations")
			e.signatures(n.Children[0])
			e.note("pass 2: every other attribute, depth first, from left to right")
			d := e.visit(n.Children[0], inh{env: e.table.Program})
			prog := e.node(annotated.Program, n, d.nodes...)
			prog.Scope = e.table.Program
			e.checkMain(prog)
			return syn{node: prog}
		}},

	{Production: `decls → decls decl`,
		Equations: []string{
			`decls₁.env = decls.env`,
			`decl.env = decls.env`,
			`decls.sigs = decls₁.sigs + decl.sig`,
			`decls.nodes = decls₁.nodes + decl.node`,
			`check decl.sig.name ∉ decls₁.sigs`,
		},
		sig: func(e *evaluator, n *parser.Node) {
			e.signatures(n.Children[0])
			e.signatures(n.Children[1])
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			a := e.visit(n.Children[0], in)
			b := e.visit(n.Children[1], in)
			return syn{sigs: append(a.sigs, b.sigs...), nodes: append(a.nodes, b.node)}
		}},

	{Production: `decls → decl`,
		Equations: []string{
			`decl.env = decls.env`,
			`decls.sigs = [decl.sig]`,
			`decls.nodes = [decl.node]`,
			`check decl.sig.name ≠ print`,
		},
		sig: func(e *evaluator, n *parser.Node) { e.signatures(n.Children[0]) },
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			d := e.visit(n.Children[0], in)
			return syn{sigs: d.sigs, nodes: []*annotated.Node{d.node}}
		}},

	{Production: `decl → type IDENT "(" params ")" block`,
		Equations: []string{
			`decl.sig = function IDENT.lexeme: params.types → type.type`,
			`params.env = scope(decl.env, IDENT.lexeme)`,
			`block.env = params.env`,
			`block.fn = lookup(decl.env, IDENT.lexeme)`,
			`block.fresh = false`,
			`check type.type = void or block.returns`,
			`decl.node = Function(params.nodes, block.node)`,
		},
		sig: functionSignature, eval: function},

	{Production: `decl → type IDENT "(" ")" block`,
		Equations: []string{
			`decl.sig = function IDENT.lexeme: () → type.type`,
			`block.env = scope(decl.env, IDENT.lexeme)`,
			`block.fn = lookup(decl.env, IDENT.lexeme)`,
			`block.fresh = false`,
			`check type.type = void or block.returns`,
			`decl.node = Function(block.node)`,
		},
		sig: functionSignature, eval: function},

	{Production: `decl → type IDENT "=" expr ";"`,
		Equations: []string{
			`decl.sig = global IDENT.lexeme: type.type`,
			`expr.env = decl.env`,
			`check type.type ≠ void and expr.type = type.type`,
			`check expr.val ≠ ⊥`,
			`decl.node = Global(expr.node), whose value is expr.val`,
		},
		sig: func(e *evaluator, n *parser.Node) {
			name := token(n, 1)
			t := keyword(n.Children[0])
			if t == types.Void {
				t = types.Error
			}
			e.declareTop(n, &symtab.Symbol{Name: name.Text, Kind: symtab.Global, Type: t, Pos: name.Pos})
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			g := e.decl[n]
			name := token(n, 1)
			t := e.visit(n.Children[0], inh{})
			x := e.visit(n.Children[3], inh{env: in.env})
			switch {
			case t.typ == types.Void:
				e.errorf(name.Pos, "the global %s cannot be void; a variable is int or bool", name.Text)
			case !types.Matches(t.typ, x.typ):
				e.errorf(name.Pos, "%s is %s, but its initial value is %s", name.Text, t.typ, x.typ)
			case x.typ != types.Error && !x.known:
				e.errorf(name.Pos, "the initial value of the global %s must be a constant: literals and operators, without names or calls", name.Text)
			}
			g.Value = x.val
			node := e.node(annotated.Global, n, x.node)
			node.Sym, node.Type, node.Const, node.Value = g, g.Type, x.known, x.val
			return syn{sigs: []*symtab.Symbol{g}, node: node}
		}},

	{Production: `type → INT`, Equations: []string{`type.type = int`}, eval: typeRule(types.Int)},
	{Production: `type → BOOL`, Equations: []string{`type.type = bool`}, eval: typeRule(types.Bool)},
	{Production: `type → VOID`, Equations: []string{`type.type = void`}, eval: typeRule(types.Void)},

	{Production: `params → params "," param`,
		Equations: []string{
			`params₁.env = params.env`,
			`param.env = params.env`,
			`params.types = params₁.types + param.type`,
			`params.nodes = params₁.nodes + param.node`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			a := e.visit(n.Children[0], in)
			b := e.visit(n.Children[2], in)
			return syn{types: append(a.types, b.typ), nodes: append(a.nodes, b.node)}
		}},

	{Production: `params → param`,
		Equations: []string{
			`param.env = params.env`,
			`params.types = [param.type]`,
			`params.nodes = [param.node]`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			p := e.visit(n.Children[0], in)
			return syn{types: []types.Type{p.typ}, nodes: []*annotated.Node{p.node}}
		}},

	{Production: `param → type IDENT`,
		Equations: []string{
			`param.type = type.type`,
			`check type.type ≠ void`,
			`declare(param.env, IDENT.lexeme, parameter, type.type)`,
			`param.node = Param(IDENT.lexeme)`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			t := e.visit(n.Children[0], inh{})
			name := token(n, 1)
			typ := t.typ
			if typ == types.Void {
				e.errorf(name.Pos, "the parameter %s cannot be void; a variable is int or bool", name.Text)
				typ = types.Error
			}
			sym := &symtab.Symbol{Name: name.Text, Kind: symtab.Param, Type: typ, Pos: name.Pos, Func: in.env.Owner}
			e.declare(in.env, sym)
			node := e.node(annotated.Param, n)
			node.Sym, node.Type = sym, typ
			return syn{typ: typ, node: node}
		}},

	{Production: `block → "{" stmts "}"`,
		Equations: []string{
			`stmts.env = if block.fresh then scope(block.env) else block.env`,
			`stmts.fn = block.fn`,
			`block.returns = stmts.returns`,
			`block.node = Block(stmts.nodes)`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			env := in.env
			if in.fresh {
				env = e.table.Open(in.env, "block", nil, token(n, 0).Pos)
			}
			s := e.visit(n.Children[1], inh{env: env, fn: in.fn})
			node := e.node(annotated.Block, n, s.nodes...)
			node.Scope, node.Returns = env, s.returns
			return syn{returns: s.returns, node: node}
		}},

	{Production: `stmts → stmts stmt`,
		Equations: []string{
			`stmts₁.env = stmts.env`,
			`stmts₁.fn = stmts.fn`,
			`stmt.env = stmts.env`,
			`stmt.fn = stmts.fn`,
			`stmts.returns = stmts₁.returns or stmt.returns`,
			`stmts.nodes = stmts₁.nodes + stmt.node`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			a := e.visit(n.Children[0], in)
			b := e.visit(n.Children[1], in)
			return syn{returns: a.returns || b.returns, nodes: append(a.nodes, b.node)}
		}},

	{Production: `stmts → ε`,
		Equations: []string{`stmts.returns = false`, `stmts.nodes = []`},
		eval:      func(e *evaluator, n *parser.Node, in inh) syn { return syn{} }},

	{Production: `stmt → type IDENT "=" expr ";"`,
		Equations: []string{
			`expr.env = stmt.env`,
			`check type.type ≠ void and expr.type = type.type`,
			`declare(stmt.env, IDENT.lexeme, local, type.type)`,
			`stmt.returns = false`,
			`stmt.node = Local(expr.node)`,
		},
		eval: local},

	{Production: `stmt → type IDENT ";"`,
		Equations: []string{
			`check type.type ≠ void`,
			`declare(stmt.env, IDENT.lexeme, local, type.type)`,
			`stmt.returns = false`,
			`stmt.node = Local()`,
		},
		eval: local},

	{Production: `stmt → IDENT "=" expr ";"`,
		Equations: []string{
			`expr.env = stmt.env`,
			`check lookup(stmt.env, IDENT.lexeme) is a variable of type expr.type`,
			`stmt.returns = false`,
			`stmt.node = Assign(expr.node)`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			name := token(n, 0)
			x := e.visit(n.Children[2], inh{env: in.env})
			sym := in.env.Lookup(name.Text)
			typ := types.Error
			switch {
			case sym == nil:
				e.errorf(name.Pos, "%s is not declared", name.Text)
			case !sym.IsVariable():
				e.errorf(name.Pos, "%s is a function, and only a variable can be assigned", name.Text)
			default:
				typ = sym.Type
				if !types.Matches(typ, x.typ) {
					e.errorf(name.Pos, "%s is %s, but the value assigned to it is %s", name.Text, typ, x.typ)
				}
			}
			node := e.node(annotated.Assign, n, x.node)
			node.Sym, node.Type = sym, typ
			node.Ident = name.Text
			return syn{node: node}
		}},

	{Production: `stmt → call ";"`,
		Equations: []string{
			`call.env = stmt.env`,
			`stmt.returns = false`,
			`stmt.node = call.node`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			c := e.visit(n.Children[0], inh{env: in.env})
			return syn{node: c.node}
		}},

	{Production: `stmt → if`, Copy: true,
		Equations: []string{
			`if.env = stmt.env`,
			`if.fn = stmt.fn`,
			`stmt.returns = if.returns`,
			`stmt.node = if.node`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn { return e.visit(n.Children[0], in) }},

	{Production: `stmt → "while" "(" expr ")" block`,
		Equations: []string{
			`expr.env = stmt.env`,
			`block.env = stmt.env`,
			`block.fn = stmt.fn`,
			`block.fresh = true`,
			`check expr.type = bool`,
			`stmt.returns = (expr.val = true)`,
			`stmt.node = While(expr.node, block.node)`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			c := e.visit(n.Children[2], inh{env: in.env})
			e.condition("while", c)
			b := e.visit(n.Children[4], inh{env: in.env, fn: in.fn, fresh: true})
			returns := c.typ == types.Bool && c.known && c.val != 0
			node := e.node(annotated.While, n, c.node, b.node)
			node.Returns = returns
			return syn{returns: returns, node: node}
		}},

	{Production: `stmt → "return" expr ";"`,
		Equations: []string{
			`expr.env = stmt.env`,
			`check stmt.fn.type ≠ void and expr.type = stmt.fn.type`,
			`stmt.returns = true`,
			`stmt.node = Return(expr.node)`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			kw := token(n, 0)
			x := e.visit(n.Children[1], inh{env: in.env})
			f := in.fn
			switch {
			case f.Type == types.Void:
				e.errorf(kw.Pos, "%s returns void, so its return takes no value", f.Name)
			case !types.Matches(f.Type, x.typ):
				e.errorf(kw.Pos, "%s returns %s, but this value is %s", f.Name, f.Type, x.typ)
			}
			node := e.node(annotated.Return, n, x.node)
			node.Sym, node.Returns = f, true
			return syn{returns: true, node: node}
		}},

	{Production: `stmt → "return" ";"`,
		Equations: []string{
			`check stmt.fn.type = void`,
			`stmt.returns = true`,
			`stmt.node = Return()`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			if f := in.fn; f.Type != types.Void {
				e.errorf(token(n, 0).Pos, "%s returns %s, so its return needs a value", f.Name, f.Type)
			}
			node := e.node(annotated.Return, n)
			node.Sym, node.Returns = in.fn, true
			return syn{returns: true, node: node}
		}},

	{Production: `stmt → block`,
		Equations: []string{
			`block.env = stmt.env`,
			`block.fn = stmt.fn`,
			`block.fresh = true`,
			`stmt.returns = block.returns`,
			`stmt.node = block.node`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			return e.visit(n.Children[0], inh{env: in.env, fn: in.fn, fresh: true})
		}},

	{Production: `if → "if" "(" expr ")" block`,
		Equations: []string{
			`expr.env = if.env`,
			`block.env = if.env`,
			`block.fn = if.fn`,
			`block.fresh = true`,
			`check expr.type = bool`,
			`if.returns = false`,
			`if.node = If(expr.node, block.node)`,
		},
		eval: ifRule},

	{Production: `if → "if" "(" expr ")" block "else" block`,
		Equations: []string{
			`expr.env = if.env`,
			`block₁.env = if.env`,
			`block₁.fn = if.fn`,
			`block₁.fresh = true`,
			`block₂.env = if.env`,
			`block₂.fn = if.fn`,
			`block₂.fresh = true`,
			`check expr.type = bool`,
			`if.returns = block₁.returns and block₂.returns`,
			`if.node = If(expr.node, block₁.node, block₂.node)`,
		},
		eval: ifRule},

	{Production: `if → "if" "(" expr ")" block "else" if`,
		Equations: []string{
			`expr.env = if.env`,
			`block.env = if.env`,
			`block.fn = if.fn`,
			`block.fresh = true`,
			`if₁.env = if.env`,
			`if₁.fn = if.fn`,
			`check expr.type = bool`,
			`if.returns = block.returns and if₁.returns`,
			`if.node = If(expr.node, block.node, if₁.node)`,
		},
		eval: ifRule},

	binaryRule(`expr → expr "||" and`, "expr", "and", annotated.Or, "bool", "bool"),
	copyRule(`expr → and`, "expr", "and"),
	binaryRule(`and → and "&&" equality`, "and", "equality", annotated.And, "bool", "bool"),
	copyRule(`and → equality`, "and", "equality"),
	binaryRule(`equality → equality "==" relation`, "equality", "relation", annotated.Eq, "", "bool"),
	binaryRule(`equality → equality "!=" relation`, "equality", "relation", annotated.Ne, "", "bool"),
	copyRule(`equality → relation`, "equality", "relation"),
	binaryRule(`relation → sum "<" sum`, "relation", "sum", annotated.Lt, "int", "bool"),
	binaryRule(`relation → sum "<=" sum`, "relation", "sum", annotated.Le, "int", "bool"),
	binaryRule(`relation → sum ">" sum`, "relation", "sum", annotated.Gt, "int", "bool"),
	binaryRule(`relation → sum ">=" sum`, "relation", "sum", annotated.Ge, "int", "bool"),
	copyRule(`relation → sum`, "relation", "sum"),
	binaryRule(`sum → sum "+" product`, "sum", "product", annotated.Add, "int", "int"),
	binaryRule(`sum → sum "-" product`, "sum", "product", annotated.Sub, "int", "int"),
	copyRule(`sum → product`, "sum", "product"),
	binaryRule(`product → product "*" unary`, "product", "unary", annotated.Mul, "int", "int"),
	binaryRule(`product → product "/" unary`, "product", "unary", annotated.Div, "int", "int"),
	binaryRule(`product → product "%" unary`, "product", "unary", annotated.Mod, "int", "int"),
	copyRule(`product → unary`, "product", "unary"),
	unaryRule(`unary → "!" unary`, annotated.Not, types.Bool),
	unaryRule(`unary → "-" unary`, annotated.Neg, types.Int),
	copyRule(`unary → primary`, "unary", "primary"),

	{Production: `primary → NUMBER`,
		Equations: []string{
			`check NUMBER.lexval ≤ 2147483647`,
			`primary.type = int`,
			`primary.val = NUMBER.lexval`,
			`primary.node = Number(NUMBER.lexval)`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			tok := token(n, 0)
			v, err := strconv.ParseInt(tok.Text, 10, 32)
			out := syn{typ: types.Int, known: err == nil, val: int32(v)}
			if err != nil {
				e.errorf(tok.Pos, "%s does not fit in an int of 32 bits; the largest int is 2147483647", tok.Text)
				out.typ = types.Error
			}
			return e.expression(annotated.Number, n, out)
		}},

	{Production: `primary → TRUE`,
		Equations: []string{`primary.type = bool`, `primary.val = true`, `primary.node = True()`},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			return e.expression(annotated.True, n, syn{typ: types.Bool, known: true, val: 1})
		}},

	{Production: `primary → FALSE`,
		Equations: []string{`primary.type = bool`, `primary.val = false`, `primary.node = False()`},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			return e.expression(annotated.False, n, syn{typ: types.Bool, known: true, val: 0})
		}},

	{Production: `primary → IDENT`,
		Equations: []string{
			`check lookup(primary.env, IDENT.lexeme) is a variable`,
			`primary.type = lookup(primary.env, IDENT.lexeme).type`,
			`primary.val = ⊥`,
			`primary.node = Name(lookup(primary.env, IDENT.lexeme))`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			name := token(n, 0)
			sym := in.env.Lookup(name.Text)
			out := syn{typ: types.Error}
			switch {
			case sym == nil:
				e.errorf(name.Pos, "%s is not declared", name.Text)
			case !sym.IsVariable():
				e.errorf(name.Pos, "%s is a function, not a variable; call it as %s(…)", name.Text, name.Text)
			default:
				out.typ = sym.Type
			}
			out = e.expression(annotated.Name, n, out)
			out.node.Sym = sym
			out.node.Ident = name.Text
			return out
		}},

	{Production: `primary → call`,
		Equations: []string{
			`call.env = primary.env`,
			`check call.type ≠ void`,
			`primary.type = call.type`,
			`primary.val = ⊥`,
			`primary.node = call.node`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			c := e.visit(n.Children[0], in)
			if c.typ == types.Void {
				e.errorf(c.node.Pos, "%s returns no value, so it cannot be part of an expression", c.node.Sym.Name)
				c.typ = types.Error
			}
			return c
		}},

	{Production: `primary → "(" expr ")"`, Copy: true,
		Equations: []string{
			`expr.env = primary.env`,
			`primary.type = expr.type`,
			`primary.val = expr.val`,
			`primary.node = expr.node`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn { return e.visit(n.Children[1], in) }},

	{Production: `call → IDENT "(" args ")"`,
		Equations: []string{
			`args.env = call.env`,
			`check lookup(call.env, IDENT.lexeme) is a function whose parameters match args.types`,
			`call.type = lookup(call.env, IDENT.lexeme).result`,
			`call.node = Call(args.nodes)`,
		},
		eval: call},

	{Production: `call → IDENT "(" ")"`,
		Equations: []string{
			`check lookup(call.env, IDENT.lexeme) is a function without parameters`,
			`call.type = lookup(call.env, IDENT.lexeme).result`,
			`call.node = Call()`,
		},
		eval: call},

	{Production: `args → args "," expr`,
		Equations: []string{
			`args₁.env = args.env`,
			`expr.env = args.env`,
			`args.types = args₁.types + expr.type`,
			`args.nodes = args₁.nodes + expr.node`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			a := e.visit(n.Children[0], in)
			x := e.visit(n.Children[2], in)
			return syn{types: append(a.types, x.typ), nodes: append(a.nodes, x.node)}
		}},

	{Production: `args → expr`,
		Equations: []string{
			`expr.env = args.env`,
			`args.types = [expr.type]`,
			`args.nodes = [expr.node]`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			x := e.visit(n.Children[0], in)
			return syn{types: []types.Type{x.typ}, nodes: []*annotated.Node{x.node}}
		}},
}

func typeRule(t types.Type) evalFunc {
	return func(e *evaluator, n *parser.Node, in inh) syn { return syn{typ: t} }
}

// functionSignature is the first pass over a function: its name, result and parameter types.
func functionSignature(e *evaluator, n *parser.Node) {
	name := token(n, 1)
	result := keyword(n.Children[0])
	var params []types.Type
	if len(n.Children) == 6 {
		params = e.paramTypes(n.Children[3])
	}
	e.declareTop(n, &symtab.Symbol{Name: name.Text, Kind: symtab.Function, Type: result, Pos: name.Pos,
		Sig: &types.Signature{Result: result, Params: params}})
}

func function(e *evaluator, n *parser.Node, in inh) syn {
	f := e.decl[n]
	name := token(n, 1)
	e.visit(n.Children[0], inh{})
	scope := e.table.Open(in.env, "function", f, name.Pos)
	var params syn
	if len(n.Children) == 6 {
		params = e.visit(n.Children[3], inh{env: scope})
	}
	body := e.visit(n.Children[len(n.Children)-1], inh{env: scope, fn: f, fresh: false})
	if f.Type != types.Void && !body.returns {
		e.errorf(name.Pos, "%s returns %s, but the end of its body can be reached without a return", f.Name, f.Type)
	}
	node := e.node(annotated.Function, n, append(params.nodes, body.node)...)
	node.Sym, node.Type, node.Scope, node.Returns = f, f.Type, scope, body.returns
	return syn{sigs: []*symtab.Symbol{f}, node: node}
}

func local(e *evaluator, n *parser.Node, in inh) syn {
	t := e.visit(n.Children[0], inh{})
	name := token(n, 1)
	var x *syn
	if len(n.Children) == 5 {
		v := e.visit(n.Children[3], inh{env: in.env})
		x = &v
	}
	typ := t.typ
	switch {
	case typ == types.Void:
		e.errorf(name.Pos, "the local %s cannot be void; a variable is int or bool", name.Text)
		typ = types.Error
	case x != nil && !types.Matches(typ, x.typ):
		e.errorf(name.Pos, "%s is %s, but its initial value is %s", name.Text, typ, x.typ)
	}
	sym := &symtab.Symbol{Name: name.Text, Kind: symtab.Local, Type: typ, Pos: name.Pos, Func: in.fn}
	e.declare(in.env, sym)
	node := e.node(annotated.Local, n)
	if x != nil {
		node.Children = []*annotated.Node{x.node}
	}
	node.Sym, node.Type = sym, typ
	return syn{node: node}
}

func ifRule(e *evaluator, n *parser.Node, in inh) syn {
	c := e.visit(n.Children[2], inh{env: in.env})
	e.condition("if", c)
	branch := inh{env: in.env, fn: in.fn, fresh: true}
	then := e.visit(n.Children[4], branch)
	node := e.node(annotated.If, n, c.node, then.node)
	if len(n.Children) == 7 {
		other := e.visit(n.Children[6], branch)
		node.Children = append(node.Children, other.node)
		node.Returns = then.returns && other.returns
	}
	return syn{returns: node.Returns, node: node}
}

func call(e *evaluator, n *parser.Node, in inh) syn {
	name := token(n, 0)
	var args syn
	if len(n.Children) == 4 {
		args = e.visit(n.Children[2], inh{env: in.env})
	}
	sym := in.env.Lookup(name.Text)
	out := syn{typ: types.Error}
	switch {
	case sym == nil:
		e.errorf(name.Pos, "the function %s is not declared", name.Text)
	case !sym.IsFunction():
		e.errorf(name.Pos, "%s is %s, not a function", name.Text, describeKind(sym))
	default:
		out.typ = sym.Sig.Result
		e.arguments(sym, name.Pos, args)
	}
	out = e.expression(annotated.Call, n, out, args.nodes...)
	out.node.Sym = sym
	out.node.Ident = name.Text
	return out
}

// copyRule is a production whose head passes its environment down to its only child and takes the
// child's type, value and node up.
func copyRule(production, head, child string) *Rule {
	return &Rule{Production: production, Copy: true,
		Equations: []string{
			child + `.env = ` + head + `.env`,
			head + `.type = ` + child + `.type`,
			head + `.val = ` + child + `.val`,
			head + `.node = ` + child + `.node`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn { return e.visit(n.Children[0], in) }}
}

// binaryRule is a production of a binary operator: left is the symbol of its left operand, which is
// the head again for the operators that group to the left, and right the symbol of the right one.
// operand is the type both operands need ("" for == and !=, which take two of the same type), result
// the type of the value.
func binaryRule(production, head, right string, k annotated.Kind, operand, result string) *Rule {
	l, r := head+"₁", right
	if head == "relation" {
		l, r = "sum₁", "sum₂"
	}
	check := `check ` + l + `.type = ` + operand + ` and ` + r + `.type = ` + operand
	if operand == "" {
		check = `check ` + l + `.type = ` + r + `.type`
	}
	eqs := []string{
		l + `.env = ` + head + `.env`,
		r + `.env = ` + head + `.env`,
		check,
	}
	if k == annotated.Div || k == annotated.Mod {
		eqs = append(eqs, `check `+r+`.val ≠ 0`)
	}
	eqs = append(eqs,
		head+`.type = `+result,
		head+`.val = fold(`+k.Operator()+`, `+l+`.val, `+r+`.val)`,
		head+`.node = `+k.String()+`(`+l+`.node, `+r+`.node)`,
	)
	resultType, _ := types.Keyword(result)
	return &Rule{Production: production, Equations: eqs,
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			a := e.visit(n.Children[0], in)
			b := e.visit(n.Children[2], in)
			op := token(n, 1)
			out := syn{typ: resultType}
			ok := e.operands(k, op.Pos, a.typ, b.typ)
			if !ok {
				out.typ = types.Error
			}
			switch {
			case (k == annotated.Div || k == annotated.Mod) && ok && b.known && b.val == 0:
				e.errorf(op.Pos, "division by zero: the right operand of %s is always 0", k.Operator())
				out.typ = types.Error
			case ok && a.known && b.known:
				out.val, out.known = annotated.Fold(k, a.val, b.val)
			}
			return e.expression(k, n, out, a.node, b.node)
		}}
}

// unaryRule is a production of a unary operator, whose operand and result have the type t.
func unaryRule(production string, k annotated.Kind, t types.Type) *Rule {
	return &Rule{Production: production,
		Equations: []string{
			`unary₁.env = unary.env`,
			`check unary₁.type = ` + t.String(),
			`unary.type = ` + t.String(),
			`unary.val = fold(` + k.Operator() + `, unary₁.val)`,
			`unary.node = ` + k.String() + `(unary₁.node)`,
		},
		eval: func(e *evaluator, n *parser.Node, in inh) syn {
			x := e.visit(n.Children[1], in)
			op := token(n, 0)
			out := syn{typ: t}
			ok := types.Matches(t, x.typ)
			if !ok {
				e.errorf(op.Pos, "the operand of %s must be %s, not %s", k.Operator(), t, x.typ)
				out.typ = types.Error
			}
			if x.typ == types.Error {
				out.typ = types.Error
			}
			if ok && x.typ != types.Error && x.known {
				out.val, out.known = annotated.Fold(k, x.val, 0)
			}
			return e.expression(k, n, out, x.node)
		}}
}
