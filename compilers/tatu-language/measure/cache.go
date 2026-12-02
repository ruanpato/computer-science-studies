package measure

import (
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
)

// Hits counts the accesses of one kind that a cache found.
type Hits struct{ Accesses, Hits int }

// Misses is how many it did not.
func (h Hits) Misses() int { return h.Accesses - h.Hits }

// Rate is the hit rate in percent, as the cache simulator writes it.
func (h Hits) Rate() string {
	if h.Accesses == 0 {
		return "-"
	}
	return fmt.Sprintf("%.2f %%", 100*float64(h.Hits)/float64(h.Accesses))
}

// CacheRun is one trace replayed in one cache.
type CacheRun struct {
	Size    int // bytes of the cache
	Fetches Hits
	Data    Hits // reads and writes
	Total   Hits
}

// CacheSizes are the caches of the comparison: the default of the simulator, 1 KiB with four ways, blocks
// of 16 bytes and LRU, and four smaller ones, down to a single set.
var CacheSizes = []int{64, 128, 256, 512, 1024}

var accessRow = regexp.MustCompile(`(?m)^  (fetches \(I\)|reads \(R\)|writes \(W\)|total) +(\d+) +(\d+) +(\d+) `)

// Replay runs the cache simulator of computer-organization over a trace, with a cache of size bytes.
func Replay(root, trace string, size int) (CacheRun, error) {
	abs, err := filepath.Abs(trace)
	if err != nil {
		return CacheRun{}, err
	}
	cmd := exec.Command("python3", "-m", "cachesim", "run", abs, "--cache-size", strconv.Itoa(size), "--sets", "none", "--no-color")
	cmd.Dir = filepath.Join(root, "computer-organization", "cache-simulator")
	cmd.Env = append(os.Environ(), "PYTHONDONTWRITEBYTECODE=1")
	out, err := cmd.CombinedOutput()
	if err != nil {
		return CacheRun{}, fmt.Errorf("the cache simulator failed: %v\n%s", err, out)
	}
	return parseReplay(string(out), size)
}

func parseReplay(out string, size int) (CacheRun, error) {
	run := CacheRun{Size: size}
	rows := accessRow.FindAllStringSubmatch(out, -1)
	if len(rows) != 4 {
		return run, fmt.Errorf("the cache simulator did not print the four rows of accesses:\n%s", out)
	}
	for _, r := range rows {
		count, _ := strconv.Atoi(r[2])
		hits, _ := strconv.Atoi(r[3])
		h := Hits{count, hits}
		switch {
		case strings.HasPrefix(r[1], "fetches"):
			run.Fetches = h
		case r[1] == "total":
			run.Total = h
		default:
			run.Data.Accesses += count
			run.Data.Hits += hits
		}
	}
	return run, nil
}
