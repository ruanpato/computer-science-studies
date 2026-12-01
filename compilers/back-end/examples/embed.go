// Package examples holds the sample programs of the back end, so that the demonstration runs from any
// folder. The samples of the front end and of the semantic analysis are in their own examples packages.
package examples

import "embed"

// Files holds the sample programs, at their file names.
//
//go:embed *.tatu
var Files embed.FS
