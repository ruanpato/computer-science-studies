// The cheapest path from $from to each vertex, by going through every path that repeats no vertex and keeping the lowest
// sum of weights. The number of paths gets out of hand as the graph grows.
MATCH ACYCLIC (start:Graph {name: $from})-[edges:EDGE]->*(end:Graph)
WITH end, reduce(sum = 0, edge IN edges | sum + edge.weight) AS cost
WITH end, min(cost) AS cost, count(*) AS paths
RETURN end.name AS to, cost, paths
ORDER BY end.number
