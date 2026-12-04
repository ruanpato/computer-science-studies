// The connected components. Each vertex reaches, along edges in any direction, exactly the vertices of its component, so
// the first of them in the order of the file names the component.
MATCH (v:Graph)
CALL (v) {
  MATCH ANY (v)-[:EDGE]-*(w:Graph)
  RETURN min(w.number) AS first
}
WITH first, v
ORDER BY first, v.number
WITH first, collect(v.name) AS vertices
ORDER BY first
RETURN vertices
