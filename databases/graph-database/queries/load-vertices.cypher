// One node for each vertex. StudyGraph marks what this program creates, and only that is ever removed.
UNWIND $vertices AS vertex
CREATE (:StudyGraph:Graph {number: vertex.number, name: vertex.name})
