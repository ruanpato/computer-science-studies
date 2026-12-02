/* Exchanges distance vectors between routing tables in memory, without sockets or clocks, and compares the
   tables with the cheapest paths computed by the Floyd-Warshall algorithm, which sees the whole network. */
#include "../src/headers/distributed_bellman_ford.h"
#include "../src/headers/message.h"
#include "../src/headers/socket.h"
#include "check.h"
#include <stdlib.h>
#include <string.h>

enum { LARGEST = 10, NO_LINK = 0 };

typedef struct network {
    int size;                           // the routers are 1 to size
    int cost[LARGEST + 1][LARGEST + 1]; // NO_LINK where there is none
    bool stopped[LARGEST + 1];
    tp_routing_table tables[LARGEST + 1];
    // One vector on its way from each router to each other one, which a newer one replaces
    tp_distance_vector vectors[LARGEST + 1][LARGEST + 1];
    bool on_the_way[LARGEST + 1][LARGEST + 1];
    long exchanges;
} tp_network;

static unsigned long long random_state = 89;

static int random_below(int limit) {
    random_state = random_state * 6364136223846793005ULL + 1442695040888963407ULL;
    return (int)((random_state >> 33) % (unsigned long long)limit);
}

static void announce(tp_network *network, int router, bool poisoned_reverse) {
    for (int other = 1; other <= network->size; other++)
        if (network->cost[router][other] != NO_LINK && !network->stopped[other]) {
            network->vectors[router][other] =
                vector_for_neighbour(&network->tables[router], other, poisoned_reverse);
            network->on_the_way[router][other] = true;
        }
}

static void start_network(tp_network *network, bool poisoned_reverse) {
    tp_router routers[LARGEST];
    tp_link_connection_cost links[LARGEST * LARGEST];
    tp_list_of_routers list_of_routers = {routers, network->size};
    tp_list_of_link_connection_cost list_of_links = {links, 0};
    for (int a = 1; a <= network->size; a++) {
        routers[a - 1].id = a;
        for (int b = a + 1; b <= network->size; b++)
            if (network->cost[a][b] != NO_LINK)
                links[list_of_links.amount_of_links++] = (tp_link_connection_cost){a, b, network->cost[a][b]};
    }
    for (int router = 1; router <= network->size; router++) {
        tp_list_of_linked_routers neighbours = list_neighbours(&list_of_links, router);
        start_routing_table(&network->tables[router], router, &list_of_routers, &neighbours);
        free(neighbours.list_linked_router);
    }
    memset(network->stopped, 0, sizeof network->stopped);
    memset(network->on_the_way, 0, sizeof network->on_the_way);
    network->exchanges = 0;
    for (int router = 1; router <= network->size; router++)
        announce(network, router, poisoned_reverse);
}

/* Delivers the vectors that are on their way, in a random order, until there is none left. Returns false if
   that takes so long that it would not end. */
static bool exchange_until_quiet(tp_network *network, bool poisoned_reverse) {
    for (;;) {
        int from[LARGEST * LARGEST];
        int to[LARGEST * LARGEST];
        int waiting = 0;
        for (int a = 1; a <= network->size; a++)
            for (int b = 1; b <= network->size; b++)
                if (network->on_the_way[a][b]) {
                    from[waiting] = a;
                    to[waiting++] = b;
                }
        if (waiting == 0)
            return true;
        if (++network->exchanges > 1000000)
            return false;
        int chosen = random_below(waiting);
        int a = from[chosen];
        int b = to[chosen];
        network->on_the_way[a][b] = false;
        if (receive_vector(&network->tables[b], a, &network->vectors[a][b]) > 0)
            announce(network, b, poisoned_reverse);
    }
}

static void check_shortest_paths(tp_network *network) {
    int shortest[LARGEST + 1][LARGEST + 1];
    for (int a = 1; a <= network->size; a++)
        for (int b = 1; b <= network->size; b++) {
            bool linked = network->cost[a][b] != NO_LINK && !network->stopped[a] && !network->stopped[b];
            shortest[a][b] = a == b ? 0 : linked ? network->cost[a][b] : INFINITY_COST;
        }
    for (int middle = 1; middle <= network->size; middle++)
        for (int a = 1; a <= network->size; a++)
            for (int b = 1; b <= network->size; b++)
                if (shortest[a][middle] + shortest[middle][b] < shortest[a][b])
                    shortest[a][b] = shortest[a][middle] + shortest[middle][b];
    for (int a = 1; a <= network->size; a++) {
        if (network->stopped[a])
            continue;
        for (int b = 1; b <= network->size; b++) {
            const tp_route *route = find_route(&network->tables[a], b);
            int hop = route->next_hop_router_id;
            CHECK(route->cost == shortest[a][b]);
            CHECK((hop == NO_NEXT_HOP) == (a == b || shortest[a][b] == INFINITY_COST));
            if (hop != NO_NEXT_HOP)
                CHECK(network->cost[a][hop] != NO_LINK &&
                      network->cost[a][hop] + shortest[hop][b] == shortest[a][b]);
        }
    }
}

static void read_network(tp_network *network, const char *path) {
    tp_list_of_link_connection_cost links;
    memset(network, 0, sizeof *network);
    network->size = 6;
    CHECK(load_link_config(path, &links) == 1);
    for (int i = 0; i < links.amount_of_links; i++) {
        tp_link_connection_cost link = links.links_connections_costs_list[i];
        network->cost[link.router_a_id][link.router_b_id] = link.cost;
        network->cost[link.router_b_id][link.router_a_id] = link.cost;
    }
    free(links.links_connections_costs_list);
}

static void test_table_of_the_note(void) {
    static const int cost[6] = {0, 10, 14, 12, 15, 20};
    static const int hop[6] = {NO_NEXT_HOP, 2, 2, 2, 2, 2};
    static tp_network network;
    read_network(&network, NULL);
    start_network(&network, true);
    CHECK(exchange_until_quiet(&network, true));
    for (int i = 0; i < 6; i++) {
        CHECK(find_route(&network.tables[1], i + 1)->cost == cost[i]);
        CHECK(find_route(&network.tables[1], i + 1)->next_hop_router_id == hop[i]);
    }
    check_shortest_paths(&network);
    FINISH("on links.config, router 1 ends with the costs 0 10 14 12 15 20, all through router 2");
}

static void random_network(tp_network *network) {
    memset(network, 0, sizeof *network);
    network->size = 2 + random_below(LARGEST - 1);
    int density = 1 + random_below(9);
    for (int a = 1; a <= network->size; a++)
        for (int b = a + 1; b <= network->size; b++)
            if (random_below(10) < density)
                network->cost[a][b] = network->cost[b][a] = 1 + random_below(30);
}

static void stop_router(tp_network *network, int router, bool poisoned_reverse) {
    network->stopped[router] = true;
    for (int other = 1; other <= network->size; other++) {
        network->on_the_way[router][other] = network->on_the_way[other][router] = false;
        if (lose_neighbour(&network->tables[other], router) > 0)
            announce(network, other, poisoned_reverse);
    }
}

static void test_random_networks(void) {
    static tp_network network;
    for (int i = 0; i < 500; i++) {
        bool poisoned_reverse = i % 2 == 0;
        random_network(&network);
        start_network(&network, poisoned_reverse);
        CHECK(exchange_until_quiet(&network, poisoned_reverse));
        check_shortest_paths(&network);

        int a = 1 + random_below(network.size);
        int b = 1 + random_below(network.size);
        if (network.cost[a][b] != NO_LINK) {
            network.cost[a][b] = network.cost[b][a] = 1 + random_below(60);
            if (change_link_cost(&network.tables[a], b, network.cost[a][b]) > 0)
                announce(&network, a, poisoned_reverse);
            if (change_link_cost(&network.tables[b], a, network.cost[a][b]) > 0)
                announce(&network, b, poisoned_reverse);
            CHECK(exchange_until_quiet(&network, poisoned_reverse));
            check_shortest_paths(&network);
        }

        stop_router(&network, 1 + random_below(network.size), poisoned_reverse);
        CHECK(exchange_until_quiet(&network, poisoned_reverse));
        check_shortest_paths(&network);
    }
    FINISH(
        "500 random networks converge to the cheapest paths, also after a cost changes and a router stops");
}

static void test_two_routers_left(void) {
    static tp_network network;
    long exchanges[2];
    for (int poisoned = 0; poisoned < 2; poisoned++) {
        memset(&network, 0, sizeof network);
        network.size = 3;
        network.cost[1][2] = network.cost[2][1] = network.cost[2][3] = network.cost[3][2] = 1;
        start_network(&network, poisoned == 1);
        CHECK(exchange_until_quiet(&network, poisoned == 1));
        network.exchanges = 0;
        stop_router(&network, 1, poisoned == 1);
        /* The worst order: 3 announces its old route before it hears the news. */
        announce(&network, 3, poisoned == 1);
        receive_vector(&network.tables[2], 3, &network.vectors[3][2]);
        network.on_the_way[3][2] = false;
        announce(&network, 2, poisoned == 1);
        CHECK(exchange_until_quiet(&network, poisoned == 1));
        check_shortest_paths(&network);
        exchanges[poisoned] = network.exchanges;
    }
    CHECK(exchanges[0] > 900 && exchanges[1] < 5);
    FINISH(
        "in the line 1 - 2 - 3 without router 1, the others count to 1000, and poisoned reverse avoids it");
}

static void test_route_stays(void) {
    static tp_network network;
    memset(&network, 0, sizeof network);
    network.size = 4; /* a square: two paths of cost 2 from 1 to 4 */
    network.cost[1][2] = network.cost[2][1] = network.cost[2][4] = network.cost[4][2] = 1;
    network.cost[1][3] = network.cost[3][1] = network.cost[3][4] = network.cost[4][3] = 1;
    start_network(&network, true);
    CHECK(exchange_until_quiet(&network, true));
    int hop = find_route(&network.tables[1], 4)->next_hop_router_id;
    for (int i = 0; i < 20; i++) {
        int from = 2 + i % 2;
        tp_distance_vector again = vector_for_neighbour(&network.tables[from], 1, true);
        CHECK(receive_vector(&network.tables[1], from, &again) == 0);
    }
    CHECK(find_route(&network.tables[1], 4)->next_hop_router_id == hop);
    FINISH("between two paths of the same cost, the next hop of today stays");
}

static void test_vectors_as_text(void) {
    tp_distance_vector vector = {.amount_of_distances = 3,
                                 .distances = {{1, 0}, {2, 10}, {9999, INFINITY_COST}}};
    char *text = vector_to_string(&vector);
    CHECK(strcmp(text, "1=0 2=10 9999=1000") == 0);
    tp_distance_vector read;
    CHECK(vector_from_string(text, &read) && read.amount_of_distances == 3 && read.distances[2].cost == 1000);
    CHECK(vector_from_string("", &read) && read.amount_of_distances == 0);
    free(text);
    static const char *const wrong[] = {"1",        "1=",      "=1",       "1=0,2=1", "1=0 1=2",
                                        "0=1",      "1=-1",    "1=1001",   "1=0x",    "12345=1",
                                        "1=999999", "1=0 2=b", "capybara", "1 0"};
    for (size_t i = 0; i < sizeof wrong / sizeof wrong[0]; i++)
        CHECK(!vector_from_string(wrong[i], &read));

    /* The largest vector: 32 routers with ids of four digits, none of which can be reached. */
    vector.amount_of_distances = MAX_ROUTERS;
    for (int i = 0; i < MAX_ROUTERS; i++)
        vector.distances[i] = (tp_distance){MAX_ROUTER_ID - i, INFINITY_COST};
    text = vector_to_string(&vector);
    tp_message message = new_message(text, "9999", "9998", TYPE_MESSAGE_CONTROL);
    char *datagram = to_string_message(message);
    CHECK(strlen(datagram) <= MAX_BUFFER_LEN);
    CHECK(vector_from_string(text, &read) && read.amount_of_distances == MAX_ROUTERS);
    char one_more[MAX_BUFFER_LEN];
    snprintf(one_more, sizeof one_more, "%s 1=0", text);
    CHECK(!vector_from_string(one_more, &read));
    free(datagram);
    destroy_message(&message);
    free(text);
    FINISH("a vector is text and back, a wrong one is refused, and the one of 32 routers fits in a datagram");
}

int main(void) {
    test_table_of_the_note();
    test_random_networks();
    test_two_routers_left();
    test_route_stays();
    test_vectors_as_text();
    return failures == 0 ? 0 : 1;
}
