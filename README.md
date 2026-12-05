**English** · [Português](README.pt-BR.md)

# Computer science studies

Coursework and study projects in computer science: the fundamentals, built and documented. The coursework
was written between 2016 and 2022, during my degree and while training for programming contests, and keeps
its original dates. Everything added since then carries the date it was written. This is a study record.

My coursework and study projects were organised here, and some were redone, improved or recreated, with
the help of AI.

## Contents

| Area | What is here | Languages |
|---|---|---|
| [Algorithms and data structures](algorithms-and-data-structures/) | First C exercise lists and a terminal game; linked lists, stacks, queues, heaps, hashing, sorting, binary search, binary search trees, AVL trees, red-black trees and B-trees, and a domino game on linked lists; graph searches, minimum spanning trees, shortest paths, topological sort, maximum flow and graph colouring, and drawings of the steps of the searches, trees and paths; the analysis of algorithms next to measured sorts; lesson notes and problem lists on advanced programming techniques. | C, C++, Python |
| [Competitive programming](competitive-programming/) | Solutions to URI Online Judge problems, written while training for the ICPC. | C, C++, Pascal, Python |
| [Object-oriented programming](object-oriented-programming/) | Classes and objects, inheritance and interfaces (payroll, publications, a zoo) and a store system. | Java |
| [Web development](web-development/) | First HTML pages, a landing page, a personal page, a form processed in PHP and a front-end project. | HTML, CSS, PHP |
| [Databases](databases/) | A schema, its entity-relationship model and its normal forms, checked against PostgreSQL, and trigger and function exercises. A DBMS simulator: tables in pages with slots, long values out of the row, a B+ tree index, a small SQL and the number of pages that each query reads. A key-value store on an LSM-tree: a log, sorted files that never change, merges and Bloom filters, compared with that B+ tree. A transaction engine: an undo/redo log with checkpoints, tested with a crash at every point, and strict two-phase locking with deadlock detection. Graph algorithms in a graph database, Neo4j, compared with the C++ programs of the graphs area. | SQL, PL/pgSQL, Cypher, C, Python |
| [Software engineering](software-engineering/) | A scheduling system for a veterinary clinic, and its requirements, use cases and test cases as text that a browser can follow. A case study of a project run with Scrum. | PHP, MySQL, JavaScript, Python |
| [Computer organization](computer-organization/) | Circuits of gates for Logisim Evolution, from the truth table through Karnaugh maps: an ASCII to braille converter and a display of seven segments. Digital systems in VHDL: Gray code converters, adders, registers, Moore and Mealy state machines, and a 16-bit processor with an accumulator, its assembler and a game that runs on it. MIPS: Minesweeper in assembly and exercises. RISC-V: exercises and the triangles of the Stirling numbers in assembly, each compared with a C version. A cache simulator that replays the memory accesses of the RISC-V programs, and a five-stage pipeline that runs them. | VHDL, MIPS and RISC-V assembly, C, Java, Perl, Python |
| [Operating systems](operating-systems/) | Concurrency with POSIX threads: deadlock avoidance, the dining philosophers, mutexes and semaphores, iterative averaging and the sleeping barber. Two simulators for the terminal: CPU scheduling with seven policies and Gantt charts, and page replacement with FIFO, LRU, optimal and clock, Belady's anomaly and the working set. A small Unix shell with pipelines, redirections and job control. | C |
| [Computer networks](computer-networks/) | TCP and UDP echo servers and clients and an HTTP client, directly on sockets. A distance-vector routing protocol over UDP: routers that find the cheapest routes, notice a router that stops and pass messages on, tested in whole networks against the shortest paths. | C, Python |
| [Distributed systems](distributed-systems/) | An MQTT 3.1.1 broker from scratch with topic wildcards, QoS 0 and 1, kept sessions, retained messages and wills, compared with Mosquitto; simulated sensors, an edge node that summarises their readings in windows of time, and a dashboard. A distributed hash table in the style of Chord, simulated from a seed: consistent hashing, finger tables, nodes that join, leave and fail, copies of the keys, and charts of the load and of the hops. Logical clocks, Lamport and vector, and the election of a leader, Bully and on a ring, on a simulated network with crashes and partitions. A replicated key-value store on the same network, with a primary and backups or with quorums, and a checker for its histories: old values, lost writes and linearizability. Matrix multiplication and prefix sum in parallel, with OpenMP and with MPI, with the same bits as the sequential programs, and their speedup measured and held against Amdahl's law. | Go, C |
| [Security](security/) | An RSA problem, Huffman coding, a substitution cipher and the attack that breaks it, a test certificate authority with a verifier of its chains, and a tutorial on signing Git commits with GPG keys. | C, JavaScript, Python |
| [Computer graphics](computer-graphics/) | A three.js scene, a bus stop in the desert made of simple shapes, with tests that look at what a browser draws, and study files. A software rasteriser that draws the same scene without a graphics library, from the matrices to the light of each pixel, and shows what each stage knows. A ray tracer that draws it with shadows, mirrors and glass, and compares the two pictures. | JavaScript, C |
| [Mathematics for computing](mathematics-for-computing/) | Computational linear algebra from scratch: Gaussian elimination, LU, QR, least squares and the power method, each compared with NumPy; numerical methods with their measured orders of convergence: root finding, Gauss-Seidel, interpolation, integration and differential equations, compared with SciPy; discrete mathematics: counting, recurrences, Stirling numbers, induction and modular arithmetic, up to a small RSA; each with a command-line tool. | Python |
| [Probability and statistics](probability-and-statistics/) | A binomial distribution calculator in C, in Fortran and as a web page, checked with the same cases. Simulations from uniform numbers: the Poisson, the normal and the exponential, the central limit theorem, Monte Carlo estimates, the coverage of confidence intervals, and the errors and the power of the z and t tests. Randomised algorithms: quicksort, the Miller-Rabin test, a Bloom filter and reservoir sampling. Queues simulated event by event, compared with the formulas of M/M/1, M/M/c and M/G/1. | C, Fortran, TypeScript, Python |
| [Programming languages](programming-languages/) | Functional programming exercises, and an interpreter of a subset of Scheme, with lexical scope, closures, proper tail calls, a library in Scheme itself and a session that shows errors and environments, and a mini-Prolog, with unification, backtracking, the cut, negation as failure and the resolution tree of a query. | Haskell, Scheme, Prolog |
| [Theory of computation](theory-of-computation/) | A finite automata toolkit: DFAs, NFAs and ε-NFAs, the subset construction, minimisation, closure operations and Thompson's construction from regular expressions, with a command-line tool, and a page that draws the automata and animates the reading of a word; a lexical analyser generator that builds one minimal DFA from token rules and writes the lexer of Tatu, the language of the compiler track; a toolkit for context-free grammars and pushdown automata, with the removal of left recursion, Chomsky normal form and the CYK algorithm; a simulator of Turing machines, with a universal machine and a text on decidability and the halting problem; a DPLL SAT solver with reductions from SAT to 3-SAT, clique and vertex cover that also bring the solutions back; and exercises solved step by step, checked with those tools. | Go, TypeScript |
| [Compilers](compilers/) | The front end of the compiler of Tatu: grammar files, FIRST and FOLLOW, the canonical collection of LR(0) item sets, the SLR(1) table with its conflicts, LALR(1) and canonical LR(1) for comparison, and a parser that takes its tokens from the generated lexer and builds the syntax tree; and the semantic analysis: a translation scheme with synthesised and inherited attributes, a symbol table with nested scopes, type checking with errors at line and column, and the annotated syntax tree, with an interpreter that runs it; and the back end: three-address code, four optimisation passes that can be turned off, and RISC-V assembly with stack frames, the calling convention and register allocation by linear scan, run in RARS, compared with the interpreter and traced for the cache simulator; and the reference of Tatu, with sample programs and a comparison of compiled code with RISC-V written by hand. Each part has a command-line tool. | Go |
| [Artificial intelligence](artificial-intelligence/) | Neural networks from scratch in NumPy: a sigmoid neuron, gradient descent, a multilayer perceptron with backpropagation, gradient checking and a weight-for-weight comparison with scikit-learn. Bayesian networks: exact inference by enumeration and by variable elimination, and sampling by rejection, by likelihood weighting and by Gibbs, with the errors of each one. Breadth-first search and A* with admissible heuristics on the board of the minesweeper, and minimax with alpha-beta pruning on dominoes, with a game to play in the terminal. An expert system shell: rules in plain text, forward and backward chaining, and answers to how and why. A fuzzy controller with Mamdani inference, its exact centroid and a simulated fan. A STRIPS planner for the blocks world and two others, with its plans checked apart from the search. | Python |
| [Machine learning](machine-learning/) | Preprocessing of the CBC news collection about COVID-19: the CSV described and cleaned of a malformed row and repeated articles, tokens with their kinds, the stopwords of scikit-learn, lemmas by WordNet's morphy compared with NLTK, the vocabulary after each step and a manual check, written as JSON Lines for topic extraction, with a command-line tool. The topics of that collection: bigrams, latent Dirichlet allocation by a Gibbs sampler, the number of topics chosen by coherence, labels written by hand, a comparison with NMF, topics per week and an interactive map. The Titanic competition on Kaggle: features from the passenger list, eight models compared by stratified cross-validation in scikit-learn pipelines with fixed seeds, a nested search, the submission file checked against its format, a log of submissions and the notebook for Kaggle. Notes on supervised and unsupervised learning, whose worked examples run on the code of the repository. | Python |
| [Information retrieval](information-retrieval/) | An inverted index for Portuguese: tokens with the pronouns attached to verbs, stopwords, the RSLP stemmer compared with NLTK, positional posting lists in variable-byte and Elias gamma codes, a documented format on disk, and word and phrase lookup checked against a linear scan. Boolean retrieval, TF-IDF with cosine similarity and BM25 on that index, measured with precision, recall, MAP and nDCG on the 150 queries of the JurisTCU collection, with a sweep of the parameters of BM25 and a search prompt that marks the matches and explains a score. A search over the headlines of the news scraper, which answers while the query is typed and puts together the headlines that tell the same news. | Python |
| [Metaheuristics](metaheuristics/) | Search heuristics for the travelling salesman problem on TSPLIB instances: random search, nearest neighbour, local search, tabu search, simulated annealing, ant colonies, an evolutionary algorithm and a memetic one, with one interface and one budget of cost computations, compared over many runs, with the exact solution of small instances, a lower bound and tours drawn in the terminal; and a statistical comparison of them, by rank tests with corrections, effect sizes and charts. Linear and integer programming in exact fractions: the simplex method with every tableau, branch and bound, a proof with each answer, and the same programs in HiGHS. | C++, Python |
| [Self-study](self-study/) | Small implementations, a first REST API and classical machine learning, written while learning. | Python, C |

## Timeline

| Year | Written that year |
|---|---|
| 2016 | Programming fundamentals, data structures, digital systems, competitive programming |
| 2017 | Data structures, object-oriented programming, web development, databases, competitive programming |
| 2018 | Data structures, object-oriented programming, MIPS, databases, competitive programming |
| 2019 | Advanced programming techniques, graphs, data structures, programming fundamentals, MIPS, databases, software engineering, computer graphics, competitive programming, self-study |
| 2020 | Operating systems, MIPS, self-study |
| 2021 | Operating systems, security |
| 2022 | Computer networks, probability and statistics, programming languages |
| 2026 | The repository is organised by subject, and new work arrives in waves: see the [milestones](https://github.com/ruanpato/computer-science-studies/milestones) |

## Running the code

Every work runs in a container, with Docker or Podman, through one command at the root:

```sh
./run <folder> test     # build the work and run its tests
./run <folder> run      # run the program
./run <folder> demo     # play a scripted session, without input
./run --list            # every work and its toolchain
./run --all test        # test every work and print a summary
./run --changed test    # test only the works that your changes affect
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. `./run --help` lists every command, and
[docs/conventions.md](docs/conventions.md) describes the `work.toml` file of a work.

[docs/running.md](docs/running.md) covers installing Docker or Podman on Linux, macOS and Windows, the
first run and the clean-up.

## Tags

| Tag | What it marks |
|---|---|
| `coursework-2016` … `coursework-2022` | The repository at the end of each year of coursework |
| [`coursework-complete`](https://github.com/ruanpato/computer-science-studies/tree/coursework-complete) | The coursework as written between 2016 and 2022 |
| `wave-0` … `wave-3` | The end of each wave of work |

## Conventions

Names, file layout, code style by language and commit messages are described in
[docs/conventions.md](docs/conventions.md). Commit messages follow
[Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).

## Licences

- Code: MIT License, in [LICENSE](LICENSE).
- Text (READMEs, notes and other documentation): CC BY 4.0, in [LICENSE-docs](LICENSE-docs).
- A folder that carries its own `LICENSE` keeps it.
