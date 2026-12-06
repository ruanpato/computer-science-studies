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
| [Algorithms and data structures](algorithms-and-data-structures/) | First programs in C and two terminal games. Lists, trees, heaps, hashing, sorting and graphs, with drawings of the steps of the algorithms, their analysis next to measured times, and solved problem lists on advanced programming techniques. | C, C++, Python |
| [Competitive programming](competitive-programming/) | Solutions to URI Online Judge problems, written while training for the ICPC, and an index of them by technique. | C, C++, Pascal, Python |
| [Object-oriented programming](object-oriented-programming/) | Classes and objects, inheritance and interfaces (payroll, publications, a zoo) and a store system. | Java |
| [Web development](web-development/) | First HTML pages, a landing page, a personal page, a form processed in PHP and a front-end project. | HTML, CSS, PHP |
| [Databases](databases/) | A schema with its entity-relationship model and normal forms, triggers and functions. From scratch: a small DBMS with a B+ tree, a key-value store on an LSM-tree, and a transaction engine. Graph algorithms in Neo4j. | SQL, PL/pgSQL, Cypher, C, Python |
| [Software engineering](software-engineering/) | A scheduling system for a veterinary clinic, and its requirements, use cases and test cases as text that a browser can follow. A case study of a project run with Scrum. | PHP, MySQL, JavaScript, Python |
| [Computer organization](computer-organization/) | Logic circuits, digital systems in VHDL, and a 16-bit processor with a game that runs on it. Programs in MIPS and RISC-V assembly, a cache simulator and a five-stage pipeline. | VHDL, MIPS and RISC-V assembly, C, Java, Perl, Python |
| [Operating systems](operating-systems/) | Concurrency with POSIX threads, simulators of CPU scheduling and page replacement, and a small Unix shell. | C |
| [Computer networks](computer-networks/) | Echo servers and clients and an HTTP client, directly on sockets, and a distance-vector routing protocol over UDP. | C, Python |
| [Distributed systems](distributed-systems/) | An MQTT broker from scratch, a distributed hash table in the style of Chord, logical clocks and leader election, a replicated key-value store, and parallel programs with OpenMP and MPI. | Go, C |
| [Security](security/) | An RSA problem, Huffman coding, a substitution cipher and the attack that breaks it, a test certificate authority, and a tutorial on signing Git commits with GPG keys. | C, JavaScript, Python |
| [Computer graphics](computer-graphics/) | A bus stop in the desert, drawn three times: in the browser with three.js, and in C, without a graphics library, by a rasteriser and by a ray tracer. | JavaScript, C |
| [Mathematics for computing](mathematics-for-computing/) | Linear algebra, numerical methods and discrete mathematics from scratch, with command-line tools. The first two are compared with NumPy and SciPy. | Python |
| [Probability and statistics](probability-and-statistics/) | A binomial distribution calculator in C, in Fortran and as a web page. Simulations, randomised algorithms and queues, compared with the theory. | C, Fortran, TypeScript, Python |
| [Programming languages](programming-languages/) | Functional programming exercises, an interpreter of a subset of Scheme, and a small Prolog. | Haskell, Scheme, Prolog |
| [Theory of computation](theory-of-computation/) | Toolkits for finite automata, context-free grammars and Turing machines, and a page that animates the automata. A lexical analyser generator, a SAT solver, and exercises solved step by step. | Go, TypeScript |
| [Compilers](compilers/) | A compiler for Tatu, a small language of this repository: parsing, semantic analysis, optimisation and RISC-V assembly, with the reference of the language. | Go |
| [Artificial intelligence](artificial-intelligence/) | Neural networks from scratch, Bayesian networks, search and game playing, an expert system shell, a fuzzy controller and a STRIPS planner. | Python |
| [Machine learning](machine-learning/) | A collection of news about COVID-19, cleaned and sorted into topics, and the Titanic competition on Kaggle. Notes on supervised and unsupervised learning. | Python |
| [Information retrieval](information-retrieval/) | An inverted index for Portuguese, three models of retrieval measured on a public collection, and a search over news headlines that answers while the query is typed. | Python |
| [Metaheuristics](metaheuristics/) | Search heuristics for the travelling salesman problem, compared with statistical tests. Linear and integer programming in exact fractions. | C++, Python |
| [Self-study](self-study/) | Small programs and a first REST API. Studies of classical machine learning, of Bayesian statistics and Markov chains, of language models up to a small transformer, and of speech. | Python, C |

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
| 2026 | The repository organised by subject, and new works, in four waves: see the [milestones](https://github.com/ruanpato/computer-science-studies/milestones?state=closed) |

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

Some works also run in a browser, with nothing to install: the
[site of the repository on GitHub Pages](https://ruanpato.com/computer-science-studies/) shows the bus stop in
three.js, the finite automata visualiser, the binomial calculator, the support vector machines, the central
limit theorem and the drawings of graph algorithms. [pages/](pages/) builds it.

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
