// Package examples holds the sample machines, so that the demonstration runs from any folder.
package examples

import "embed"

// Files holds the sample files, at their file names.
//
//go:embed *.tm diagonal/*.tm
var Files embed.FS

// Universal is the text of universal.tm.
//
//go:embed universal.tm
var Universal string
