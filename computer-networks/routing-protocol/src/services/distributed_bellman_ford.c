#include "../headers/distributed_bellman_ford.h"
#include "../headers/custom_string.h"
#include <stdio.h>
#include <string.h>

// "9999=1000 ", the longest distance, for each router
#define LONGEST_DISTANCE 10

void start_routing_table(tp_routing_table *table, int router_id, const tp_list_of_routers *routers,
                         const tp_list_of_linked_routers *links) {
    memset(table, 0, sizeof *table);
    table->router_id = router_id;
    for (int i = 0; i < links->links_amount; i++) {
        tp_neighbour *neighbour = &table->neighbours[table->amount_of_neighbours++];
        neighbour->router_id = links->list_linked_router[i].linked_router_id;
        neighbour->link_cost = links->list_linked_router[i].cost;
    }
    for (int i = 0; i < routers->amount_of_routers; i++) {
        tp_route *route = &table->routes[table->amount_of_routes++];
        route->destination_router_id = routers->routers[i].id;
        route->cost = route->destination_router_id == router_id ? 0 : INFINITY_COST;
        route->next_hop_router_id = NO_NEXT_HOP;
    }
}

tp_neighbour *find_neighbour(tp_routing_table *table, int router_id) {
    for (int i = 0; i < table->amount_of_neighbours; i++)
        if (table->neighbours[i].router_id == router_id)
            return &table->neighbours[i];
    return NULL;
}

tp_route *find_route(tp_routing_table *table, int destination_router_id) {
    for (int i = 0; i < table->amount_of_routes; i++)
        if (table->routes[i].destination_router_id == destination_router_id)
            return &table->routes[i];
    return NULL;
}

// What a neighbour announced; a router that is not in its vector cannot be reached through it
static int announced_cost(const tp_neighbour *neighbour, int destination_router_id) {
    for (int i = 0; i < neighbour->vector.amount_of_distances; i++)
        if (neighbour->vector.distances[i].router_id == destination_router_id)
            return neighbour->vector.distances[i].cost;
    return INFINITY_COST;
}

// The Bellman-Ford equation for one destination: the least link cost + announced cost over the neighbours.
// Between equal costs the next hop of today stays, so that a table does not change for nothing, and then the
// first one.
static bool compute_route(const tp_routing_table *table, tp_route *route) {
    tp_route best = {route->destination_router_id, INFINITY_COST, NO_NEXT_HOP};
    for (int i = 0; i < table->amount_of_neighbours; i++) {
        const tp_neighbour *neighbour = &table->neighbours[i];
        if (!neighbour->reachable)
            continue;
        int cost = neighbour->link_cost + announced_cost(neighbour, route->destination_router_id);
        if (cost < best.cost || (cost == best.cost && cost < INFINITY_COST &&
                                 neighbour->router_id == route->next_hop_router_id)) {
            best.cost = cost;
            best.next_hop_router_id = neighbour->router_id;
        }
    }
    bool changed = best.cost != route->cost || best.next_hop_router_id != route->next_hop_router_id;
    *route = best;
    return changed;
}

static int compute_table(tp_routing_table *table) {
    int changes = 0;
    for (int i = 0; i < table->amount_of_routes; i++)
        if (table->routes[i].destination_router_id != table->router_id)
            changes += compute_route(table, &table->routes[i]);
    return changes;
}

int receive_vector(tp_routing_table *table, int neighbour_id, const tp_distance_vector *vector) {
    tp_neighbour *neighbour = find_neighbour(table, neighbour_id);
    if (neighbour == NULL)
        return 0;
    neighbour->reachable = true;
    neighbour->vector = *vector;
    return compute_table(table);
}

int lose_neighbour(tp_routing_table *table, int neighbour_id) {
    tp_neighbour *neighbour = find_neighbour(table, neighbour_id);
    if (neighbour == NULL || !neighbour->reachable)
        return 0;
    neighbour->reachable = false;
    neighbour->vector.amount_of_distances = 0;
    return compute_table(table);
}

int change_link_cost(tp_routing_table *table, int neighbour_id, int cost) {
    tp_neighbour *neighbour = find_neighbour(table, neighbour_id);
    if (neighbour == NULL)
        return 0;
    neighbour->link_cost = cost;
    return compute_table(table);
}

tp_distance_vector vector_for_neighbour(const tp_routing_table *table, int neighbour_id,
                                        bool poisoned_reverse) {
    tp_distance_vector vector = {.amount_of_distances = table->amount_of_routes};
    for (int i = 0; i < table->amount_of_routes; i++) {
        const tp_route *route = &table->routes[i];
        bool poisoned = poisoned_reverse && route->next_hop_router_id == neighbour_id;
        vector.distances[i].router_id = route->destination_router_id;
        vector.distances[i].cost = poisoned ? INFINITY_COST : route->cost;
    }
    return vector;
}

char *vector_to_string(const tp_distance_vector *vector) {
    char *text = allocate_more(NULL, MAX_ROUTERS * LONGEST_DISTANCE + 1);
    char *end = text;
    *end = '\0';
    for (int i = 0; i < vector->amount_of_distances; i++)
        end += snprintf(end, LONGEST_DISTANCE + 1, "%s%d=%d", i == 0 ? "" : " ",
                        vector->distances[i].router_id, vector->distances[i].cost);
    return text;
}

bool vector_from_string(const char *text, tp_distance_vector *vector) {
    vector->amount_of_distances = 0;
    while (*text != '\0') {
        tp_distance distance;
        int length = 0;
        if (sscanf(text, "%4d=%4d%n", &distance.router_id, &distance.cost, &length) != 2 ||
            (text[length] != ' ' && text[length] != '\0') || distance.router_id < 1 || distance.cost < 0 ||
            distance.cost > INFINITY_COST || vector->amount_of_distances == MAX_ROUTERS)
            return false;
        for (int i = 0; i < vector->amount_of_distances; i++)
            if (vector->distances[i].router_id == distance.router_id)
                return false;
        vector->distances[vector->amount_of_distances++] = distance;
        text += length;
        if (*text == ' ')
            text++;
    }
    return true;
}
