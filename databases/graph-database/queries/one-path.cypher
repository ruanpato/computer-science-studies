// One path with the fewest edges between two vertices.
MATCH (start:Graph {name: $from}), (end:Graph {name: $to})
MATCH path = ANY SHORTEST (start)-[:EDGE]->*(end)
RETURN [vertex IN nodes(path) | vertex.name] AS vertices,
       [edge IN relationships(path) | edge.weight] AS weights
