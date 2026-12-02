#include "../headers/link.h"
#include "../headers/config_file.h"
#include "../headers/custom_string.h"
#include "../headers/router.h"
#include <stdio.h>
#include <stdlib.h>

static const char *read_link(const char *line, void *target) {
    tp_list_of_link_connection_cost *list = target;
    tp_link_connection_cost link;
    char rest;
    if (sscanf(line, "%d %d %d %c", &link.router_a_id, &link.router_b_id, &link.cost, &rest) != 3)
        return "a link is written as: router_a router_b cost";
    if (link.router_a_id < 1 || link.router_a_id > MAX_ROUTER_ID || link.router_b_id < 1 ||
        link.router_b_id > MAX_ROUTER_ID)
        return "the id of a router goes from 1 to 9999";
    if (link.router_a_id == link.router_b_id)
        return "a router is linked to itself";
    if (link.cost < 1 || link.cost >= INFINITY_COST)
        return "the cost of a link goes from 1 to 999";
    for (int i = 0; i < list->amount_of_links; i++) {
        const tp_link_connection_cost *other = &list->links_connections_costs_list[i];
        if ((other->router_a_id == link.router_a_id && other->router_b_id == link.router_b_id) ||
            (other->router_a_id == link.router_b_id && other->router_b_id == link.router_a_id))
            return "these two routers already have a link";
    }
    list->links_connections_costs_list =
        allocate_more(list->links_connections_costs_list,
                      (size_t)(list->amount_of_links + 1) * sizeof(tp_link_connection_cost));
    list->links_connections_costs_list[list->amount_of_links++] = link;
    return NULL;
}

int load_link_config(const char *file_path, tp_list_of_link_connection_cost *list_of_link) {
    list_of_link->links_connections_costs_list = NULL;
    list_of_link->amount_of_links = 0;
    if (read_config_file(file_path == NULL ? DEFAULT_LINKS_CONFIG_FILE_PATH : file_path, read_link,
                         list_of_link))
        return 1;
    free(list_of_link->links_connections_costs_list);
    list_of_link->links_connections_costs_list = NULL;
    list_of_link->amount_of_links = 0;
    return 0;
}

tp_list_of_linked_routers list_neighbours(const tp_list_of_link_connection_cost *list_of_link,
                                          int router_id) {
    tp_list_of_linked_routers neighbours = {.router_id = router_id};
    neighbours.list_linked_router =
        allocate_more(NULL, (size_t)(list_of_link->amount_of_links + 1) * sizeof(linked_router));
    for (int i = 0; i < list_of_link->amount_of_links; i++) {
        const tp_link_connection_cost *link = &list_of_link->links_connections_costs_list[i];
        if (link->router_a_id != router_id && link->router_b_id != router_id)
            continue;
        linked_router *neighbour = &neighbours.list_linked_router[neighbours.links_amount++];
        neighbour->linked_router_id = link->router_a_id == router_id ? link->router_b_id : link->router_a_id;
        neighbour->cost = link->cost;
    }
    return neighbours;
}

linked_router *find_if_router_is_linked(const tp_list_of_linked_routers *list_linked_routers, int router_id) {
    for (int i = 0; i < list_linked_routers->links_amount; i++)
        if (list_linked_routers->list_linked_router[i].linked_router_id == router_id)
            return &list_linked_routers->list_linked_router[i];
    return NULL;
}
