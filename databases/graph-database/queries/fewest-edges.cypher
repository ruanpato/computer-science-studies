// The path with the fewest edges from the vertices of $from to every vertex that each one reaches. No path counts the
// weights.
MATCH path = ANY SHORTEST (start:Graph)-[:EDGE]->*(end:Graph)
WHERE start.name IN $from
RETURN start.name AS from, end.name AS to, length(path) AS edges
ORDER BY start.number, end.number
