package chart

import (
	"encoding/xml"
	"io"
	"strings"
	"testing"
)

// The drawing is well-formed, has a line and a name for each series, and a tooltip for each point.
func TestSVG(t *testing.T) {
	c := Chart{Title: "Snacks & naps", XLabel: "burrows", YLabel: "hops", Log2X: true,
		Series: []Series{
			{Name: "mean", Points: []Point{{16, 2.4}, {1024, 5.57}}, Dots: true},
			{Name: "99 %", Points: []Point{{16, 4}, {1024, 9}}, Dots: true},
		},
		Reference: Series{Name: "half the logarithm", Points: []Point{{16, 2}, {1024, 5}}}}
	svg := c.SVG()
	for d := xml.NewDecoder(strings.NewReader(svg)); ; {
		_, err := d.Token()
		if err == io.EOF {
			break
		}
		if err != nil {
			t.Fatal(err)
		}
	}
	for text, n := range map[string]int{"<polyline": 3, "<title>": 4, `class="dot"`: 4, "mean: 5.57 at 1,024": 1, "Snacks &amp; naps": 2, ">64<": 1} {
		if got := strings.Count(svg, text); got != n {
			t.Errorf("%q comes %d times, want %d", text, got, n)
		}
	}
}

// One point is enough for a drawing without a division by zero.
func TestOnePoint(t *testing.T) {
	svg := Chart{Series: []Series{{Name: "one", Points: []Point{{3, 0}}}}}.SVG()
	if strings.Contains(svg, "NaN") || strings.Contains(svg, "Inf") {
		t.Error("a place in the drawing is not a number")
	}
}

func TestNumbers(t *testing.T) {
	for x, want := range map[float64]string{0: "0", 5.5: "5.5", 999: "999", 1000: "1,000", 1234567.25: "1,234,567.25", 0.1: "0.1", 100: "100"} {
		if got := number(x); got != want {
			t.Errorf("%v is %q, want %q", x, got, want)
		}
	}
	for x, want := range map[float64]float64{0: 1, 0.9: 1, 1.2: 2, 3: 5, 7: 10, 12: 20, 480: 500} {
		if got := nice(x); got != want {
			t.Errorf("nice(%v) is %v, want %v", x, got, want)
		}
	}
}
