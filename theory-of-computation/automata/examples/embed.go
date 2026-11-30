// Package examples holds the sample automata, so that the demonstration runs from any folder.
package examples

import "embed"

// Files holds the sample automata, at their file names.
//
//go:embed *.fa
var Files embed.FS
