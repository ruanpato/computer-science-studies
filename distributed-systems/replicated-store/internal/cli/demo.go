package cli

import (
	"strings"

	"github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/term"
)

// The stories of the scenes.
const (
	apart  = "split:alice,r1/bob,r2,r3@5 write:alice:x=soup@10 read:bob:x@40 heal@60"
	halves = "write:alice:x=tea@10 write:alice:x=soup@50 split:alice,r1/bob,carol,r2,r3@62 crash:alice@64 split:bob,r1,r2/carol,r3@70 read:bob:x@80 split:carol,r2,r3/bob,r1@105 read:carol:x@110"
	alone  = "split:alice,r3/bob,r1,r2@50 write:alice:x=soup@60 crash:r3@80 heal@90 read:bob:x@300 write:bob:x=tea@400"
)

func with(flags, events string) []string { return strings.Fields(flags + " " + events) }

var scenes = []term.Scene{
	{
		Title:   "Three copies and two votes",
		Explain: "Alice asks all three replicas for the version that they have, and the answers of two are enough. Then she sends them the next version, and two who have it are enough. Bob reads from two, takes the newer answer, and must meet one of those that alice has written to.",
		Args:    with("run --log", "write:alice:x=soup@10 read:bob:x@40"),
		Expect:  []string{"alice sends PUT x=soup v1 to r1, r2, r3", "bob has read x: soup", "✔ linearizable"},
	},
	{
		Title:   "One vote: an old value",
		Explain: "The network splits. With R = 1 and W = 1 both sides go on as if nothing had happened, and bob reads nothing after alice has written. The check knows only what the clients did and saw, and when.",
		Args:    with("run --r 1 --w 1", apart),
		Status:  term.No,
		Expect:  []string{"✘ a read gave an old value", "bob read x: nothing (40 to 50), after alice wrote x=soup (10 to 30)"},
	},
	{
		Title:   "Two votes: no answer instead of an old one",
		Explain: "The same events with R = 2 and W = 2. Alice can only reach one replica, and has no answer before her patience ends. Bob still reads nothing, and now he is right. The auditor finds that the soup came through after the split, which alice will never know.",
		Args:    with("run --r 2 --w 2", apart),
		Expect:  []string{"0 of 1 writes and 1 of 1 reads", "✔ no read gave an old value", "✔ linearizable"},
	},
	{
		Title:   "A write that only half happened",
		Explain: "R + W > N is not the whole story. Alice writes soup, and goes down when one replica has it. Bob asks that one and another, and reads soup. Carol asks the two others, later, and reads tea. No single read missed a write that was done, and yet no order of the operations explains both.",
		Args:    with("run --r 2 --w 2", halves),
		Status:  term.No,
		Expect:  []string{"✔ no read gave an old value", "✔ no write is lost", "✘ not linearizable: no order of these 4 operations"},
	},
	{
		Title:   "A read that writes",
		Explain: "The same events once more. Now bob brings the soup to a second replica before he tells anybody, and so carol finds it.",
		Args:    with("run --r 2 --w 2 --write-back", halves),
		Expect:  []string{"carol reads x: soup", "✔ linearizable"},
	},
	{
		Title:   "A primary that does not wait",
		Explain: "The primary is r3, the highest replica. It answers alice at once, and goes down before the backups have her soup. The Bully election makes r2 the primary, and there bob finds nothing. He writes tea, and has an answer too. When r3 comes back, both have version 1, the soup of r3 wins, and the tea is gone.",
		Args:    with("run --store async", alone),
		Status:  term.No,
		Expect:  []string{"✘ a read gave an old value", "✘ a write is lost", "after bob wrote x=tea"},
	},
	{
		Title:   "A primary that waits for everybody",
		Explain: "The same events. Nobody gets an answer for a write while a backup is missing, and so nobody can miss a write that had one.",
		Args:    with("run --store sync", alone),
		Expect:  []string{"0 of 2 writes and 1 of 1 reads", "✔ no read gave an old value", "✔ no write is lost"},
	},
	{
		Title:   "Versions from clocks",
		Explain: "R + W > N also needs versions that grow from one write to the next. Here the version is the time on the clock of the client, and the clock of bob is 80 ticks slow. His soup looks older than the tea, although he wrote it later, and every replica throws it away.",
		Args:    with("run --clocks --skew 80", "write:alice:x=tea@100 write:bob:x=soup@150 read:carol:x@200"),
		Status:  term.No,
		Expect:  []string{"carol read x: tea", "after bob wrote x=soup", "✘ a write is lost"},
	},
	{
		Title:   "A history of your own",
		Explain: "The check needs no store. Here soup and tea are written at the same time, so either may be the last one. But once carol has read soup after tea, dave cannot go back to tea.",
		Args:    with("check", "alice:x=tea@10-40 bob:x=soup@15-35 carol:x?tea@20-30 carol:x?soup@45-50 dave:x?tea@55-60"),
		Status:  term.No,
		Expect:  []string{"✔ no read gave an old value", "✘ not linearizable"},
	},
	{
		Title:   "Every R and W",
		Explain: "Random runs with crashes and splits for each choice. Where R + W > N there is not one old value and not one lost write. Where it is not, there are many.",
		Args:    with("sweep --runs 40", ""),
		Expect:  []string{"✔ where R + W > 3, 0 old values and lost writes"},
	},
	{
		Title:   "What each store costs",
		Explain: "A store that always answers has old values and loses writes. One that never does has to say no at times, and the one that waits for all its copies says it most.",
		Args:    with("compare --runs 40", ""),
		Expect:  []string{"primary, sync, reads there", "quorums, R=2 W=2, write-back"},
	},
}
