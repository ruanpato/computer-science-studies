#include <arpa/inet.h>
#define DEFAULT_ROUTER_CONFIG_FILE_PATH "../config/routers.config"

typedef struct router {
    int id;
    int port_number;
    int ip_address[INET6_ADDRSTRLEN];
} tp_router;

typedef struct list_of_routers {
    tp_router *routers;
    int amount_of_routers;
} tp_list_of_routers;

// Load config of routers;
int load_router_config(
    char *file_path,
    tp_list_of_routers *list_of_routers); // TODO returns 1 if read succeeds, otherwise 0; Use by default the
                                          // DEFAULT_ROUTER_CONFIG_FILE_PATH

// Show a list of routers
void show_list_of_routers(tp_list_of_routers *list_of_routers);

// Verify if a router_id is linked to other based on list_of_linked_routers
tp_router *get_router(tp_list_of_routers *list_of_routers, int router_id);
