// A path that would let more flow go from $source to $sink, when $flow has what each edge carries. An edge can be followed
// when it has room left, and against its direction when what it carries can be taken back. The flow is the maximum exactly
// when there is no such path.
MATCH path = ANY SHORTEST
  (source:Graph {name: $source})
  ((u:Graph)-[e:EDGE]-(v:Graph)
    WHERE (startNode(e) = u AND $flow[e.number] < e.weight) OR (endNode(e) = u AND $flow[e.number] > 0))+
  (sink:Graph {name: $sink})
RETURN [vertex IN nodes(path) | vertex.name] AS vertices
