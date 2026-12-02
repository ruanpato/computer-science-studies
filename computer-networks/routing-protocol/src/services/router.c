#include "../headers/router.h"
#include "../headers/config_file.h"
#include "../headers/custom_string.h"
#include <arpa/inet.h>
#include <stdio.h>
#include <stdlib.h>

static const char *read_router(const char *line, void *target) {
    tp_list_of_routers *list = target;
    tp_router router;
    char rest;
    struct in_addr address;
    // 15 is the length of the longest address, 255.255.255.255
    if (sscanf(line, "%d %d %15s %c", &router.id, &router.port_number, router.ip_address, &rest) != 3)
        return "a router is written as: id port address";
    if (router.id < 1 || router.id > MAX_ROUTER_ID)
        return "the id of a router goes from 1 to 9999";
    if (router.port_number < 1 || router.port_number > 65535)
        return "the port goes from 1 to 65535";
    if (inet_pton(AF_INET, router.ip_address, &address) != 1)
        return "the address is written as four numbers, such as 127.0.0.1";
    if (get_router(list, router.id) != NULL)
        return "there is already a router with this id";
    if (list->amount_of_routers == MAX_ROUTERS)
        return "a network has at most 32 routers";
    list->routers = allocate_more(list->routers, (size_t)(list->amount_of_routers + 1) * sizeof(tp_router));
    list->routers[list->amount_of_routers++] = router;
    return NULL;
}

int load_router_config(const char *file_path, tp_list_of_routers *list_of_routers) {
    list_of_routers->routers = NULL;
    list_of_routers->amount_of_routers = 0;
    if (read_config_file(file_path == NULL ? DEFAULT_ROUTER_CONFIG_FILE_PATH : file_path, read_router,
                         list_of_routers))
        return 1;
    free(list_of_routers->routers);
    list_of_routers->routers = NULL;
    list_of_routers->amount_of_routers = 0;
    return 0;
}

tp_router *get_router(const tp_list_of_routers *list_of_routers, int router_id) {
    for (int i = 0; i < list_of_routers->amount_of_routers; i++)
        if (list_of_routers->routers[i].id == router_id)
            return &list_of_routers->routers[i];
    return NULL;
}
