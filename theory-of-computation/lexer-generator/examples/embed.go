// Package examples holds the sample specifications and inputs, so that the demonstration runs from any
// folder.
package examples

import "embed"

// Files holds the sample files, at their file names.
//
//go:embed *.lex *.tatu *.txt *.zorg
var Files embed.FS
