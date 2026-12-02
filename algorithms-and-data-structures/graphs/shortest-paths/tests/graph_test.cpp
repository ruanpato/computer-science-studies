#include "../src/graph.h"
#include "check.h"

void test_graph() {
    Graph one_way(true);
    int moon = one_way.add_vertex("moon"), cow = one_way.add_vertex("cow");
    one_way.add_edge(cow, moon, 7);
    one_way.add_edge(cow, moon, 3); // a parallel edge
    one_way.add_edge(cow, cow, 2);  // a loop
    CHECK(one_way.vertex_count() == 2 && one_way.edge_count() == 3);
    CHECK(one_way.arcs_from(cow).size() == 3 && one_way.arcs_from(moon).empty());
    CHECK(one_way.find_vertex("moon") == moon && one_way.find_vertex("spoon") == -1);
    CHECK(one_way.other_end(0, cow) == moon && one_way.other_end(0, moon) == cow &&
          one_way.other_end(2, cow) == cow);
    CHECK(one_way.total_weight() == 12);

    // An undirected edge leaves both of its vertices, and a loop is in the list of its vertex once.
    Graph both_ways(false);
    both_ways.add_vertex("moon");
    both_ways.add_vertex("cow");
    both_ways.add_edge(0, 1);
    both_ways.add_edge(1, 1);
    CHECK(both_ways.arcs_from(0).size() == 1 && both_ways.arcs_from(1).size() == 2);
    CHECK(both_ways.arcs_from(0)[0].to == 1 && both_ways.arcs_from(1)[0].to == 0);

    CHECK(throws<std::invalid_argument>([&] { one_way.add_vertex("cow"); }));
    CHECK(throws<std::invalid_argument>([&] { one_way.add_edge(0, 2); }));
    CHECK(throws<std::invalid_argument>([&] { one_way.add_edge(-1, 0); }));

    // The total weight can be as large as the limit and no larger, and a refused edge changes nothing.
    Graph heavy(true);
    heavy.add_vertex("anvil");
    CHECK(throws<std::overflow_error>([&] { heavy.add_edge(0, 0, LARGEST_TOTAL_WEIGHT + 1); }));
    CHECK(throws<std::overflow_error>([&] { heavy.add_edge(0, 0, -LARGEST_TOTAL_WEIGHT - 1); }));
    CHECK(throws<std::overflow_error>([&] { heavy.add_edge(0, 0, std::numeric_limits<Weight>::min()); }));
    heavy.add_edge(0, 0, -(LARGEST_TOTAL_WEIGHT - 1));
    heavy.add_edge(0, 0, 1);
    CHECK(throws<std::overflow_error>([&] { heavy.add_edge(0, 0, 1); }));
    CHECK(throws<std::overflow_error>([&] { heavy.add_edge(0, 0, -1); }));
    heavy.add_edge(0, 0, 0);
    CHECK(heavy.edge_count() == 3 && heavy.total_weight() == LARGEST_TOTAL_WEIGHT);
}
