// Package examples holds the sample programs of the semantic analysis, so that the demonstration runs
// from any folder. The samples of the front end are in its own examples package.
package examples

import "embed"

// Files holds the sample programs, at their file names.
//
//go:embed *.tatu
var Files embed.FS
