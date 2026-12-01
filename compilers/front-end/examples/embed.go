// Package examples holds the sample grammars and programs, so that the demonstration and the Tatu
// parser run from any folder.
package examples

import "embed"

// Files holds the sample files, at their file names.
//
//go:embed *.grammar *.tatu
var Files embed.FS

// TatuGrammar is the text of tatu.grammar.
//
//go:embed tatu.grammar
var TatuGrammar string
