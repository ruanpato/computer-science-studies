#ifndef LINK_H
#define LINK_H

#define DEFAULT_LINKS_CONFIG_FILE_PATH "src/config/links.config"

// The cost that means "cannot be reached", so a link costs from 1 to INFINITY_COST - 1
#define INFINITY_COST 1000

typedef struct link_connection_cost {
    int router_a_id;
    int router_b_id;
    int cost;
} tp_link_connection_cost;

typedef struct list_of_link_connection_cost {
    tp_link_connection_cost *links_connections_costs_list;
    int amount_of_links;
} tp_list_of_link_connection_cost;

typedef struct linked_router {
    int linked_router_id;
    int cost;
} linked_router;

typedef struct list_of_linked_routers {
    int router_id;
    linked_router *list_linked_router;
    int links_amount;
} tp_list_of_linked_routers;

// Load the links from a file with one "router_a router_b cost" per line; "#" starts a comment.
// A file_path that is NULL means DEFAULT_LINKS_CONFIG_FILE_PATH.
// Returns 1 if it succeeds, otherwise 0, after printing the line with the problem.
int load_link_config(const char *file_path, tp_list_of_link_connection_cost *list_of_link);

// The neighbours of one router and the cost to each, whichever side of the link it is on
tp_list_of_linked_routers list_neighbours(const tp_list_of_link_connection_cost *list_of_link, int router_id);

// Verify if router_id is linked to the router of the list; returns NULL if it is not
linked_router *find_if_router_is_linked(const tp_list_of_linked_routers *list_linked_routers, int router_id);

#endif
