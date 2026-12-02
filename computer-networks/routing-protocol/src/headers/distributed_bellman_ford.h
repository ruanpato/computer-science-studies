#ifndef DISTRIBUTED_BELLMAN_FORD_H
#define DISTRIBUTED_BELLMAN_FORD_H

#include "link.h"
#include "router.h"
#include <stdbool.h>

// The routing table of one router and the computation that fills it. Nothing here sends, receives or waits.

#define NO_NEXT_HOP 0

typedef struct distance {
    int router_id;
    int cost;
} tp_distance;

typedef struct distance_vector {
    int amount_of_distances;
    tp_distance distances[MAX_ROUTERS];
} tp_distance_vector;

typedef struct neighbour {
    int router_id;
    int link_cost;
    bool reachable;            // a vector came, and the link has not failed since
    tp_distance_vector vector; // the last one that came
} tp_neighbour;

typedef struct route {
    int destination_router_id;
    int cost;               // INFINITY_COST if there is no path
    int next_hop_router_id; // NO_NEXT_HOP if there is no path, or for the router itself
} tp_route;

typedef struct routing_table {
    int router_id;
    int amount_of_neighbours;
    tp_neighbour neighbours[MAX_ROUTERS];
    int amount_of_routes;
    tp_route routes[MAX_ROUTERS]; // one per router of the network, the router itself included
} tp_routing_table;

// The table at the start: cost 0 to the router itself and no path to the others
void start_routing_table(tp_routing_table *table, int router_id, const tp_list_of_routers *routers,
                         const tp_list_of_linked_routers *links);

tp_neighbour *find_neighbour(tp_routing_table *table, int router_id);
tp_route *find_route(tp_routing_table *table, int destination_router_id);

// What can happen to a router. Each one computes the table again and returns how many routes changed.
int receive_vector(tp_routing_table *table, int neighbour_id, const tp_distance_vector *vector);
int lose_neighbour(tp_routing_table *table, int neighbour_id);
int change_link_cost(tp_routing_table *table, int neighbour_id, int cost);

// The distance vector to send to a neighbour. With poisoned_reverse, a route that goes through that neighbour
// is announced to it with INFINITY_COST.
tp_distance_vector vector_for_neighbour(const tp_routing_table *table, int neighbour_id,
                                        bool poisoned_reverse);

// The vector as the payload of a control message, "1=0 2=10 3=14", in memory that the caller frees
char *vector_to_string(const tp_distance_vector *vector);
// Returns false if the text is not a vector, or repeats a router
bool vector_from_string(const char *text, tp_distance_vector *vector);

#endif
