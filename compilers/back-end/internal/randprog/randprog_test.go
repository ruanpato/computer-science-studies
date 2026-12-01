package randprog

import (
	"testing"

	"github.com/ruanpato/computer-science-studies/compilers/semantic-analysis/sema"
)

// The programs are valid Tatu: the semantic analysis accepts every one, and the same seed gives the
// same program.
func TestProgramsAreValid(t *testing.T) {
	for seed := range uint64(300) {
		src := Program(seed, Options{Functions: int(seed % 4), Traps: seed%3 == 0})
		if _, err := sema.Analyse(src, sema.Options{}); err != nil {
			t.Fatalf("seed %d: %v\n%s", seed, err, src)
		}
		if again := Program(seed, Options{Functions: int(seed % 4), Traps: seed%3 == 0}); again != src {
			t.Fatalf("seed %d gave two programs", seed)
		}
	}
}
