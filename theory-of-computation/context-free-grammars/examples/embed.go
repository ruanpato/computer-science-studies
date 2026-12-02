// Package examples holds the sample grammars and automata, so that the demonstration runs from any folder.
package examples

import "embed"

// Files holds the sample files, at their file names.
//
//go:embed *.grammar *.pda
var Files embed.FS
