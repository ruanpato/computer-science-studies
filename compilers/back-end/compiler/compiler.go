// Package compiler puts the stages of the Tatu compiler together: the front end and the semantic
// analysis of the works before this one, then three-address code, the optimiser and RISC-V.
package compiler

import (
	"github.com/ruanpato/computer-science-studies/compilers/back-end/opt"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/riscv"
	"github.com/ruanpato/computer-science-studies/compilers/back-end/tac"
	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
)

// Options choose the optimisations and the registers.
type Options struct {
	Passes    []opt.Pass // the passes of the optimiser; none turns it off
	Registers int        // how many registers the allocator may use, from 0 to 14
	Comments  bool       // write the three-address code as comments in the assembly
}

// Default is every optimisation, every register and the comments.
func Default() Options {
	return Options{Passes: opt.All, Registers: len(riscv.Allocatable), Comments: true}
}

// Result holds every stage of one compilation.
type Result struct {
	Sema      *sema.Result
	Generated *tac.Program // the three-address code as the tree gives it
	Optimised *tac.Program // after the passes; the same as Generated when there are none
	Report    *opt.Report
	Asm       *riscv.Asm
}

// Compile compiles a Tatu program. Its errors are those of the front end, of the semantic analysis
// (sema.Errors) and of the back end.
func Compile(src string, o Options) (*Result, error) {
	s, err := sema.Analyse(src, sema.Options{})
	if err != nil {
		return nil, err
	}
	r := &Result{Sema: s, Generated: tac.Generate(s.Tree)}
	r.Optimised = r.Generated.Clone()
	r.Report = opt.Optimise(r.Optimised, o.Passes)
	r.Asm, err = riscv.Generate(r.Optimised, riscv.Options{Registers: o.Registers, Comments: o.Comments})
	if err != nil {
		return nil, err
	}
	return r, nil
}
