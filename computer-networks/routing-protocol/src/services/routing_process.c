#include "../headers/routing_process.h"
#include "../headers/custom_string.h"
#include "../headers/distributed_bellman_ford.h"
#include "../headers/message.h"
#include "../headers/queue.h"
#include "../headers/report.h"
#include "../headers/socket.h"
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

// Three threads: one takes datagrams from the socket, one takes lines from the standard input, and the main
// one routes. The first two only push messages to the queue, so the table and the clocks belong to the main
// thread.

typedef struct neighbour_link {
    tp_socket destination;
    long long heard_ms; // when its last vector came
    bool cut;           // the link is cut on purpose: nothing goes out and what comes in is thrown away
} tp_neighbour_link;

typedef struct routing_process {
    const tp_routing_options *options;
    tp_list_of_routers routers;
    tp_routing_table table;
    tp_neighbour_link links[MAX_ROUTERS]; // in the order of table.neighbours
    tp_socket socket;
    tp_struct_queue *queue;
    tp_report report;
    int stop_pipe[2];
    atomic_ulong ignored;
    unsigned long control_sent;
    unsigned long control_received;
    long long next_vectors_ms;
    bool vectors_are_late; // the table changed after the last vectors
    bool running;
} tp_routing_process;

// ######## THE RECEIVER THREAD ########

// The number in the text, or 0 if it is not the id of a router
static int read_router_id(const char *text) {
    char *end = NULL;
    long value = strtol(text, &end, 10);
    return end != text && *end == '\0' && value >= 1 && value <= MAX_ROUTER_ID ? (int)value : 0;
}

// The neighbour that has this address, or 0: a router listens to its neighbours and to nobody else
static int neighbour_with_address(const tp_routing_process *process, const tp_socket *sender) {
    for (int i = 0; i < process->table.amount_of_neighbours; i++) {
        const struct sockaddr_in *address = &process->links[i].destination.address;
        if (address->sin_port == sender->address.sin_port &&
            address->sin_addr.s_addr == sender->address.sin_addr.s_addr)
            return process->table.neighbours[i].router_id;
    }
    return 0;
}

static bool is_acceptable(const tp_message *message) {
    int origin = read_router_id(message->header.origin_router_id);
    if (origin == 0 || read_router_id(message->header.destination_router_id) == 0)
        return false;
    if (strcmp(message->header.type, TYPE_MESSAGE_CONTROL) == 0)
        return origin == message->received_from;
    return strcmp(message->header.type, TYPE_MESSAGE_DATA) == 0;
}

static void receive_one(tp_routing_process *process) {
    tp_socket sender;
    tp_message message;
    char *text = retrieve_message_socket(&process->socket, &sender);
    int neighbour = text == NULL ? 0 : neighbour_with_address(process, &sender);
    bool accepted = false;
    if (neighbour != 0 && parse_message(text, &message)) {
        message.received_from = neighbour;
        if (is_acceptable(&message))
            accepted = push_queue(process->queue, message);
        else
            destroy_message(&message);
    }
    free(text);
    if (!accepted)
        atomic_fetch_add(&process->ignored, 1);
}

static void *receive_datagrams(void *argument) {
    tp_routing_process *process = argument;
    struct pollfd entries[2] = {{.fd = process->socket.socket, .events = POLLIN},
                                {.fd = process->stop_pipe[0], .events = POLLIN}};
    while (entries[1].revents == 0) {
        if (poll(entries, 2, -1) < 0) {
            if (errno != EINTR)
                die("poll()");
            entries[1].revents = 0;
            continue;
        }
        if (entries[0].revents != 0)
            receive_one(process);
    }
    return NULL;
}

// ######## THE CONSOLE THREAD ########

static void *read_console(void *argument) {
    tp_routing_process *process = argument;
    char *line = NULL;
    size_t capacity = 0;
    bool open = true;
    while (open) {
        open = getline(&line, &capacity, stdin) >= 0;
        if (open)
            line[strcspn(line, "\r\n")] = '\0';
        // At the end of the input nobody can talk to this router any more, so it stops
        const char *command = open ? line : "quit";
        open = open && strcmp(line, "quit") != 0;
        while (!push_queue(process->queue, new_message(command, "", "", TYPE_MESSAGE_COMMAND)))
            poll(NULL, 0, 10); // a command is not lost when the queue is full of datagrams
    }
    free(line);
    return NULL;
}

// ######## THE MAIN THREAD ########

static void send_vectors(tp_routing_process *process) {
    char origin[12];
    snprintf(origin, sizeof origin, "%d", process->table.router_id);
    for (int i = 0; i < process->table.amount_of_neighbours; i++) {
        int neighbour = process->table.neighbours[i].router_id;
        if (process->links[i].cut)
            continue;
        tp_distance_vector vector =
            vector_for_neighbour(&process->table, neighbour, process->options->poisoned_reverse);
        char destination[12];
        snprintf(destination, sizeof destination, "%d", neighbour);
        char *payload = vector_to_string(&vector);
        tp_message message = new_message(payload, destination, origin, TYPE_MESSAGE_CONTROL);
        char *text = to_string_message(message);
        // A datagram that the system refuses is like one that the network loses: the next one goes at its
        // time
        process->control_sent += send_message_socket(&process->socket, &process->links[i].destination, text);
        free(text);
        free(payload);
        destroy_message(&message);
    }
    process->vectors_are_late = false;
    process->next_vectors_ms = now_ms() + process->options->interval_ms;
}

static void table_changed(tp_routing_process *process, int changes) {
    if (changes == 0)
        return;
    report_table(&process->report, &process->table, changes);
    process->vectors_are_late = true;
}

static tp_neighbour_link *link_to(tp_routing_process *process, int neighbour_id) {
    tp_neighbour *neighbour = find_neighbour(&process->table, neighbour_id);
    return neighbour == NULL ? NULL : &process->links[neighbour - process->table.neighbours];
}

static void handle_vector(tp_routing_process *process, const tp_message *message) {
    tp_distance_vector vector;
    if (!vector_from_string(message->payload.payload_data, &vector)) {
        atomic_fetch_add(&process->ignored, 1);
        return;
    }
    process->control_received++;
    link_to(process, message->received_from)->heard_ms = now_ms();
    if (!find_neighbour(&process->table, message->received_from)->reachable) {
        report_neighbour(&process->report, message->received_from, "up", "a vector came");
        process->vectors_are_late = true; // it may have just started, with nothing in its table
    }
    table_changed(process, receive_vector(&process->table, message->received_from, &vector));
}

// A data message that came from a neighbour or from the console: it is for this router, or goes one hop
// further
static void handle_data(tp_routing_process *process, tp_message *message) {
    int destination = read_router_id(message->header.destination_router_id);
    if (destination == process->table.router_id) {
        report_delivered(&process->report, message);
        return;
    }
    const tp_route *route = find_route(&process->table, destination);
    if (route == NULL) {
        report_dropped(&process->report, message, "there is no such router");
    } else if (route->next_hop_router_id == NO_NEXT_HOP) {
        report_dropped(&process->report, message, "there is no path");
    } else if (message->header.time_to_live == 0) {
        report_dropped(&process->report, message, "its time to live ended");
    } else {
        message->header.time_to_live--;
        char *text = to_string_message(*message);
        if (send_message_socket(&process->socket, &link_to(process, route->next_hop_router_id)->destination,
                                text)) {
            report_forwarded(&process->report, message, route->next_hop_router_id);
        } else {
            message->header.time_to_live++; // it did not take this hop
            report_dropped(&process->report, message, "it does not fit in a datagram");
        }
        free(text);
    }
}

static void print_help(void) {
    puts("  send ROUTER TEXT      send a message along the routes\n"
         "  table                 print the routing table\n"
         "  cut NEIGHBOUR         cut the link with a neighbour, on this side\n"
         "  restore NEIGHBOUR     put it back\n"
         "  cost NEIGHBOUR COST   change the cost of the link, on this side\n"
         "  help                  this text\n"
         "  quit                  stop the router, without a word to the others");
    fflush(stdout);
}

// Runs "name NEIGHBOUR" or "name NEIGHBOUR COST". Returns false if the neighbour or the cost is not right.
static bool change_link(tp_routing_process *process, const char *name, int neighbour, int cost) {
    tp_neighbour_link *link = link_to(process, neighbour);
    if (link == NULL)
        return false;
    if (strcmp(name, "cut") == 0) {
        link->cut = true;
        if (find_neighbour(&process->table, neighbour)->reachable)
            report_neighbour(&process->report, neighbour, "lost", "the link was cut");
        table_changed(process, lose_neighbour(&process->table, neighbour));
    } else if (strcmp(name, "restore") == 0) {
        link->cut = false;
        process->vectors_are_late = true;
    } else if (cost >= 1 && cost < INFINITY_COST) {
        table_changed(process, change_link_cost(&process->table, neighbour, cost));
    } else {
        return false;
    }
    return true;
}

// Runs "send ROUTER TEXT": the text is all that comes after the space. Returns false if the router is not
// right.
static bool send_text(tp_routing_process *process, const char *arguments) {
    int router = 0;
    int length = 0;
    if (sscanf(arguments, "%d%n", &router, &length) != 1 || router < 1 || router > MAX_ROUTER_ID ||
        arguments[length] != ' ')
        return false;
    char origin[12];
    char destination[12];
    snprintf(origin, sizeof origin, "%d", process->table.router_id);
    snprintf(destination, sizeof destination, "%d", router);
    tp_message message = new_message(arguments + length + 1, destination, origin, TYPE_MESSAGE_DATA);
    handle_data(process, &message);
    destroy_message(&message);
    return true;
}

static void handle_command(tp_routing_process *process, const char *line) {
    char name[12] = "";
    int length = 0;
    if (sscanf(line, "%11s%n", name, &length) != 1)
        return; // an empty line
    const char *arguments = line + length;
    int neighbour = 0;
    int cost = 0;
    char rest;
    int numbers = sscanf(arguments, "%d %d %c", &neighbour, &cost, &rest);
    bool done = true;
    if (strcmp(name, "quit") == 0)
        process->running = false;
    else if (strcmp(name, "table") == 0)
        report_table(&process->report, &process->table, 0);
    else if (strcmp(name, "help") == 0)
        print_help();
    else if (strcmp(name, "send") == 0)
        done = send_text(process, arguments);
    else if (strcmp(name, "cut") == 0 || strcmp(name, "restore") == 0)
        done = numbers == 1 && change_link(process, name, neighbour, 0);
    else
        done = strcmp(name, "cost") == 0 && numbers == 2 && change_link(process, name, neighbour, cost);
    if (!done)
        fprintf(stderr,
                "Can't do '%s'. Type help for the commands; cut, restore and cost take a neighbour.\n", line);
}

static void handle_message(tp_routing_process *process, tp_message *message) {
    if (strcmp(message->header.type, TYPE_MESSAGE_COMMAND) == 0)
        handle_command(process, message->payload.payload_data);
    else if (link_to(process, message->received_from)->cut)
        return; // the link is cut, so the message never came
    else if (strcmp(message->header.type, TYPE_MESSAGE_CONTROL) == 0)
        handle_vector(process, message);
    else
        handle_data(process, message);
}

static void lose_silent_neighbours(tp_routing_process *process) {
    long long now = now_ms();
    for (int i = 0; i < process->table.amount_of_neighbours; i++) {
        tp_neighbour *neighbour = &process->table.neighbours[i];
        if (neighbour->reachable && now - process->links[i].heard_ms >= process->options->timeout_ms) {
            report_neighbour(&process->report, neighbour->router_id, "lost", "no vector came in time");
            table_changed(process, lose_neighbour(&process->table, neighbour->router_id));
        }
    }
}

// How long the main thread may sleep: until the next vectors, or until a neighbour has been silent for too
// long
static int time_to_sleep(const tp_routing_process *process) {
    long long wake = process->next_vectors_ms;
    for (int i = 0; i < process->table.amount_of_neighbours; i++) {
        long long limit = process->links[i].heard_ms + process->options->timeout_ms;
        if (process->table.neighbours[i].reachable && limit < wake)
            wake = limit;
    }
    long long sleep = wake - now_ms();
    return sleep > 0 ? (int)sleep : 0;
}

static void route_messages(tp_routing_process *process) {
    while (process->running) {
        tp_message message;
        // The vectors of a change wait until the queue is empty, so that one vector carries the result of all
        // the messages that were there. A neighbour is only declared silent when nothing of it waits in the
        // queue.
        if (take_queue(process->queue, &message, process->vectors_are_late ? 0 : time_to_sleep(process))) {
            handle_message(process, &message);
            destroy_message(&message);
        } else {
            lose_silent_neighbours(process);
            if (process->vectors_are_late)
                send_vectors(process);
        }
        if (now_ms() >= process->next_vectors_ms)
            send_vectors(process);
    }
}

// ######## START AND END ########

static bool load_configuration(tp_routing_process *process) {
    const tp_routing_options *options = process->options;
    tp_list_of_link_connection_cost links;
    if (!load_router_config(options->routers_path, &process->routers))
        return false;
    if (!load_link_config(options->links_path, &links))
        return false;
    bool found = get_router(&process->routers, options->router_id) != NULL;
    if (!found)
        fprintf(stderr, "Router %d is not in the file of routers.\n", options->router_id);
    tp_list_of_linked_routers neighbours = list_neighbours(&links, options->router_id);
    for (int i = 0; i < neighbours.links_amount && found; i++) {
        tp_router *router = get_router(&process->routers, neighbours.list_linked_router[i].linked_router_id);
        found = router != NULL;
        if (found)
            process->links[i].destination = create_destination(router->ip_address, router->port_number);
        else
            fprintf(stderr, "Router %d has a link with %d, which is not in the file of routers.\n",
                    options->router_id, neighbours.list_linked_router[i].linked_router_id);
    }
    if (found)
        start_routing_table(&process->table, options->router_id, &process->routers, &neighbours);
    free(neighbours.list_linked_router);
    free(links.links_connections_costs_list);
    return found;
}

static void open_socket(tp_routing_process *process) {
    tp_router *router = get_router(&process->routers, process->options->router_id);
    if (process->options->socket < 0) {
        process->socket = create_new_socket(router->ip_address, router->port_number);
        bind_socket(&process->socket);
    } else {
        process->socket = create_destination(router->ip_address, router->port_number);
        process->socket.socket = process->options->socket;
    }
    // poll() may announce a datagram that the system then throws away: without this, recvfrom() would wait
    fcntl(process->socket.socket, F_SETFL, fcntl(process->socket.socket, F_GETFL) | O_NONBLOCK);
}

static bool colors_wanted(const tp_routing_options *options) {
    const char *no_color = getenv("NO_COLOR");
    return !options->no_color && (no_color == NULL || no_color[0] == '\0') && isatty(STDOUT_FILENO);
}

int run_router(const tp_routing_options *options) {
    static tp_routing_process process;
    process.options = options;
    if (!load_configuration(&process)) {
        free(process.routers.routers);
        return 1;
    }
    open_socket(&process);
    process.queue = new_queue();
    process.report = (tp_report){options->router_id, options->as_json, colors_wanted(options), now_ms()};
    process.running = true;
    if (pipe(process.stop_pipe) != 0)
        die("pipe()");
    report_started(&process.report, ntohs(process.socket.address.sin_port),
                   process.table.amount_of_neighbours);

    pthread_t receiver;
    pthread_t console;
    if (pthread_create(&receiver, NULL, receive_datagrams, &process) != 0 ||
        pthread_create(&console, NULL, read_console, &process) != 0)
        die("pthread_create()");
    send_vectors(&process);
    route_messages(&process);

    // The console thread ended by itself, with the line that stopped the router
    close(process.stop_pipe[1]);
    pthread_join(receiver, NULL);
    pthread_join(console, NULL);
    report_stopped(&process.report, process.control_sent, process.control_received,
                   atomic_load(&process.ignored));
    close(process.stop_pipe[0]);
    close(process.socket.socket);
    destroy_queue(process.queue);
    free(process.routers.routers);
    return 0;
}
