/* Reads configuration files, right and wrong, and prints what load_link_config and load_router_config say. */
#include "../src/headers/link.h"
#include "../src/headers/router.h"
#include "check.h"
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define FILE_NAME "build/test.config"

static void write_file(const char *content) {
    FILE *file = fopen(FILE_NAME, "w");
    if (file == NULL) {
        perror(FILE_NAME);
        exit(1);
    }
    fputs(content, file);
    fclose(file);
}

static void test_files_of_the_program(void) {
    tp_list_of_link_connection_cost links;
    tp_list_of_routers routers;
    CHECK(load_link_config(NULL, &links) == 1);
    CHECK(load_router_config(NULL, &routers) == 1);
    CHECK(links.amount_of_links == 7 && routers.amount_of_routers == 6);
    for (int i = 0; i < links.amount_of_links; i++) {
        CHECK(get_router(&routers, links.links_connections_costs_list[i].router_a_id) != NULL);
        CHECK(get_router(&routers, links.links_connections_costs_list[i].router_b_id) != NULL);
    }
    CHECK(get_router(&routers, 4)->port_number == 25004);
    CHECK(strcmp(get_router(&routers, 4)->ip_address, "127.0.0.1") == 0);
    CHECK(get_router(&routers, 7) == NULL);

    /* The line "2 4 2" gives a neighbour to 2 and another to 4. */
    tp_list_of_linked_routers neighbours = list_neighbours(&links, 4);
    CHECK(neighbours.links_amount == 3);
    CHECK(find_if_router_is_linked(&neighbours, 2)->cost == 2);
    CHECK(find_if_router_is_linked(&neighbours, 6)->cost == 10);
    CHECK(find_if_router_is_linked(&neighbours, 1) == NULL);
    free(neighbours.list_linked_router);
    free(links.links_connections_costs_list);
    free(routers.routers);
    FINISH("the configuration of the program has 6 routers and 7 links between them");
}

static void test_comments_and_spaces(void) {
    write_file("# the capybaras of the lake\n\n  1\t2 3   # by the bridge\n2 3 4\r\n \t \n3 1 999");
    tp_list_of_link_connection_cost links;
    CHECK(load_link_config(FILE_NAME, &links) == 1);
    CHECK(links.amount_of_links == 3);
    CHECK(links.links_connections_costs_list[0].cost == 3);
    CHECK(links.links_connections_costs_list[2].router_a_id == 3 &&
          links.links_connections_costs_list[2].cost == 999);
    free(links.links_connections_costs_list);
    FINISH("comments, empty lines, tabs, CRLF and a last line without its end are accepted");
}

static void test_wrong_files(void) {
    static const char *const wrong_links[] = {"1 2\n",       "1 2 3 4\n",       "1 two 3\n", "0 2 3\n",
                                              "1 10000 3\n", "1 1 3\n",         "1 2 0\n",   "1 2 -1\n",
                                              "1 2 1000\n",  "1 2 3\n\n2 1 5\n"};
    static const char *const wrong_routers[] = {
        "1 25001\n",           "1 25001 127.0.0.1 x\n",
        "0 25001 127.0.0.1\n", "1 0 127.0.0.1\n",
        "1 65536 127.0.0.1\n", "1 25001 127.0.0\n",
        "1 25001 localhost\n", "1 25001 127.0.0.1\n1 25002 127.0.0.1\n"};
    for (size_t i = 0; i < sizeof wrong_links / sizeof wrong_links[0]; i++) {
        tp_list_of_link_connection_cost links;
        write_file(wrong_links[i]);
        CHECK(load_link_config(FILE_NAME, &links) == 0);
        CHECK(links.links_connections_costs_list == NULL && links.amount_of_links == 0);
    }
    for (size_t i = 0; i < sizeof wrong_routers / sizeof wrong_routers[0]; i++) {
        tp_list_of_routers routers;
        write_file(wrong_routers[i]);
        CHECK(load_router_config(FILE_NAME, &routers) == 0);
        CHECK(routers.routers == NULL && routers.amount_of_routers == 0);
    }
    tp_list_of_routers routers;
    CHECK(load_router_config("build/no-such-file.config", &routers) == 0);
    FINISH("a wrong file is refused, with the line and the reason above");
}

static void test_too_many_routers(void) {
    char content[MAX_ROUTERS * 40 + 80] = "";
    for (int i = 1; i <= MAX_ROUTERS + 1; i++)
        snprintf(content + strlen(content), sizeof content - strlen(content), "%d %d 127.0.0.1\n", i,
                 25000 + i);
    write_file(content);
    tp_list_of_routers routers;
    CHECK(load_router_config(FILE_NAME, &routers) == 0);
    char line[401];
    memset(line, ' ', sizeof line);
    line[sizeof line - 1] = '\0';
    write_file(line);
    tp_list_of_link_connection_cost links;
    CHECK(load_link_config(FILE_NAME, &links) == 0);
    FINISH("a network of 33 routers and a line of 400 characters are refused");
}

int main(void) {
    /* The problems go to the standard error: in the same place as the rest, in order. */
    setvbuf(stdout, NULL, _IONBF, 0);
    dup2(STDOUT_FILENO, STDERR_FILENO);
    test_files_of_the_program();
    test_comments_and_spaces();
    test_wrong_files();
    test_too_many_routers();
    remove(FILE_NAME);
    return failures == 0 ? 0 : 1;
}
