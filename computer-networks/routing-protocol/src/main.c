#include "headers/link.h"
#include "headers/router.h"
#include "headers/routing_process.h"
#include <getopt.h>
#include <stdio.h>
#include <stdlib.h>

#define PROGRAM "sockets-and-routing"

static void print_help(void) {
    printf(
        "Usage: " PROGRAM " [options] ROUTER\n"
        "Runs one router of the network. It exchanges distance vectors with its neighbours over UDP, prints "
        "its\n"
        "routing table when it changes and passes messages on. Type help while it runs for its commands.\n\n"
        "  --links FILE          links and their costs (default " DEFAULT_LINKS_CONFIG_FILE_PATH ")\n"
        "  --routers FILE        port and address of each router (default " DEFAULT_ROUTER_CONFIG_FILE_PATH
        ")\n"
        "  --interval MS         time between two vectors to each neighbour (default 1000)\n"
        "  --timeout MS          silence after which a link has failed (default 3500)\n"
        "  --no-poisoned-reverse announce every route to every neighbour, to watch the count to infinity\n"
        "  --json                print one JSON object per line\n"
        "  --socket FD           use this UDP socket, already open and bound, for a program that starts "
        "routers\n"
        "  --no-color            plain output (also NO_COLOR=1)\n"
        "  --help                this text\n\n"
        "The script scripts/network.py starts every router of a file of links and talks to them.\n");
}

static int read_number(const char *name, const char *text, int low, int high) {
    char *end = NULL;
    long value = strtol(text, &end, 10);
    if (end == text || *end != '\0' || value < low || value > high) {
        fprintf(stderr,
                "%s must be a number from %d to %d, not '%s'.\nRun " PROGRAM " --help for the options.\n",
                name, low, high, text);
        exit(2);
    }
    return (int)value;
}

int main(int argc, char **argv) {
    static const struct option names[] = {
        {"links", required_argument, NULL, 'l'},
        {"routers", required_argument, NULL, 'r'},
        {"interval", required_argument, NULL, 'i'},
        {"timeout", required_argument, NULL, 't'},
        {"no-poisoned-reverse", no_argument, NULL, 'p'},
        {"json", no_argument, NULL, 'j'},
        {"socket", required_argument, NULL, 's'},
        {"no-color", no_argument, NULL, 'c'},
        {"help", no_argument, NULL, 'h'},
        {NULL, 0, NULL, 0},
    };
    tp_routing_options options = {
        .interval_ms = 1000, .timeout_ms = 3500, .poisoned_reverse = true, .socket = -1};
    int option;
    while ((option = getopt_long(argc, argv, "", names, NULL)) != -1) {
        switch (option) {
        case 'l':
            options.links_path = optarg;
            break;
        case 'r':
            options.routers_path = optarg;
            break;
        case 'i':
            options.interval_ms = read_number("--interval", optarg, 1, 600000);
            break;
        case 't':
            options.timeout_ms = read_number("--timeout", optarg, 1, 3600000);
            break;
        case 'p':
            options.poisoned_reverse = false;
            break;
        case 'j':
            options.as_json = true;
            break;
        case 's':
            options.socket = read_number("--socket", optarg, 0, 65535);
            break;
        case 'c':
            options.no_color = true;
            break;
        case 'h':
            print_help();
            return 0;
        default:
            fprintf(stderr, "Run " PROGRAM " --help for the options.\n");
            return 2;
        }
    }
    if (optind + 1 != argc) {
        fprintf(stderr, "Give the id of one router, such as 1.\nRun " PROGRAM " --help for the options.\n");
        return 2;
    }
    if (options.timeout_ms <= options.interval_ms) {
        fprintf(stderr,
                "--timeout has to be longer than --interval, or every link fails between two vectors.\n");
        return 2;
    }
    options.router_id = read_number("The router", argv[optind], 1, MAX_ROUTER_ID);
    return run_router(&options);
}
