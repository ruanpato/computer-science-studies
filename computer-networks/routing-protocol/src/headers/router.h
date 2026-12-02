#ifndef ROUTER_H
#define ROUTER_H

#include <netinet/in.h>

#define DEFAULT_ROUTER_CONFIG_FILE_PATH "src/config/routers.config"

// The most routers of a network: the distance vector of all of them fits in one datagram
#define MAX_ROUTERS 32
#define MAX_ROUTER_ID 9999

typedef struct router {
    int id;
    int port_number;
    char ip_address[INET_ADDRSTRLEN];
} tp_router;

typedef struct list_of_routers {
    tp_router *routers;
    int amount_of_routers;
} tp_list_of_routers;

// Load the routers from a file with one "id port address" per line; "#" starts a comment.
// A file_path that is NULL means DEFAULT_ROUTER_CONFIG_FILE_PATH.
// Returns 1 if it succeeds, otherwise 0, after printing the line with the problem.
int load_router_config(const char *file_path, tp_list_of_routers *list_of_routers);

// Find a router by its id; returns NULL if it is not in the list
tp_router *get_router(const tp_list_of_routers *list_of_routers, int router_id);

#endif
