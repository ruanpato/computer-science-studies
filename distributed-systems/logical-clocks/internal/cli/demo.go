package cli

import "github.com/ruanpato/computer-science-studies/distributed-systems/logical-clocks/term"

// soup is a small story for the scenes about clocks.
var soup = []string{"do:otter:naps@1", "send:otter:wombat:soup@2+3", "do:tapir:hums@3", "do:wombat:hums@4", "send:wombat:tapir:thanks@6+4", "do:otter:hums@8"}

func withSoup(args ...string) []string { return append(args, soup...) }

var scenes = []term.Scene{
	{
		Title:   "Three processes, two messages",
		Explain: "Each event gets a label and two values. The Lamport clock is one number: one more than all that the process has seen. The vector counts, for each process, the events that this one can know about.",
		Args:    withSoup("timeline"),
		Expect:  []string{"w2 3 [2 2 0]", "t2 5 [2 3 2]", "soup from otter (o2)"},
	},
	{
		Title:   "One order for everybody",
		Explain: "The Lamport values, and the number of the process where two are equal, put all the events into one order, and every process that knows them gets the same one. It respects causes. It is not the order in which things happened.",
		Args:    withSoup("order"),
		Expect:  []string{"✔ no event comes before one of its causes", "pairs are not in the order"},
	},
	{
		Title:   "Before, after, or neither",
		Explain: "The vectors tell for each pair of events whether one could have had an influence on the other. The program works the same out from the messages alone, without the clocks, and compares.",
		Args:    withSoup("relations"),
		Expect:  []string{"8 events, 28 pairs", "✔ the Lamport value grows", "✔ the vectors say"},
	},
	{
		Title:   "Why they are concurrent",
		Explain: "The nap of the otter led to the second event of the tapir, through two messages. The last thing that the otter did has a smaller Lamport value than that event too, and nothing to do with it.",
		Args:    withSoup("relations", "--why", "o3,t2"),
		Expect:  []string{"They are concurrent", "Lamport 3", "Lamport 5"},
	},
	{
		Title:   "The answer before the question",
		Explain: "The otter asks both, and the message to the tapir is slow. The tapir gets the answer of the wombat first. When the question comes at last, its vector [1 0 0] is before the [2 0 2] of the answer, so the tapir knows that the one led to the other.",
		Args:    []string{"timeline", "send:otter:tapir:question@1+20", "send:otter:wombat:question@2+3", "send:wombat:tapir:answer@6+4"},
		Expect:  []string{"w2 4 [2 0 2]", "t1 5 [2 1 2]", "t2 6 [2 2 2]"},
	},
	{
		Title:   "The leader is gone",
		Explain: "The highest process leads and says so from time to time. After a silence, the others ask all those above themselves; who gets no answer leads. Then the highest comes back and takes the lead, without asking.",
		Args:    []string{"election", "crash:5@150", "restart:5@400"},
		Expect:  []string{"p5 crashes", "p4 leads", "p5 starts again", "✔ all that are up follow p5"},
	},
	{
		Title:   "The winner falls before it wins",
		Explain: "The process that answered and took over crashes too. Those that wait for its word wait for a known time, and ask again.",
		Args:    []string{"election", "--processes", "4", "crash:4@150", "crash:3@240"},
		Expect:  []string{"p3 crashes", "p2 leads", "✔ all that are up follow p2"},
	},
	{
		Title:   "On a ring",
		Explain: "Each process writes only to the next one. A number goes round and gives way to higher ones, and only the highest comes back to its owner. A process that does not acknowledge is skipped.",
		Args:    []string{"election", "--algorithm", "ring", "--processes", "4", "crash:4@150"},
		Expect:  []string{"ELECTION for p3", "p3 leads", "✔ all that are up follow p3"},
	},
	{
		Title:   "A limit that is wrong",
		Explain: "The election trusts that no message takes longer than 20 ticks. Here the processes believe in 5. They take slow ones for dead ones, and for some ticks three of them lead at once.",
		Args:    []string{"election", "--processes", "4", "--limit", "5", "crash:4@150"},
		Status:  term.No,
		Expect:  []string{"p3 leads", "p2 leads", "p1 leads", "✘ at 228, p2 took the lead although p3 was up"},
	},
	{
		Title:   "A network in two pieces",
		Explain: "A message that never arrives breaks every limit. Each side of a split has a leader of its own, for as long as it lasts. No timeout helps here: it takes a majority.",
		Args:    []string{"election", "split:1,2,3/4,5@150", "heal@500"},
		Status:  term.No,
		Expect:  []string{"p3 leads", "✘ at 275, p3 took the lead although p5 was up", "✔ all that are up follow p5"},
	},
	{
		Title:   "How many messages?",
		Explain: "When the lowest process notices first, everybody asks everybody above, and the messages grow with the square. The ring takes a number in proportion, and much longer.",
		Args:    []string{"messages"},
		Expect:  []string{"4031 messages", "378 messages"},
	},
	{
		Title:   "A hundred bad days",
		Explain: "Random crashes and restarts, many of them during an election. As long as the limit is right, all that are up follow the highest of them in the end.",
		Args:    []string{"storm", "--runs", "100"},
		Expect:  []string{"✔ where the limit is 20 or more"},
	},
}
