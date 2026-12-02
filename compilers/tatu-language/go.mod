module github.com/ruanpato/computer-science-studies/compilers/tatu-language

go 1.27

require (
	github.com/ruanpato/computer-science-studies/compilers/back-end v0.0.0
	github.com/ruanpato/computer-science-studies/compilers/front-end v0.0.0
	github.com/ruanpato/computer-science-studies/compilers/semantic-analysis v0.0.0
	github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator v0.0.0
)

require github.com/ruanpato/computer-science-studies/theory-of-computation/automata v0.0.0 // indirect

replace github.com/ruanpato/computer-science-studies/compilers/back-end => ../back-end

replace github.com/ruanpato/computer-science-studies/compilers/semantic-analysis => ../semantic-analysis

replace github.com/ruanpato/computer-science-studies/compilers/front-end => ../front-end

replace github.com/ruanpato/computer-science-studies/theory-of-computation/lexer-generator => ../../theory-of-computation/lexer-generator

replace github.com/ruanpato/computer-science-studies/theory-of-computation/automata => ../../theory-of-computation/automata
