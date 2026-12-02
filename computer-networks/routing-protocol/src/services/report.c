#include "../headers/report.h"
#include "../headers/custom_string.h"
#include <stdio.h>
#include <time.h>

long long now_ms(void) {
    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    return (long long)now.tv_sec * 1000 + now.tv_nsec / 1000000;
}

static const char *color(const tp_report *report, const char *code) {
    return report->colors ? code : "";
}

// The beginning of a line: {"time_ms":12,"router":1,"event":"NAME" or [  0.012 s] router 1:
static void start_line(const tp_report *report, const char *event) {
    long long elapsed = now_ms() - report->start_ms;
    if (report->as_json)
        printf("{\"time_ms\":%lld,\"router\":%d,\"event\":\"%s\"", elapsed, report->router_id, event);
    else
        printf("%s[%7.3f s]%s router %d: ", color(report, ANSI_EFFECT_DIM), (double)elapsed / 1000,
               color(report, ANSI_EFFECT_RESET), report->router_id);
}

static void end_line(const tp_report *report) {
    puts(report->as_json ? "}" : "");
    fflush(stdout);
}

void report_started(const tp_report *report, int port, int amount_of_neighbours) {
    start_line(report, "started");
    if (report->as_json)
        printf(",\"port\":%d", port);
    else
        printf("listening on UDP port %d, %d %s", port, amount_of_neighbours,
               amount_of_neighbours == 1 ? "neighbour" : "neighbours");
    end_line(report);
}

static void print_table_as_json(const tp_routing_table *table) {
    printf(",\"routes\":{");
    for (int i = 0; i < table->amount_of_routes; i++) {
        const tp_route *route = &table->routes[i];
        printf("%s\"%d\":", i == 0 ? "" : ",", route->destination_router_id);
        if (route->cost < INFINITY_COST)
            printf("[%d,%d]", route->cost, route->next_hop_router_id);
        else
            printf("null");
    }
    putchar('}');
}

void report_table(const tp_report *report, const tp_routing_table *table, int changes) {
    start_line(report, "table");
    if (report->as_json) {
        printf(",\"changes\":%d", changes);
        print_table_as_json(table);
        end_line(report);
        return;
    }
    if (changes > 0)
        printf("%d %s changed", changes, changes == 1 ? "route" : "routes");
    else
        printf("the routing table");
    printf("\n%s   to   cost   next hop%s\n", color(report, ANSI_EFFECT_BOLD),
           color(report, ANSI_EFFECT_RESET));
    for (int i = 0; i < table->amount_of_routes; i++) {
        const tp_route *route = &table->routes[i];
        if (route->destination_router_id == table->router_id)
            printf("%5d %6d   itself\n", route->destination_router_id, route->cost);
        else if (route->cost < INFINITY_COST)
            printf("%5d %6d   %d\n", route->destination_router_id, route->cost, route->next_hop_router_id);
        else
            printf("%5d %s%6s   no path%s\n", route->destination_router_id,
                   color(report, ANSI_FOREGROUND_RED), "-", color(report, ANSI_EFFECT_RESET));
    }
    fflush(stdout);
}

void report_neighbour(const tp_report *report, int neighbour_id, const char *state, const char *reason) {
    start_line(report, "neighbour");
    if (report->as_json)
        printf(",\"neighbour\":%d,\"state\":\"%s\",\"reason\":\"%s\"", neighbour_id, state, reason);
    else
        printf("%sneighbour %d is %s%s: %s",
               color(report, state[0] == 'u' ? ANSI_FOREGROUND_GREEN : ANSI_FOREGROUND_RED), neighbour_id,
               state, color(report, ANSI_EFFECT_RESET), reason);
    end_line(report);
}

static void start_message_line(const tp_report *report, const char *event, const tp_message *message) {
    start_line(report, event);
    if (report->as_json) {
        printf(",\"origin\":%s,\"destination\":%s,\"time_to_live\":%d,\"text\":",
               message->header.origin_router_id, message->header.destination_router_id,
               message->header.time_to_live);
        write_json_string(stdout, message->payload.payload_data);
    } else {
        printf("message from %s to %s ", message->header.origin_router_id,
               message->header.destination_router_id);
    }
}

void report_delivered(const tp_report *report, const tp_message *message) {
    start_message_line(report, "delivered", message);
    if (!report->as_json) {
        int hops = DEFAULT_TIME_TO_LIVE - message->header.time_to_live;
        printf("%sarrived%s after %d %s: ", color(report, ANSI_FOREGROUND_GREEN),
               color(report, ANSI_EFFECT_RESET), hops, hops == 1 ? "hop" : "hops");
        // Escaped, so that a message cannot send control sequences to the terminal of who reads it
        write_json_string(stdout, message->payload.payload_data);
    }
    end_line(report);
}

void report_forwarded(const tp_report *report, const tp_message *message, int next_hop) {
    start_message_line(report, "forwarded", message);
    printf(report->as_json ? ",\"next_hop\":%d" : "passed on to %d", next_hop);
    end_line(report);
}

void report_dropped(const tp_report *report, const tp_message *message, const char *reason) {
    start_message_line(report, "dropped", message);
    if (report->as_json)
        printf(",\"reason\":\"%s\"", reason);
    else
        printf("%sdropped%s: %s", color(report, ANSI_FOREGROUND_RED), color(report, ANSI_EFFECT_RESET),
               reason);
    end_line(report);
}

void report_stopped(const tp_report *report, unsigned long control_sent, unsigned long control_received,
                    unsigned long ignored) {
    start_line(report, "stopped");
    printf(report->as_json ? ",\"control_sent\":%lu,\"control_received\":%lu,\"ignored\":%lu"
                           : "stopped; %lu vectors sent, %lu received, %lu datagrams ignored",
           control_sent, control_received, ignored);
    end_line(report);
}
