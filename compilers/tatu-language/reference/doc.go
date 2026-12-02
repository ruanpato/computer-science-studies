// Package reference checks the language reference, in the README of this work in each language, against
// the compiler. The tests read the fenced blocks of the files:
//
//	tatu            a whole program
//	text output     what the program above it prints; a run-time error and an exit status other than 0 follow
//	text errors     the errors that the compiler gives for the program above it
//	text tokens     the token rules, as tatu.lex has them
//	text grammar    the productions, as tatu.grammar has them
//	text            when its first line is $ tatu ..., a command and its output
//
// The other blocks are not checked.
package reference
