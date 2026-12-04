// The edges whose two ends have the same colour in $colours, which gives the colour of each name. A colouring has none.
MATCH (u:Graph)-[:EDGE]->(v:Graph)
WHERE $colours[u.name] = $colours[v.name]
RETURN u.name AS from, v.name AS to
ORDER BY u.number, v.number
