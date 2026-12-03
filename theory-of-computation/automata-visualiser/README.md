**English** · [Português](README.pt-BR.md)

# Finite automata visualiser

A page that draws a finite automaton and reads a word through it, one symbol at a time: after each symbol it marks the
states where the automaton can be, which in a nondeterministic automaton are a set. It reads the text format of the
[finite automata toolkit](../automata/README.md), has its sample automata in a list, and gives the answers that the
toolkit gives.

| | |
|---|---|
| Area | [Theory of computation](../README.md) |
| Language and tools | TypeScript 6 in strict mode, HTML, CSS and SVG, without a framework; tsc, the test runner of Node.js and Chromium; prettier, eslint with typescript-eslint, html-validate and csstree-validator for the checks |
| Runs in | `node` |

The page is in TypeScript because it runs in the browser, where the drawing and the animation are. It needs no network
and no library, and its types are checked by the same compiler that builds it.

## What it asks

Show in a page what a finite automaton does while it reads a word.

- read automata in the text format of the toolkit;
- draw the states and the transitions as SVG, with a layout that the program chooses;
- animate the reading of a word step by step, with the active states marked: a set of them for an NFA;
- a field for the word, and buttons to play, pause, step and reset;
- sample automata in a list;
- a page that works from static hosting, with no code on a server.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run theory-of-computation/automata-visualiser build    # write the page to build/page/
./run theory-of-computation/automata-visualiser test     # build, check the sources and run every test, in Chromium too
./run theory-of-computation/automata-visualiser demo     # play a session in Chromium and print what the page shows
./run theory-of-computation/automata-visualiser shell    # open a shell in the node image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

### Opening the page

The build writes three files: `index.html`, `style.css` and `visualiser.js`, with the samples inside the script. They
are the whole page.

- **From the disk:** open `theory-of-computation/automata-visualiser/build/page/index.html` in a browser. No server is
  needed.
- **From a static host:** copy the three files to any folder of it. The addresses inside the page are relative, so the
  folder can have any name.

The tests open the page in both ways.

### Natively

| System | Requirements | Build, test and run |
|---|---|---|
| Linux | Node.js 24 or newer; TypeScript 6.0.3, for example through `npx`; for the tests of the page and the demo, `chromium-headless-shell` in the `PATH`, or its path in the variable `CHROMIUM` | `npx -p typescript@6.0.3 tsc -p tsconfig.json`, `node scripts/build-page.js`, then open `build/page/index.html`; `node --test "tests/*.test.js"`; `node scripts/demo.js` |
| macOS | the same | the same |
| Windows | the same, in PowerShell | the same |

The commands run from this folder. The whole build, the tests and the demo were run in the container (Node.js 26.13,
TypeScript 6.0.3, Chromium 156). On Windows, with Node.js 24.20 and the build from the container,
`node --test tests/toolkit.test.js tests/layout.test.js tests/parts.test.js` passes; tsc and the tests that need
Chromium were not run natively, and nothing was run on Linux or macOS outside the container.

### Example

Step 3 of the demo reads a word in the ε-NFA of the numbers of planet Zorg. `▸` is the place in the word, and the
states in parentheses are the marked ones:

```text
$ ./run theory-of-computation/automata-visualiser demo
...
== Step 3. A word, step by step, in an ε-NFA: the marked states are a set
   ▸-10.1   (begin) (sign)  int   point   frac 
            Before the first symbol: the start state, begin. By ε-moves, also sign.
   -▸10.1    begin  (sign)  int   point   frac 
            Symbol 1 of 5, -: from begin, sign to sign.
   -1▸0.1    begin   sign  (int)  point   frac 
            Symbol 2 of 5, 1: from sign to int.
   -10▸.1    begin   sign  (int)  point   frac 
            Symbol 3 of 5, 0: from int to int.
   -10.▸1    begin   sign   int  (point)  frac 
            Symbol 4 of 5, .: from int to point.
   -10.1▸    begin   sign   int   point  (frac)
            Symbol 5 of 5, 1: from point to frac. The word “-10.1” is accepted: it can end in frac, which accepts.
   Accepted: the last set has an accepting state.
...
All 8 steps passed.
```

## Using the page

- **Automaton:** choose a sample, or go to "Your own automaton" and type one in the
  [text format](../automata/README.md#the-text-format), open a file, or write a regular expression. The page reads the
  text as it is typed. When there is a mistake it says the line and what is wrong, and keeps the last automaton without
  mistakes on the screen.
- **Word:** type it, or press one of the words to try. Enter in the field plays it.
- **Buttons:** Play goes one symbol per beat, at one of three speeds, and becomes Pause. Back and Step go one symbol,
  and Reset goes to the start.
- **Keyboard:** Tab reaches every control. With the focus on one of the buttons, `→` and `←` go one symbol forwards and
  back, `Home` goes to the start and `End` to the answer.
- **What is marked:** the states where the automaton can be are yellow, the ones that it reached only by ε-moves have a
  dashed outline, the arrows of the last step are thicker, and accepting states have a double outline. The transition
  table under the drawing marks the same states, and a sentence tells the step and, at the end, the reason of the answer.

## Concepts

- **A run is a sequence of sets.** `src/run.ts` keeps the set of states where the automaton can be. One step moves every
  state of the set on the symbol and then takes the ε-closure, and the word is accepted when the last set has an
  accepting state. A DFA is the case in which the set never has more than one state. One step costs $O(|Q|^2)$ for $|Q|$
  states.
- **A drawing in layers.** `src/layout.ts` puts the states in columns by their distance from the start, and orders each
  column by the mean place of the neighbours of each state, which takes crossings away. This is the idea of the layered
  drawings of Sugiyama, Tagawa and Toda.
- **The cheapest curve.** Each arrow chooses among up to 21 curves, and a curve costs more the more it bends, runs over
  states or comes close to other arrows. Each label then chooses among 36 places along its arrow. When something is
  still on top of something else, the drawing is made again with more room between the states. Nothing is random, and
  the width of a text is computed and not asked from the browser, so one automaton always gives the same drawing.
- **A clock that can be changed.** `src/player.ts` holds only the place in the word and whether it is playing, and
  receives its clock from outside: the page gives it the timers of the browser, and the tests a clock that they move.
- **One script from several modules.** tsc writes one ES module per file of `src/` into `build/js`, where the tests
  import them. A browser does not load modules from a `file://` address, so `scripts/build-page.js` joins them into one
  classic script, with each module in a function of its own.

The full explanation is in [Finite automata](../notes/finite-automata.md), with a section on
[drawing an automaton](../notes/finite-automata.md#drawing-an-automaton).

## Tests

```sh
./run theory-of-computation/automata-visualiser test
```

`tests/run-tests.sh` runs after the build and has 9 checks; each passes when its command exits with 0, and shows what
the command printed when it fails:

- `format`, `lint`, `types`, `html` and `css`: prettier, eslint, `tsc --noEmit` in strict mode, html-validate with
  `html-validate:standard`, and csstree-validator find nothing. The rules of eslint refuse `innerHTML` and its
  relatives, so the name of a state is only ever a text;
- `toolkit`: the page against the [recorded answers](../automata/testdata/answers.json) of the toolkit in Go: 235 files
  and 116 expressions, more than half of them with mistakes. It has to give the same automaton, DFA, minimal DFA and states after
  each symbol, or the same message of error. The toolkit keeps that file equal to what it answers, and
  `go test . -update`, in the folder `theory-of-computation/automata`, writes it again;
- `layout`: the geometry of more than 250 drawings (the samples, random automata, expressions, and the DFA and the
  minimal DFA of each), measured apart from the code that draws. No state is on another, no label is on a state or on
  another label, no arrow runs over a state that is not one of its ends, the arrows of a pair of states with moves in
  both directions are apart, loops are large enough to see, and drawing twice gives the same numbers;
- `parts`: the buttons with a clock that the test moves, the sentences of a run, the list of samples, the script that
  joins the modules, and the contrast of the colours in the light and in the dark theme: at least 4.5 to 1 for texts and
  3 to 1 for lines;
- `page`: 19 tests from end to end in Chromium, on a small server inside the container, with the mouse and with the
  keyboard: the page loads from a static host and from the disk, every recorded word of the samples marks the states
  that the toolkit marks, a name that looks like HTML is shown as a name, and whoever prefers less motion gets none.
  They also read what a screen reader finds.

The demo is a test too: it stops with exit status 1 at the first step that does not show what it should.

## Limitations

- The page is in English only.
- It draws up to 40 states and 100 arrows. A larger automaton still runs, in the table and in words, and the command
  `fa dot` of the toolkit writes it for Graphviz. A DFA is built up to 400 states.
- Arrows may cross. The order of the columns and the curves come from rules that look at a few options, not from a
  search for the best drawing, and the states cannot be moved by hand.
- Names of more than 20 characters are shortened in the drawing, and an arrow with many symbols shows ranges and counts
  the rest. The table and the text have all of them.
- The symbols of a word are typed in a field of one line, so a word cannot have a newline, although an automaton can.
- In an expression, a class such as `[a-z]` has up to 1000 symbols. The toolkit has no such limit.
- A file that is not valid UTF-8 is read with a replacement character where it is wrong.
- The page was opened in Chromium only. It was not tried in Firefox, in Safari, on a phone or with a screen reader: the
  tests read the names and the roles that Chromium gives to one.
- `scripts/build-page.js` joins only modules with imports by name from `./<name>.js` and exports of declarations, and
  stops with a message at anything else.

## Beyond the assignment

- **The DFA and the minimal DFA** of any automaton, drawn and run in the same way: choose "The third bit from the end"
  and "as a DFA" to see 4 states become 8.
- **An automaton from a regular expression**, by Thompson's construction, with the same syntax and messages as the
  toolkit: the expression `(a|b)*abb` gives 14 states, and its minimal DFA has 4.
- **The transition table and the text format** of what is drawn, under the drawing.
- **Every step in words**, in a region that screen readers announce, with the reason when a word is rejected.
- **A light and a dark theme**, with their contrast computed by a test, and no transitions for who prefers less motion.
- **A demonstration in a real browser**: `./run theory-of-computation/automata-visualiser demo`.

## References

- MENEZES, P. B. Linguagens formais e autômatos. 5. ed. Bookman, 2008.
- DAVIS, M. D.; SIGAL, R.; WEYUKER, E. J. Computability, Complexity, and Languages. 2. ed. Academic Press, 1994.
- THOMPSON, K. Programming Techniques: Regular expression search algorithm. Communications of the ACM, 11(6), 1968. DOI
  10.1145/363347.363387.
- SUGIYAMA, K.; TAGAWA, S.; TODA, M. Methods for Visual Understanding of Hierarchical System Structures. IEEE
  Transactions on Systems, Man, and Cybernetics, 11(2), 1981. DOI 10.1109/TSMC.1981.4308636.

See the [theory of computation references](../../docs/references/theory-of-computation.md).
