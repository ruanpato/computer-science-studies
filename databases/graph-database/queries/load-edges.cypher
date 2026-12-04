// One relationship for each edge, in the direction of the file. Loops and parallel edges are relationships like any other.
UNWIND $edges AS edge
MATCH (u:Graph {name: edge.from})
MATCH (v:Graph {name: edge.to})
CREATE (u)-[:EDGE {number: edge.number, weight: edge.weight}]->(v)
