// Package examples holds the sample instances, so that the demonstration runs from any folder.
package examples

import "embed"

// Files holds the sample files, at their file names.
//
//go:embed *.cnf *.col *.sudoku
var Files embed.FS
