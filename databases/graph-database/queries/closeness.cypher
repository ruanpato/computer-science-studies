// The harmonic closeness: each other vertex that reaches v adds 1 divided by how many edges away it is. A vertex with
// everybody next to it has V - 1, and one that nobody reaches has 0. The order of a sum changes its last digits, so the
// result is rounded, and two vertices that should have the same one do.
MATCH (v:Graph)
CALL (v) {
  MATCH path = ANY SHORTEST (w:Graph)-[:EDGE]->*(v)
  RETURN round(sum(CASE WHEN w = v THEN 0.0 ELSE 1.0 / length(path) END), 9) AS closeness
}
RETURN v.name AS vertex, closeness, COUNT { (v)-[:EDGE]-() } AS edges
ORDER BY closeness DESC, v.number
