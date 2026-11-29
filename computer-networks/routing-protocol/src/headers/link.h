#define DEFAULT_LINKS_CONFIG_FILE_PATH "../config/links.config"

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

// Load config of links;
int load_link_config(
    char *file_path,
    tp_list_of_link_connection_cost *list_of_link); // TODO returns 1 if read succeeds, otherwise 0; Use by
                                                    // default the DEFAULT_LINKS_CONFIG_FILE_PATH

// Show a list of link costs
void show_list_of_link_connection_cost(tp_list_of_link_connection_cost *list_of_link_connection_cost);

// Show a list of linked routers
void show_list_of_linked_routers(tp_list_of_link_connection_cost *list_linked_routers);

// Verify if a router_id is linked to other based on list_of_linked_routers
linked_router *find_if_router_is_linked(tp_list_of_link_connection_cost *list_linked_routers, int router_id);
