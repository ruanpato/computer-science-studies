module github.com/ruanpato/computer-science-studies/theory-of-computation/exercises

go 1.27

require (
	github.com/ruanpato/computer-science-studies/theory-of-computation/automata v0.0.0
	github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars v0.0.0
	github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines v0.0.0
)

require (
	github.com/ruanpato/computer-science-studies/compilers/front-end v0.0.0 // indirect
	github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator v0.0.0 // indirect
)

replace (
	github.com/ruanpato/computer-science-studies/compilers/front-end => ../../compilers/front-end
	github.com/ruanpato/computer-science-studies/theory-of-computation/automata => ../automata
	github.com/ruanpato/computer-science-studies/theory-of-computation/context-free-grammars => ../context-free-grammars
	github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator => ../lexer-generator
	github.com/ruanpato/computer-science-studies/theory-of-computation/turing-machines => ../turing-machines
)
