**English** · [Português](README.pt-BR.md)

# Graph algorithms in a graph database

The graph files of the C++ programs of this repository, loaded in [Neo4j](https://neo4j.com/docs/), a database whose rows are
nodes and relationships. Queries in its language, Cypher, find shortest paths, connected components and the most central
vertices, and a program compares every answer with the one of the C++ programs. It shows which of those questions the
database answers by itself, which ones take an algorithm written in Cypher, and what each one costs.

| | |
|---|---|
| Area | [Databases](../README.md) |
| Language and tools | Cypher 25, Python 3 with its standard library, Make |
| Runs in | `c-cpp`, with the `neo4j` service |

## What it asks

Put the graphs of the graphs area in a graph database and ask there what the programs of that area compute.

- **Loading** the graph files as nodes and relationships, into a Neo4j that one command starts.
- **Queries in Cypher** for shortest paths, connected components and a centrality measure.
- **A comparison** with the C++ programs on the same graphs, which fails when a cost or a component is different.
- **What the database does** for each query, next to the algorithm that does the same.

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup). The first command
starts Neo4j, which takes about half a minute, and it stays up for the next ones.

```sh
./run databases/graph-database test     # build the C++ programs and run the tests
./run databases/graph-database demo     # play a scripted session, without input
./run databases/graph-database run      # the help of the program
./run databases/graph-database run compare
./run databases/graph-database shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments. The names of the files start from the folder of the work,
which is where the program runs.

### Load, query and remove

```sh
./run databases/graph-database run load ../../algorithms-and-data-structures/graphs/shortest-paths/graphs/bread-round.graph
./run databases/graph-database run path ../../algorithms-and-data-structures/graphs/shortest-paths/graphs/bread-round.graph Bakery --cypher
docker compose --profile neo4j exec neo4j cypher-shell -u neo4j -p study-local-only "MATCH (v:BreadRound) RETURN v"
./run databases/graph-database run remove --all
```

The first command gives the graph the label `BreadRound`, from the name of the file. The third one opens the shell of Neo4j
on it, and without the query between quotation marks it waits for yours. The last one takes out what this program has loaded,
and nothing else. With Podman, write `podman` in the place of `docker`.

The data stays in a volume when Neo4j stops. To stop it, to remove its container, and to remove its data too:

```sh
docker compose --profile neo4j stop neo4j
docker compose --profile neo4j rm --force neo4j
docker volume rm computer-science-studies_neo4j-data
```

`./run --stop-services` and `./run --reset-services` do the same for every service of the repository. The user and the
password are the local, throwaway ones of [compose.yaml](../../compose.yaml).

### Natively

It needs a Neo4j server (2026.10.2 Community was tested) whose HTTP port, 7474, answers on this machine, and its address,
user and password in `NEO4J_URL`, `NEO4J_USER` and `NEO4J_PASSWORD`. In `databases/graph-database`:

| System | Requirements | Build and run |
|---|---|---|
| Linux | `gcc`, `g++`, `make` and Python 3.10 or newer from the package manager | `make && NEO4J_URL=http://localhost:7474 python3 -m graphdb compare` |
| macOS | Xcode Command Line Tools (`xcode-select --install`) and Python 3.10 or newer | the same |
| Windows | WSL, with the Linux requirements | the same |

These commands were checked on Linux, inside the container and with the server of the service, and not on macOS, on Windows
or with an installed server. `make` compiles the programs of
[shortest-paths](../../algorithms-and-data-structures/graphs/shortest-paths/README.md) and
[flow-and-colouring](../../algorithms-and-data-structures/graphs/flow-and-colouring/README.md), so it needs the whole
repository and not only this folder.

### Commands

| Command | What it does |
|---|---|
| `load <file> ...` | puts graphs in the database, each one in the place of the one with the same label |
| `list` | the graphs that are there |
| `remove <file> ...`, `remove --all` | takes graphs out |
| `path <file> <from> [<to>]` | the path with the fewest edges and the one with the lowest cost, or the costs from one vertex to all that it reaches |
| `components <file>` | the connected components |
| `closeness <file>` | the vertices from the most to the least central |
| `compare [<file> ...]` | every question to the database and to the C++ programs; without files, on twelve graphs of the graphs area |
| `times [<vertices> ...]` | how long the queries and the C++ program take on random graphs |

- `path`, `components` and `closeness` need the graph to be loaded. `--cypher` shows the query before its answer, and
  `--plan` the operators that the database chose for it.
- `compare` and `times` load graphs with labels of their own and remove them in the end, so they do not touch the ones you
  loaded.
- `--prefix <word>` puts a word in front of the label, to keep two copies of a graph.
- `--no-color` and the `NO_COLOR` variable turn the colours of the terminal off.

The program ends with 0 when there is an answer, with 1 when there is none, because there is no path or the two sides differ,
and with 2 when the command, the file or the database is wrong.

### Example

```text
$ ./run databases/graph-database run load ../../algorithms-and-data-structures/graphs/shortest-paths/graphs/bread-round.graph
BreadRound: 8 vertices and 12 edges, undirected
$ ./run databases/graph-database run path ../../algorithms-and-data-structures/graphs/shortest-paths/graphs/bread-round.graph Bakery
  to           fewest edges  lowest cost  its last edge
  Bakery                  0            0  -
  Square                  1            3  Bridge -> Square
  Bridge                  1            2  Bakery -> Bridge
  Mill                    2            9  Square -> Mill
  Castle                  2            8  Square -> Castle
  Swamp                   3           10  Castle -> Swamp
  Dragon-Cave             3           13  Swamp -> Dragon-Cave
$ ./run databases/graph-database run compare
  graph             vertices  edges  fewest edges  costs  every path  components  closeness  colouring  flow
  bread-round              8     12  same          same   same        same        same       -          -
  dragon-tea              12     11  same          same   -           same        same       same       same
  goblin-market            7      7  same          same   -           same        same       same       -
  permit-office            5      5  same          same   same        same        same       same       same
  wizard-errands           5      7  same          same   same        same        same       same       -
  kingdoms                 8     12  same          same   same        same        same       same       -
  masked-ball              8     12  same          same   same        same        same       same       -
  quest-board             15     14  same          same   -           same        same       same       -
  soup-pipes               7     13  same          same   same        same        same       -          same
  wizard-camp              7     10  same          same   same        same        same       same       -
  two-components           5      4  same          same   same        same        same       same       -
  case_0_adjacency         7     11  same          same   same        same        same       same       -

The database and the C++ programs give the same answers. A - is a question that the graph does not have.
```

## The graph in the database

Each vertex is a node with two labels: `StudyGraph`, which marks what this program creates, and the one of its graph. Each
edge is a relationship of type `EDGE`. The three roads out of the bakery and the bridge of the
[bread round](../../algorithms-and-data-structures/graphs/shortest-paths/graphs/bread-round.graph), drawn and in Cypher:

```mermaid
graph LR
    Bakery((Bakery)) -- "EDGE, weight: 4" --> Square((Square))
    Bakery -- "EDGE, weight: 2" --> Bridge((Bridge))
    Bridge -- "EDGE, weight: 1" --> Square
```

```cypher
CREATE (bakery:StudyGraph:BreadRound {number: 0, name: 'Bakery'}),
       (square:StudyGraph:BreadRound {number: 1, name: 'Square'}),
       (bridge:StudyGraph:BreadRound {number: 2, name: 'Bridge'}),
       (bakery)-[:EDGE {number: 0, weight: 4}]->(square),
       (bakery)-[:EDGE {number: 1, weight: 2}]->(bridge),
       (bridge)-[:EDGE {number: 2, weight: 1}]->(square)
```

The program sends the vertices and the edges as parameters of two statements,
[load-vertices.cypher](queries/load-vertices.cypher) and [load-edges.cypher](queries/load-edges.cypher). Before them it
creates a constraint, that no two vertices of a graph have the same name, and the index that comes with the constraint finds
the ends of each edge. The files themselves are read by the C++ program, with `shortest_paths convert`, so the lists of edges
and the matrices both work, and no second reader has to agree with the first.

**Directions.** A relationship always has a direction, and a pattern can ignore it. An undirected graph has one relationship
for each edge, in the direction of the file, and its queries have no arrowheads: `-[:EDGE]-` where a directed graph has
`-[:EDGE]->`.

**One database for everything.** Neo4j Community has a single database besides the one of the system. The label of each graph
keeps the graphs apart, and the program refuses to load over nodes that it did not create.

## The queries and their algorithms

The files of [queries/](queries/) are written for a directed graph with the label `Graph`; the program puts in the label of
the graph and, for an undirected one, takes the arrowheads away. $V$ is the number of vertices and $E$ the number of edges.

| Question | Query | The algorithm in C++ | What the database does on its side |
|---|---|---|---|
| the fewest edges | [fewest-edges](queries/fewest-edges.cypher), [one-path](queries/one-path.cypher) | Dijkstra or Floyd-Warshall, with every weight 1 | a breadth-first search, by itself: `ANY SHORTEST` asks for it |
| the lowest cost | [cheapest-by-rounds](queries/cheapest-by-rounds.cypher) | [Bellman-Ford](../../algorithms-and-data-structures/graphs/shortest-paths/src/shortest_paths.h) | what the query says: it has no search by cost, so the rounds are in the query |
| the lowest cost | [cheapest-by-trying](queries/cheapest-by-trying.cypher) | none | goes through every path that repeats no vertex |
| the components | [components](queries/components.cypher) | the pairs with a path, by Floyd-Warshall | a breadth-first search from each vertex |
| how central a vertex is | [closeness](queries/closeness.cypher) | the sum from the costs of Floyd-Warshall, with every weight 1 | a breadth-first search from each vertex, and a sum |
| is it a colouring? | [same-colour](queries/same-colour.cypher) | [DSATUR](../../algorithms-and-data-structures/graphs/flow-and-colouring/src/colouring.h) finds it | looks at each edge once |
| is it a maximum flow? | [wrong-flow](queries/wrong-flow.cypher), [augmenting-path](queries/augmenting-path.cypher) | [Edmonds-Karp](../../algorithms-and-data-structures/graphs/flow-and-colouring/src/maximum_flow.h) finds it | sums around each vertex, and one breadth-first search |

### The fewest edges

```cypher
MATCH path = ANY SHORTEST (start:Graph)-[:EDGE]->*(end:Graph)
WHERE start.name IN $from
RETURN start.name AS from, end.name AS to, length(path) AS edges
```

`->*` is a path of any length, zero too, and `ANY SHORTEST` keeps one with the fewest relationships for each pair of ends.
The plan has an operator for it, `ShortestPath` or one of the two `StatefulShortestPath`, which the planner chooses by how
many pairs of ends it expects. All of them go in breadth, so this is the
[search of the graphs area](../../algorithms-and-data-structures/notes/graphs.md#breadth-first-search) and it does not go
around cycles. When several paths have the same length, the manual says that any of them can come, so the comparison looks at
the length and not at the path.

The weights do not count. From the bakery to the square the query gives the road of 4 minutes, and over the bridge it is 3.

### The lowest cost

Cypher has no search by the sum of a property; the manual sends weighted paths to the Graph Data Science library, which the
image of the service does not have. Two queries do it without the library.

**By trying every path.** `MATCH ACYCLIC` goes through the paths that repeat no vertex, and the query keeps the lowest sum.
It is short and it always ends, but with every vertex next to every other there are more than $(V - 2)!$ paths between two of
them. `compare` uses it up to 8 vertices. When there is a negative cycle, it even answers another question: the cheapest path
that repeats no vertex, which the C++ programs do not look for.

**By rounds.** The query keeps a cost on each vertex, and round $r$ follows the edges of the vertices whose cost went down in
round $r - 1$:

```cypher
UNWIND range(1, vertices) AS round
WITH round
ORDER BY round
CALL (round) {
  MATCH (u:Graph {round: round - 1})-[e:EDGE]->(v:Graph)
  WITH v, u, e, u.cost + e.weight AS cost
  ORDER BY cost, e.number
  WITH v, collect({cost: cost, from: u.name, weight: e.weight})[0] AS best
  WHERE v.cost IS NULL OR best.cost < v.cost
  SET v.cost = best.cost, v.from = best.from, v.weight = best.weight, v.round = round
}
```

It works because each run of a `CALL` subquery sees what the run before it wrote, and `ORDER BY` makes the runs go in order.
This is the Bellman-Ford algorithm with a list of the vertices that changed. After round $V - 1$ nothing can go down unless
there is a negative cycle, so what goes down in round $V$, and everything reached from there, has no lowest cost. The last
lines of the file remove the four properties in the same statement, so the graph ends as it was, also when the statement
fails, because then nothing of it is kept.

Looking for the vertices of a round goes through all the nodes with the label, so the $V$ rounds cost $\Theta(V^2)$ even when
the costs are ready after three.

### The components

Each vertex reaches, along edges in any direction, exactly the vertices of its component. The query searches from each one
and takes the first vertex that it reaches as the name of the component. That is a whole search for each vertex,
$O(V (V + E))$ in all, where one search for each component would be $O(V + E)$: a query asks the same of every vertex, and
does not know that another one has just gone through there. In a directed graph these are the weak components.

### The centrality

The closeness of a vertex is high when the others are few edges away from it. This one is the **harmonic closeness** (Boldi
and Vigna, 2014), where every vertex that does not reach $v$ adds nothing, so it also works on graphs with several
components:

$$
H(v) = \sum_{w \neq v} \frac{1}{d(w, v)}
$$

Here $d(w, v)$ is the number of edges of the shortest path from $w$ to $v$. The C++ programs have no centrality. The other
side of the comparison is the sum in Python of the distances that `shortest_paths matrix` finds when every edge weighs 1.

### Checking what is hard to find

There is no query here for a colouring with few colours or for a maximum flow, but checking one takes a few lines. The C++
program finds the answer, and it goes to the query as a parameter. A colouring is right when no edge has the same colour at
both ends. A flow is right when nothing stays on the way and no edge carries more than its capacity, and it is the maximum
when no path has room for more, the theorem of Ford and Fulkerson in one pattern:

```cypher
MATCH path = ANY SHORTEST
  (source:Graph {name: $source})
  ((u:Graph)-[e:EDGE]-(v:Graph)
    WHERE (startNode(e) = u AND $flow[e.number] < e.weight) OR (endNode(e) = u AND $flow[e.number] > 0))+
  (sink:Graph {name: $sink})
RETURN [vertex IN nodes(path) | vertex.name] AS vertices
```

The full explanation is in [Graph databases](../notes/graph-databases.md), which follows the queries by hand on the sample
graphs and compares them with SQL. The algorithms are in
[Shortest paths and topological sort](../../algorithms-and-data-structures/notes/shortest-paths.md),
[Maximum flow](../../algorithms-and-data-structures/notes/maximum-flow.md) and
[Graph colouring](../../algorithms-and-data-structures/notes/graph-colouring.md).

## Tests

`make test` runs three things against the service, with labels that start with `Test`, `Session` and `Demo`:

- **The unit tests**, in [tests/test_graphdb.py](tests/test_graphdb.py).
  - 36 random graphs of up to 9 vertices, with loops, parallel edges, several components, negative weights and negative
    cycles, have the same answers in the database and in the C++ programs, for every question of the table.
  - A weight, an edge and a component changed in the database, a wrong colouring, and flows that are wrong or too small are
    all found, so "same" means that something was compared.
  - Loading and removing leave the database with the nodes, relationships and constraints that it had, also after an error,
    and nodes of somebody else stay.
  - Costs up to the limit of the C++ programs, and one beyond what the database can add.
- **The recorded sessions**, in [tests/sessions/](tests/sessions/). Each file says in its first line what it demonstrates,
  and then has the arguments, what the program prints and how it ends. `make record` writes them again.
- **The demonstration**, where each step checks how the program ends and a piece of what it prints.

```sh
./run databases/graph-database test
```

The Python sources follow `ruff format` and `ruff check`, with the settings of [ruff.toml](ruff.toml). `ruff` is in the
`python` image and not in `c-cpp`, so `test` does not run it.

## Limitations

- Nothing here is meant for a large graph: the queries for components and closeness search from every vertex, and the rounds
  go through all the vertices each time. The Graph Data Science library, which is not in the image, has these algorithms and
  works on a copy of the graph in memory.
- The query by rounds writes on the vertices while it runs. Two of them at the same time on the same graph would mix their
  costs.
- A negative cycle with weights near the limit of the files can make a cost too large for 64 bits. Neo4j then stops with the
  error `long overflow`, and the graph stays as it was; the C++ program has an answer in that case.
- `compare` takes its components from the costs between all pairs, because no C++ program of the area prints components.
- Removing a graph removes its nodes, relationships and constraint. Neo4j goes on listing in `db.propertyKeys()` the names of
  the properties that it has seen.
- The server has to answer on HTTP: the program does not speak Bolt, the protocol of the official drivers.
- Two copies of the tests at the same time, on the same server, disturb each other.

## Beyond the assignment

- **Checking colourings and flows in Cypher:** the last two columns of `compare`, and the queries `same-colour`, `wrong-flow`
  and `augmenting-path`.
- **The query and its plan before each answer:** `--cypher` and `--plan`, for example
  `./run databases/graph-database run closeness <file> --plan`.
- **A comparison of times:** `./run databases/graph-database run times`. From one vertex to all the others, on random
  directed graphs with three edges for each vertex, in milliseconds, one run on one machine:

  | Vertices | Edges | C++, Dijkstra | Fewest edges | Lowest cost, by rounds | Lowest cost, by trying |
  |---|---|---|---|---|---|
  | 10 | 30 | 17.6 | 13.4 | 16.8 | 23.3 |
  | 20 | 60 | 31.1 | 15.0 | 16.7 | 52.9 |
  | 100 | 300 | 12.9 | 13.7 | 49.8 | not run |
  | 500 | 1500 | 13.7 | 35.6 | 1615.6 | not run |

  Other programs were running on that machine, so the small differences say nothing. The C++ program starts, reads the file,
  runs Dijkstra's algorithm and writes the paths in that time. The queries go to the server and back, on a graph that is
  already there. Trying every path is already the slowest with 20 vertices, and the rounds get slower with the square of the
  vertices.

## References

- NEO4J. Cypher Manual. The shortest path selectors, the paths without repeated nodes and the `CALL` subqueries, version by version.
- BOLDI, P.; VIGNA, S. Axioms for centrality. Internet Mathematics, 10(3-4), 222-262, 2014. The harmonic closeness, and what a centrality should satisfy.
- FRANCIS, N. et al. Cypher: an evolving query language for property graphs. Proceedings of the 2018 International Conference on Management of Data, 1433-1445, 2018. The formal meaning of the queries.
- ANGLES, R. et al. Foundations of modern query languages for graph databases. ACM Computing Surveys, 50(5), 2017. Patterns and paths in several query languages for graphs.

See the [databases references](../../docs/references/databases.md) for the DOI of each one, and the [references of the algorithms](../../docs/references/algorithms-and-data-structures.md).
