**English** · [Português](README.pt-BR.md)

# Technique index of the problem solutions

An index of the solutions to judge problems in this repository by the technique each one uses, from the
first exercises of input and arithmetic to greedy algorithms, number theory and shortest paths. Each
technique has a sentence or two on when it applies, and a table lists every problem with its judge, its
number, its technique and its files in each language.

| | |
|---|---|
| Area | [Competitive programming](../README.md) and [advanced programming techniques](../../algorithms-and-data-structures/advanced-programming-techniques/README.md) |
| Language and tools | Markdown; Python 3, for the script that builds and checks the index |
| Runs in | `python` |

## What it asks

- Read each solution of the [URI Online Judge works](../uri-online-judge/README.md) and of the
  [advanced programming techniques](../../algorithms-and-data-structures/advanced-programming-techniques/README.md)
  and tag it with its main technique.
- Give each technique a section with links to the solution files, and one or two sentences on when it
  applies.
- Add a table by problem with the judge, the number, the language and the technique.

## Index

The index covers the 168 source files of the four URI works and of the twelve lists and nine lessons of
advanced programming techniques. A file appears under a technique when its code uses it, or when a comment in
it names it. A stub is a file that compiles and does not solve its problem yet; "does not compile" marks the
drafts that the builds leave out.

<!-- build_index.py writes from here -->
### Input, output and arithmetic

When the answer is a formula of the input: read the values, compute, and print in the exact format the problem asks for, with the number of decimal places it gives. Integer division and the remainder split a quantity into units, as seconds into hours, minutes and seconds.

Solutions:

- URI 1001: [C++](../uri-online-judge/cpp/1001.cpp), [Pascal](../uri-online-judge/pascal/1001.pas), [Python](../uri-online-judge/python/1001.py)
- URI 1003: [C++](../uri-online-judge/cpp/1003.cpp), [Pascal](../uri-online-judge/pascal/1003.pas), [Python](../uri-online-judge/python/1003.py)
- URI 1004: [C++](../uri-online-judge/cpp/1004.cpp), [Pascal](../uri-online-judge/pascal/1004.pas), [Python](../uri-online-judge/python/1004.py)
- URI 1005: [C++](../uri-online-judge/cpp/1005.cpp), [Pascal](../uri-online-judge/pascal/1005.pas), [Python](../uri-online-judge/python/1005.py)
- URI 1006: [C++](../uri-online-judge/cpp/1006.cpp), [Pascal](../uri-online-judge/pascal/1006.pas), [Python](../uri-online-judge/python/1006.py)
- URI 1007: [C++](../uri-online-judge/cpp/1007.cpp), [Pascal](../uri-online-judge/pascal/1007.pas), [Python](../uri-online-judge/python/1007.py)
- URI 1008: [C++](../uri-online-judge/cpp/1008.cpp), [Pascal](../uri-online-judge/pascal/1008.pas), [Python](../uri-online-judge/python/1008.py)
- URI 1009: [C++](../uri-online-judge/cpp/1009.cpp), [Pascal](../uri-online-judge/pascal/1009.pas), [Python](../uri-online-judge/python/1009.py)
- URI 1010: [C++](../uri-online-judge/cpp/1010.cpp), [Pascal](../uri-online-judge/pascal/1010.pas), [Python](../uri-online-judge/python/1010.py)
- URI 1013: [C++](../uri-online-judge/cpp/1013.cpp), [Python](../uri-online-judge/python/1013.py)
- URI 1014: [C++](../uri-online-judge/cpp/1014.cpp), [Pascal](../uri-online-judge/pascal/1014.pas), [Python](../uri-online-judge/python/1014.py)
- URI 1016: [C++](../uri-online-judge/cpp/1016.cpp), [Pascal](../uri-online-judge/pascal/1016.pas), [Python](../uri-online-judge/python/1016.py)
- URI 1017: [C++](../uri-online-judge/cpp/1017.cpp), [Pascal](../uri-online-judge/pascal/1017.pas), [Python](../uri-online-judge/python/1017.py)
- URI 1019: [C++](../uri-online-judge/cpp/1019.cpp), [Python](../uri-online-judge/python/1019.py)
- URI 1020: [C++](../uri-online-judge/cpp/1020.cpp), [Python](../uri-online-judge/python/1020.py)
- URI 1578: [list-01/uri_1578.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1578.cpp)
- URI 1930: [C](../uri-online-judge/c/1930.c)
- URI 2749: [Python](../uri-online-judge/python/2749.py)

### Ad hoc: conditions and loops

When the problem names its own rule and no known technique fits: translate the rule into conditions and loops, and test it on the limits of the input, such as the first and last values.

Solutions:

- URI 1035: [Python](../uri-online-judge/python/1035.py)
- URI 1037: [Python](../uri-online-judge/python/1037.py)
- URI 1038: [Python](../uri-online-judge/python/1038.py)
- URI 1040: [Python](../uri-online-judge/python/1040.py)
- URI 1050: [C](../uri-online-judge/c/1050DDD.c)
- URI 1052: [C](../uri-online-judge/c/1052Month.c)
- URI 1059: [C](../uri-online-judge/c/1059.c)
- URI 1064: [C](../uri-online-judge/c/1064.c)
- URI 1065: [C](../uri-online-judge/c/1065.c)
- URI 1067: [C](../uri-online-judge/c/1067.c)
- URI 1078: [C](../uri-online-judge/c/1078.c)
- URI 1107: [list-01/uri_1107.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1107.cpp)
- URI 1145: [C](../uri-online-judge/c/1145.c)
- URI 1150: [C](../uri-online-judge/c/1150.c)
- URI 1266: [list-01/uri_1266.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1266.cpp)
- URI 1467: [list-01/uri_1467.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1467.cpp)
- URI 2717: [Python](../uri-online-judge/python/2717.py)
- URI 2766: [C](../uri-online-judge/c/2766.c)
- UVa 11498: [list-01/uva_11498.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_11498.cpp)

### Mathematics: sequences, formulas and counting

When the answer is a sum, a sequence, a count or the root of an equation: write the closed formula or the recurrence, and mind the cases it does not cover, such as a negative discriminant or a division by zero. A linear recurrence or the walks in a small graph, for a huge number of steps, come from the power of a matrix in O(log n) products. Combinations modulo a prime come from factorials and their inverses.

Solutions:

- URI 1036: [Python](../uri-online-judge/python/1036.py)
- URI 1115: [C](../uri-online-judge/c/1115.c)
- URI 1151: [C](../uri-online-judge/c/1151.c)
- URI 1153: [C](../uri-online-judge/c/1153.c)
- URI 1323: [list-10/uri_1323.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1323.cpp)
- URI 1474: [list-10/uri_1474.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1474.cpp)
- URI 1580: [list-10/uri_1580.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1580.cpp)
- URI 1687: [list-10/uri_1687.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1687.cpp)
- URI 1839: [list-10/uri_1839.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1839.cpp)
- URI 2066: [list-01/uri_2066.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_2066.cpp)

Stubs and drafts:

- URI 1022: [C++](../uri-online-judge/cpp/1022.cpp) (stub)

### Number theory

When the problem is about divisibility, primes or fractions: the sieve of Eratosthenes finds every prime up to a limit in O(n log log n), Euclid's algorithm gives the greatest common divisor in O(log n), the digits of a number tell whether 3 divides it, and the binary digits of two numbers tell whether a binomial coefficient is even.

Solutions:

- URI 1165: [C](../uri-online-judge/c/1165.c)
- URI 1602: [list-11/uri_1602_bitset.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1602_bitset.cpp), [list-11/uri_1602_bool_array.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1602_bool_array.cpp)
- URI 1634: [list-11/uri_1634.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1634.cpp)
- URI 1904: [list-11/uri_1904.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1904.cpp)
- URI 1987: [C](../uri-online-judge/c/1987.c)

### Geometry

When the input is made of points, lengths or positions on a board: areas, volumes and distances come from formulas, the signs of the coordinates give the quadrant of a point, and a convex hull is the smallest convex polygon around a set of points.

Solutions:

- URI 1002: [C++](../uri-online-judge/cpp/1002.cpp), [Pascal](../uri-online-judge/pascal/1002.pas), [Python](../uri-online-judge/python/1002.py)
- URI 1011: [C++](../uri-online-judge/cpp/1011.cpp), [Pascal](../uri-online-judge/pascal/1011.pas), [Python](../uri-online-judge/python/1011.py)
- URI 1012: [C++](../uri-online-judge/cpp/1012.cpp), [Pascal](../uri-online-judge/pascal/1012.pas), [Python](../uri-online-judge/python/1012.py)
- URI 1015: [C++](../uri-online-judge/cpp/1015.cpp), [Pascal](../uri-online-judge/pascal/1015.pas), [Python](../uri-online-judge/python/1015.py)
- URI 1041: [Python](../uri-online-judge/python/1041.py)
- URI 2808: [C](../uri-online-judge/c/2808.c), [Pascal](../uri-online-judge/pascal/2808.pas)

Stubs and drafts:

- UVa 109: [lesson-09/uva_109.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-09/uva_109.cpp) (does not compile)

### Strings

When the input is text: walk the characters once with an index, keep the state the rule needs (inside a word, inside a tag, the next case to use), and read whole lines when spaces matter. To look for a pattern without going back in the text, Knuth, Morris and Pratt's algorithm keeps how much of it matches so far, in O(n + m); a trie keeps the words that begin the same way together.

Solutions:

- URI 1024: [C](../uri-online-judge/c/1024.c)
- URI 1127: [list-12/uri_1127.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1127.cpp)
- URI 1234: [C](../uri-online-judge/c/1234.c)
- URI 1235: [C](../uri-online-judge/c/1235.c)
- URI 1238: [C](../uri-online-judge/c/1238.c)
- URI 1239: [C](../uri-online-judge/c/1239.c)
- URI 1241: [C](../uri-online-judge/c/1241.c)
- URI 1272: [C](../uri-online-judge/c/1272.c)
- URI 1284: [list-12/uri_1284.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1284.cpp)
- URI 1406: [list-12/uri_1406.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1406.cpp)
- URI 2242: [C](../uri-online-judge/c/2242.c)
- URI 2765: [Python](../uri-online-judge/python/2765.py)
- UVa 11221: [list-01/uva_11221.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_11221.cpp)

### Simulation

When the problem describes a process step by step and the steps are few enough: keep its state in variables and apply each step as written, as a robot that turns left or right.

Solutions:

- URI 1437: [C](../uri-online-judge/c/1437.c)
- UVa 161: [list-01/uva_161.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_161.cpp)
- UVa 573: [list-01/uva_573.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_573.cpp)
- UVa 10284: [list-01/uva_10284.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_10284.cpp)

### Greedy algorithms

When taking the best choice at each step leads to the best answer overall, which has to be shown for each problem: the largest banknote first, or the shortest waiting job first, kept in a priority queue so that each choice costs O(log n).

Solutions:

- URI 1018: [C++](../uri-online-judge/cpp/1018.cpp), [Python](../uri-online-judge/python/1018.py)
- URI 1021: [C++](../uri-online-judge/cpp/1021.cpp), [Python](../uri-online-judge/python/1021.py)
- URI 1633: [lesson-01/uri_1633.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-01/uri_1633.cpp), [lesson-01/uri_1633_stdio.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-01/uri_1633_stdio.cpp)
- URI 1851: [list-02/uri_1851.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1851.cpp)
- UVa 10026: [list-04/uva_10026.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-04/uva_10026.cpp)

### Sorting and selection

When the answer is the input in an order, or its largest elements: sort in O(n log n), with a key or a comparison that encodes the order of the problem, or select the largest element k times when k is small.

Solutions:

- URI 2018: [list-02/uri_2018.py](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_2018.py)
- URI 2252: [C](../uri-online-judge/c/2252.c)

### Data structures: sets, maps, Fenwick and segment trees

When the same questions are asked many times: a set keeps distinct values in order, a map counts or groups by key, both in O(log n) per operation, and a Fenwick tree answers prefix sums and point updates in O(log n). A segment tree answers about any interval, and changes a whole interval in O(log n) by leaving the change at the nodes that cover it until someone looks below them.

Solutions:

- URI 1112: [list-03/uri_1112.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1112.cpp)
- URI 1215: [list-02/uri_1215.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1215.cpp)
- URI 1356: [list-11/uri_1356.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1356.cpp)
- URI 1477: [list-03/uri_1477.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1477.cpp)
- URI 1491: [list-12/uri_1491.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1491.cpp)
- URI 1587: [list-03/uri_1587.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1587.cpp)
- URI 1804: [lesson-02/uri_1804.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-02/uri_1804.cpp)
- URI 1861: [list-02/uri_1861_one_map.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1861_one_map.cpp), [list-02/uri_1861_two_maps.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1861_two_maps.cpp)
- URI 2914: [list-09/uri_2914.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_2914.cpp)

### Graphs: shortest paths

When the input is a weighted graph and the question is the cheapest way between vertices: Dijkstra's algorithm with a priority queue, in O((V + E) log V), for weights that are not negative; Bellman-Ford, in O(VE), when they can be; Floyd-Warshall, in O(V^3), for every pair of vertices.

Solutions:

- URI 1148: [list-08/uri_1148.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1148.cpp)
- URI 1391: [list-08/uri_1391.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1391.cpp)
- URI 1423: [list-08/uri_1423.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1423.cpp)
- URI 1655: [list-08/uri_1655.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1655.cpp)
- URI 1972: [list-08/uri_1972.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1972.cpp), [list-08/uri_1972_buckets.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1972_buckets.cpp)

### Divide and conquer

When an input splits into independent parts of the same kind, whose answers join into the answer of the whole: each level of the division does linear work in many problems, and there are O(log n) levels when the parts have about the same size.

Solutions:

- UVa 183: [list-04/uva_183.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-04/uva_183.cpp)

### Dynamic programming

When the best answer of an input is made of best answers of smaller inputs, and the same smaller inputs come back many times: solve each one once, keep its answer in a table, and fill the table in an order that has every answer ready when it is needed. The cost is the number of entries times the work of each one.

Solutions:

- URI 1203: [list-05/uri_1203.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1203.cpp)
- URI 1210: [list-05/uri_1210.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1210.cpp)
- URI 1475: [list-05/uri_1475.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1475.cpp)
- URI 1838: [list-05/uri_1838.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1838.cpp)
- URI 2017: [list-05/uri_2017.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_2017.cpp), [list-05/uri_2017_band.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_2017_band.cpp)
- UVa 10131: [list-05/uva_10131.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uva_10131.cpp)

### Graphs: breadth-first and depth-first search

When the question is what can be reached, in how many steps, or what keeps a graph connected: breadth-first search gives the fewest edges to each vertex, and depth-first search finds components, cycles, bridges and articulation points, both in O(V + E). The vertices can be states, such as a position on a board with the keys one holds.

Solutions:

- URI 1843: [list-04/uri_1843.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-04/uri_1843.cpp)
- URI 1908: [list-06/uri_1908.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1908.cpp)
- URI 1910: [list-06/uri_1910.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1910.cpp)
- URI 1954: [list-06/uri_1954.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1954.cpp)
- URI 1955: [list-06/uri_1955.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1955.cpp)
- UVa 10765: [list-06/uva_10765.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uva_10765.cpp)

### Graphs: spanning trees and union-find

When everything has to be joined at the lowest total cost, or groups merge over time: Kruskal's algorithm takes the cheapest edges that join two groups, in O(E log E) with union-find, and Prim's grows one tree, in O(V^2) without a heap, which suits a complete graph. The largest edge of the tree is also the smallest limit that joins every vertex.

Solutions:

- URI 1298: [list-06/uri_1298.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1298.cpp)
- URI 1706: [list-06/uri_1706.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1706.cpp)
- URI 1835: [list-03/uri_1835.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1835.cpp)
- UVa 1174: [list-07/uva_1174.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_1174.cpp)
- UVa 10147: [list-07/uva_10147.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10147.cpp)
- UVa 10369: [list-07/uva_10369.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10369.cpp), [list-07/uva_10369_prim.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10369_prim.cpp)
- UVa 10600: [list-07/uva_10600.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10600.cpp)

### Graphs: flows, cuts and matchings

When things are assigned to places with limited room, or a network has capacities: a bipartite matching by augmenting paths costs O(VE), and Dinic's algorithm finds a maximum flow through levels of shortest paths. A limit on a vertex becomes an edge between its entrance and its exit, and costs on the edges ask for the cheapest augmenting path. To split a graph in two with the fewest edges between the parts, and no source or sink given, Stoer and Wagner's algorithm costs O(V^3).

Solutions:

- URI 1362: [list-09/uri_1362.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_1362.cpp)
- URI 1447: [list-09/uri_1447.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_1447.cpp)
- URI 1490: [list-09/uri_1490.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_1490.cpp)
- URI 1859: [list-12/uri_1859.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1859.cpp)
- URI 2014: [list-09/uri_2014.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_2014.cpp)
- UVa 11380: [list-09/uva_11380.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uva_11380.cpp)

### Index by problem

| Judge | Problem | Technique | Languages | Files |
|---|---|---|---|---|
| URI | 1001 | Input, output and arithmetic | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1001.cpp), [Pascal](../uri-online-judge/pascal/1001.pas), [Python](../uri-online-judge/python/1001.py) |
| URI | 1002 | Geometry | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1002.cpp), [Pascal](../uri-online-judge/pascal/1002.pas), [Python](../uri-online-judge/python/1002.py) |
| URI | 1003 | Input, output and arithmetic | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1003.cpp), [Pascal](../uri-online-judge/pascal/1003.pas), [Python](../uri-online-judge/python/1003.py) |
| URI | 1004 | Input, output and arithmetic | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1004.cpp), [Pascal](../uri-online-judge/pascal/1004.pas), [Python](../uri-online-judge/python/1004.py) |
| URI | 1005 | Input, output and arithmetic | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1005.cpp), [Pascal](../uri-online-judge/pascal/1005.pas), [Python](../uri-online-judge/python/1005.py) |
| URI | 1006 | Input, output and arithmetic | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1006.cpp), [Pascal](../uri-online-judge/pascal/1006.pas), [Python](../uri-online-judge/python/1006.py) |
| URI | 1007 | Input, output and arithmetic | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1007.cpp), [Pascal](../uri-online-judge/pascal/1007.pas), [Python](../uri-online-judge/python/1007.py) |
| URI | 1008 | Input, output and arithmetic | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1008.cpp), [Pascal](../uri-online-judge/pascal/1008.pas), [Python](../uri-online-judge/python/1008.py) |
| URI | 1009 | Input, output and arithmetic | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1009.cpp), [Pascal](../uri-online-judge/pascal/1009.pas), [Python](../uri-online-judge/python/1009.py) |
| URI | 1010 | Input, output and arithmetic | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1010.cpp), [Pascal](../uri-online-judge/pascal/1010.pas), [Python](../uri-online-judge/python/1010.py) |
| URI | 1011 | Geometry | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1011.cpp), [Pascal](../uri-online-judge/pascal/1011.pas), [Python](../uri-online-judge/python/1011.py) |
| URI | 1012 | Geometry | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1012.cpp), [Pascal](../uri-online-judge/pascal/1012.pas), [Python](../uri-online-judge/python/1012.py) |
| URI | 1013 | Input, output and arithmetic | C++, Python | [C++](../uri-online-judge/cpp/1013.cpp), [Python](../uri-online-judge/python/1013.py) |
| URI | 1014 | Input, output and arithmetic | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1014.cpp), [Pascal](../uri-online-judge/pascal/1014.pas), [Python](../uri-online-judge/python/1014.py) |
| URI | 1015 | Geometry | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1015.cpp), [Pascal](../uri-online-judge/pascal/1015.pas), [Python](../uri-online-judge/python/1015.py) |
| URI | 1016 | Input, output and arithmetic | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1016.cpp), [Pascal](../uri-online-judge/pascal/1016.pas), [Python](../uri-online-judge/python/1016.py) |
| URI | 1017 | Input, output and arithmetic | C++, Pascal, Python | [C++](../uri-online-judge/cpp/1017.cpp), [Pascal](../uri-online-judge/pascal/1017.pas), [Python](../uri-online-judge/python/1017.py) |
| URI | 1018 | Greedy algorithms | C++, Python | [C++](../uri-online-judge/cpp/1018.cpp), [Python](../uri-online-judge/python/1018.py) |
| URI | 1019 | Input, output and arithmetic | C++, Python | [C++](../uri-online-judge/cpp/1019.cpp), [Python](../uri-online-judge/python/1019.py) |
| URI | 1020 | Input, output and arithmetic | C++, Python | [C++](../uri-online-judge/cpp/1020.cpp), [Python](../uri-online-judge/python/1020.py) |
| URI | 1021 | Greedy algorithms | C++, Python | [C++](../uri-online-judge/cpp/1021.cpp), [Python](../uri-online-judge/python/1021.py) |
| URI | 1022 | Mathematics: sequences, formulas and counting | C++ | [C++](../uri-online-judge/cpp/1022.cpp) (stub) |
| URI | 1024 | Strings | C | [C](../uri-online-judge/c/1024.c) |
| URI | 1035 | Ad hoc: conditions and loops | Python | [Python](../uri-online-judge/python/1035.py) |
| URI | 1036 | Mathematics: sequences, formulas and counting | Python | [Python](../uri-online-judge/python/1036.py) |
| URI | 1037 | Ad hoc: conditions and loops | Python | [Python](../uri-online-judge/python/1037.py) |
| URI | 1038 | Ad hoc: conditions and loops | Python | [Python](../uri-online-judge/python/1038.py) |
| URI | 1040 | Ad hoc: conditions and loops | Python | [Python](../uri-online-judge/python/1040.py) |
| URI | 1041 | Geometry | Python | [Python](../uri-online-judge/python/1041.py) |
| URI | 1050 | Ad hoc: conditions and loops | C | [C](../uri-online-judge/c/1050DDD.c) |
| URI | 1052 | Ad hoc: conditions and loops | C | [C](../uri-online-judge/c/1052Month.c) |
| URI | 1059 | Ad hoc: conditions and loops | C | [C](../uri-online-judge/c/1059.c) |
| URI | 1064 | Ad hoc: conditions and loops | C | [C](../uri-online-judge/c/1064.c) |
| URI | 1065 | Ad hoc: conditions and loops | C | [C](../uri-online-judge/c/1065.c) |
| URI | 1067 | Ad hoc: conditions and loops | C | [C](../uri-online-judge/c/1067.c) |
| URI | 1078 | Ad hoc: conditions and loops | C | [C](../uri-online-judge/c/1078.c) |
| URI | 1107 | Ad hoc: conditions and loops | C++ | [list-01/uri_1107.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1107.cpp) |
| URI | 1112 | Data structures: sets, maps, Fenwick and segment trees | C++ | [list-03/uri_1112.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1112.cpp) |
| URI | 1115 | Mathematics: sequences, formulas and counting | C | [C](../uri-online-judge/c/1115.c) |
| URI | 1127 | Strings | C++ | [list-12/uri_1127.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1127.cpp) |
| URI | 1145 | Ad hoc: conditions and loops | C | [C](../uri-online-judge/c/1145.c) |
| URI | 1148 | Graphs: shortest paths | C++ | [list-08/uri_1148.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1148.cpp) |
| URI | 1150 | Ad hoc: conditions and loops | C | [C](../uri-online-judge/c/1150.c) |
| URI | 1151 | Mathematics: sequences, formulas and counting | C | [C](../uri-online-judge/c/1151.c) |
| URI | 1153 | Mathematics: sequences, formulas and counting | C | [C](../uri-online-judge/c/1153.c) |
| URI | 1165 | Number theory | C | [C](../uri-online-judge/c/1165.c) |
| URI | 1203 | Dynamic programming | C++ | [list-05/uri_1203.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1203.cpp) |
| URI | 1210 | Dynamic programming | C++ | [list-05/uri_1210.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1210.cpp) |
| URI | 1215 | Data structures: sets, maps, Fenwick and segment trees | C++ | [list-02/uri_1215.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1215.cpp) |
| URI | 1234 | Strings | C | [C](../uri-online-judge/c/1234.c) |
| URI | 1235 | Strings | C | [C](../uri-online-judge/c/1235.c) |
| URI | 1238 | Strings | C | [C](../uri-online-judge/c/1238.c) |
| URI | 1239 | Strings | C | [C](../uri-online-judge/c/1239.c) |
| URI | 1241 | Strings | C | [C](../uri-online-judge/c/1241.c) |
| URI | 1266 | Ad hoc: conditions and loops | C++ | [list-01/uri_1266.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1266.cpp) |
| URI | 1272 | Strings | C | [C](../uri-online-judge/c/1272.c) |
| URI | 1284 | Strings | C++ | [list-12/uri_1284.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1284.cpp) |
| URI | 1298 | Graphs: spanning trees and union-find | C++ | [list-06/uri_1298.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1298.cpp) |
| URI | 1323 | Mathematics: sequences, formulas and counting | C++ | [list-10/uri_1323.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1323.cpp) |
| URI | 1356 | Data structures: sets, maps, Fenwick and segment trees | C++ | [list-11/uri_1356.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1356.cpp) |
| URI | 1362 | Graphs: flows, cuts and matchings | C++ | [list-09/uri_1362.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_1362.cpp) |
| URI | 1391 | Graphs: shortest paths | C++ | [list-08/uri_1391.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1391.cpp) |
| URI | 1406 | Strings | C++ | [list-12/uri_1406.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1406.cpp) |
| URI | 1423 | Graphs: shortest paths | C++ | [list-08/uri_1423.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1423.cpp) |
| URI | 1437 | Simulation | C | [C](../uri-online-judge/c/1437.c) |
| URI | 1447 | Graphs: flows, cuts and matchings | C++ | [list-09/uri_1447.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_1447.cpp) |
| URI | 1467 | Ad hoc: conditions and loops | C++ | [list-01/uri_1467.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1467.cpp) |
| URI | 1474 | Mathematics: sequences, formulas and counting | C++ | [list-10/uri_1474.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1474.cpp) |
| URI | 1475 | Dynamic programming | C++ | [list-05/uri_1475.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1475.cpp) |
| URI | 1477 | Data structures: sets, maps, Fenwick and segment trees | C++ | [list-03/uri_1477.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1477.cpp) |
| URI | 1490 | Graphs: flows, cuts and matchings | C++ | [list-09/uri_1490.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_1490.cpp) |
| URI | 1491 | Data structures: sets, maps, Fenwick and segment trees | C++ | [list-12/uri_1491.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1491.cpp) |
| URI | 1578 | Input, output and arithmetic | C++ | [list-01/uri_1578.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_1578.cpp) |
| URI | 1580 | Mathematics: sequences, formulas and counting | C++ | [list-10/uri_1580.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1580.cpp) |
| URI | 1587 | Data structures: sets, maps, Fenwick and segment trees | C++ | [list-03/uri_1587.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1587.cpp) |
| URI | 1602 | Number theory | C++ | [list-11/uri_1602_bitset.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1602_bitset.cpp), [list-11/uri_1602_bool_array.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1602_bool_array.cpp) |
| URI | 1633 | Greedy algorithms | C++ | [lesson-01/uri_1633.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-01/uri_1633.cpp), [lesson-01/uri_1633_stdio.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-01/uri_1633_stdio.cpp) |
| URI | 1634 | Number theory | C++ | [list-11/uri_1634.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1634.cpp) |
| URI | 1655 | Graphs: shortest paths | C++ | [list-08/uri_1655.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1655.cpp) |
| URI | 1687 | Mathematics: sequences, formulas and counting | C++ | [list-10/uri_1687.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1687.cpp) |
| URI | 1706 | Graphs: spanning trees and union-find | C++ | [list-06/uri_1706.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1706.cpp) |
| URI | 1804 | Data structures: sets, maps, Fenwick and segment trees | C++ | [lesson-02/uri_1804.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-02/uri_1804.cpp) |
| URI | 1835 | Graphs: spanning trees and union-find | C++ | [list-03/uri_1835.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-03/uri_1835.cpp) |
| URI | 1838 | Dynamic programming | C++ | [list-05/uri_1838.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_1838.cpp) |
| URI | 1839 | Mathematics: sequences, formulas and counting | C++ | [list-10/uri_1839.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-10/uri_1839.cpp) |
| URI | 1843 | Graphs: breadth-first and depth-first search | C++ | [list-04/uri_1843.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-04/uri_1843.cpp) |
| URI | 1851 | Greedy algorithms | C++ | [list-02/uri_1851.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1851.cpp) |
| URI | 1859 | Graphs: flows, cuts and matchings | C++ | [list-12/uri_1859.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-12/uri_1859.cpp) |
| URI | 1861 | Data structures: sets, maps, Fenwick and segment trees | C++ | [list-02/uri_1861_one_map.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1861_one_map.cpp), [list-02/uri_1861_two_maps.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_1861_two_maps.cpp) |
| URI | 1904 | Number theory | C++ | [list-11/uri_1904.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-11/uri_1904.cpp) |
| URI | 1908 | Graphs: breadth-first and depth-first search | C++ | [list-06/uri_1908.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1908.cpp) |
| URI | 1910 | Graphs: breadth-first and depth-first search | C++ | [list-06/uri_1910.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1910.cpp) |
| URI | 1930 | Input, output and arithmetic | C | [C](../uri-online-judge/c/1930.c) |
| URI | 1954 | Graphs: breadth-first and depth-first search | C++ | [list-06/uri_1954.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1954.cpp) |
| URI | 1955 | Graphs: breadth-first and depth-first search | C++ | [list-06/uri_1955.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uri_1955.cpp) |
| URI | 1972 | Graphs: shortest paths | C++ | [list-08/uri_1972.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1972.cpp), [list-08/uri_1972_buckets.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-08/uri_1972_buckets.cpp) |
| URI | 1987 | Number theory | C | [C](../uri-online-judge/c/1987.c) |
| URI | 2014 | Graphs: flows, cuts and matchings | C++ | [list-09/uri_2014.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_2014.cpp) |
| URI | 2017 | Dynamic programming | C++ | [list-05/uri_2017.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_2017.cpp), [list-05/uri_2017_band.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uri_2017_band.cpp) |
| URI | 2018 | Sorting and selection | Python | [list-02/uri_2018.py](../../algorithms-and-data-structures/advanced-programming-techniques/list-02/uri_2018.py) |
| URI | 2066 | Mathematics: sequences, formulas and counting | C++ | [list-01/uri_2066.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uri_2066.cpp) |
| URI | 2242 | Strings | C | [C](../uri-online-judge/c/2242.c) |
| URI | 2252 | Sorting and selection | C | [C](../uri-online-judge/c/2252.c) |
| URI | 2717 | Ad hoc: conditions and loops | Python | [Python](../uri-online-judge/python/2717.py) |
| URI | 2749 | Input, output and arithmetic | Python | [Python](../uri-online-judge/python/2749.py) |
| URI | 2765 | Strings | Python | [Python](../uri-online-judge/python/2765.py) |
| URI | 2766 | Ad hoc: conditions and loops | C | [C](../uri-online-judge/c/2766.c) |
| URI | 2808 | Geometry | C, Pascal | [C](../uri-online-judge/c/2808.c), [Pascal](../uri-online-judge/pascal/2808.pas) |
| URI | 2914 | Data structures: sets, maps, Fenwick and segment trees | C++ | [list-09/uri_2914.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uri_2914.cpp) |
| UVa | 109 | Geometry | C++ | [lesson-09/uva_109.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/lesson-09/uva_109.cpp) (does not compile) |
| UVa | 161 | Simulation | C++ | [list-01/uva_161.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_161.cpp) |
| UVa | 183 | Divide and conquer | C++ | [list-04/uva_183.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-04/uva_183.cpp) |
| UVa | 573 | Simulation | C++ | [list-01/uva_573.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_573.cpp) |
| UVa | 1174 | Graphs: spanning trees and union-find | C++ | [list-07/uva_1174.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_1174.cpp) |
| UVa | 10026 | Greedy algorithms | C++ | [list-04/uva_10026.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-04/uva_10026.cpp) |
| UVa | 10131 | Dynamic programming | C++ | [list-05/uva_10131.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-05/uva_10131.cpp) |
| UVa | 10147 | Graphs: spanning trees and union-find | C++ | [list-07/uva_10147.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10147.cpp) |
| UVa | 10284 | Simulation | C++ | [list-01/uva_10284.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_10284.cpp) |
| UVa | 10369 | Graphs: spanning trees and union-find | C++ | [list-07/uva_10369.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10369.cpp), [list-07/uva_10369_prim.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10369_prim.cpp) |
| UVa | 10600 | Graphs: spanning trees and union-find | C++ | [list-07/uva_10600.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-07/uva_10600.cpp) |
| UVa | 10765 | Graphs: breadth-first and depth-first search | C++ | [list-06/uva_10765.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-06/uva_10765.cpp) |
| UVa | 11221 | Strings | C++ | [list-01/uva_11221.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_11221.cpp) |
| UVa | 11380 | Graphs: flows, cuts and matchings | C++ | [list-09/uva_11380.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-09/uva_11380.cpp) |
| UVa | 11498 | Ad hoc: conditions and loops | C++ | [list-01/uva_11498.cpp](../../algorithms-and-data-structures/advanced-programming-techniques/list-01/uva_11498.cpp) |
<!-- build_index.py writes up to here -->

## How to run

### In a container

From the root of the repository (see the [running guide](../../docs/running.md) for the first-time setup):

```sh
./run competitive-programming/techniques test     # check the tags, the generated part and the links
./run competitive-programming/techniques shell    # open a shell in the same image
```

On Windows PowerShell, use `.\run.ps1` with the same arguments.

To change the index, edit [index.toml](index.toml) and run `python3 build_index.py` in this folder, which
writes the generated part of both READMEs.

### Natively

| System | Requirements | Build and run |
|---|---|---|
| Linux | Python 3.11 or newer | `python3 build_index.py --check` |
| macOS | Python 3.11 or newer | `python3 build_index.py --check` |
| Windows | Python 3.11 or newer | `py build_index.py --check` |

The native commands were checked on Linux, inside the container, and not on macOS or Windows.

### Example

```text
$ python3 build_index.py --check
168 files indexed, every link resolves and both READMEs are up to date.
```

## Concepts

Each technique of the index has a few sentences on when it applies. The full explanation of some of them is in
the notes of algorithms and data structures: [dynamic programming, greedy choices and divide and
conquer](../../algorithms-and-data-structures/notes/dynamic-programming-and-greedy.md),
[graphs](../../algorithms-and-data-structures/notes/graphs.md), for the searches and the spanning trees,
[shortest paths](../../algorithms-and-data-structures/notes/shortest-paths.md) and [maximum
flow](../../algorithms-and-data-structures/notes/maximum-flow.md). The other techniques have no concept note
of their own in this repository.

## Tests

```sh
./run competitive-programming/techniques test
```

`python3 build_index.py --check` fails, and says why, when:

- a solution file of the indexed folders is in no technique;
- a file named in [index.toml](index.toml) does not exist, or is in two techniques;
- the generated part of `README.md` or `README.pt-BR.md` differs from what the script writes;
- a relative link in either README points to a file or folder that does not exist.

The test of the work then runs `ruff check` and `ruff format --check` on the script.

## Limitations

- Each file has one main technique. A solution that also uses another one, such as the priority queues of
  the greedy solutions, is listed only under its main technique.
- The tags come from reading the code. The stub and the draft that are left are placed by their code or a comment in it.
- The index has no problem titles, and it links to the files of this repository, not to the judges.
- The technique of a new solution has to be added to `index.toml` by hand; the check only says that it is
  missing.

## Beyond the assignment

- `build_index.py` writes the generated part of both READMEs from one file of tags, `index.toml`, instead
  of tag comments in each solution, and checks the index on every test: run `python3 build_index.py`
  after editing `index.toml`.
