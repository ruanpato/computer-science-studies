// The vertices where $flow, with what each edge carries, is not a flow: what leaves minus what enters is not what it
// should be, which is $value at $source, -$value at $sink and 0 anywhere else, or an edge that leaves carries less than
// nothing or more than its capacity. A flow has none.
MATCH (v:Graph)
CALL (v) {
  OPTIONAL MATCH (v)-[e:EDGE]->()
  RETURN sum($flow[e.number]) AS leaves,
         count(CASE WHEN $flow[e.number] < 0 OR $flow[e.number] > e.weight THEN 1 END) AS broken
}
CALL (v) {
  OPTIONAL MATCH ()-[e:EDGE]->(v)
  RETURN sum($flow[e.number]) AS enters
}
WITH v, leaves, enters, broken,
     CASE v.name WHEN $source THEN $value WHEN $sink THEN -$value ELSE 0 END AS balance
WHERE leaves - enters <> balance OR broken > 0
RETURN v.name AS vertex, enters, leaves, broken
ORDER BY v.number
