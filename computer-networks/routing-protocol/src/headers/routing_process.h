#ifndef ROUTING_PROCESS_H
#define ROUTING_PROCESS_H

#include <stdbool.h>

typedef struct routing_options {
    int router_id;
    const char *links_path;
    const char *routers_path;
    int interval_ms; // between two vectors to each neighbour when nothing changes
    int timeout_ms;  // silence of a neighbour after which its link has failed
    bool poisoned_reverse;
    bool as_json;
    bool no_color;
    int socket; // a UDP socket that is already bound, or -1 to open one at the address of the configuration
} tp_routing_options;

// Run one router until "quit" or the end of the standard input. Returns the exit status of the program.
int run_router(const tp_routing_options *options);

#endif
