// The cheapest path from $from to each vertex, in rounds, as the Bellman-Ford algorithm: round r takes the vertices whose
// cost went down in round r - 1 and sees if their edges lower the cost of somebody else. The costs stay on the vertices
// while the query runs, and the last lines take them away. In a graph of V vertices and no negative cycle nothing goes
// down after round V - 1, so what round V lowers, and all that is reached from there, has no lowest cost: endless.
MATCH (start:Graph {name: $from})
SET start.cost = 0, start.round = 0
WITH COUNT { (:Graph) } AS vertices
CALL (vertices) {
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
}
MATCH (v:Graph)
WHERE v.cost IS NOT NULL
WITH v, v.cost AS cost, v.from AS from, v.weight AS weight,
     EXISTS { MATCH ANY (:Graph {round: vertices})-[:EDGE]->*(v) } AS endless
REMOVE v.cost, v.from, v.weight, v.round
RETURN v.name AS to, cost, from, weight, endless
ORDER BY v.number
