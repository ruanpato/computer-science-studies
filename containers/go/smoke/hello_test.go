package main

import "testing"

func TestGreeting(t *testing.T) {
	if got := greeting("Go"); got != "hello from Go" {
		t.Fatalf("greeting(\"Go\") = %q", got)
	}
}
