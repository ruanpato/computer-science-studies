// Package samples holds the sample programs of Tatu and what each must print, so that the command finds
// them from any folder.
package samples

import (
	"embed"
	"io/fs"
	"path"
	"strings"
)

//go:embed *.tatu expected/*.txt
var files embed.FS

// Sample is one program with the output it must have.
type Sample struct {
	Name     string // the file name without .tatu
	Source   string
	Expected string // what it prints
	About    string // the first comment of the program
}

// All returns the samples in the order of their names.
func All() []Sample {
	names, err := fs.Glob(files, "*.tatu")
	if err != nil {
		panic(err)
	}
	var out []Sample
	for _, file := range names {
		name := strings.TrimSuffix(file, ".tatu")
		src := read(file)
		first, _, _ := strings.Cut(src, "\n")
		out = append(out, Sample{Name: name, Source: src, Expected: read(path.Join("expected", name+".txt")),
			About: strings.TrimSpace(strings.TrimPrefix(first, "//"))})
	}
	return out
}

// Find returns the sample with a name, written as gcd, gcd.tatu or samples/gcd.tatu.
func Find(name string) (Sample, bool) {
	name = strings.TrimSuffix(strings.TrimPrefix(name, "samples/"), ".tatu")
	for _, s := range All() {
		if s.Name == name {
			return s, true
		}
	}
	return Sample{}, false
}

func read(name string) string {
	data, err := files.ReadFile(name)
	if err != nil {
		panic(err)
	}
	return string(data)
}
