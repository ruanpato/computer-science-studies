#ifndef REPORT_H
#define REPORT_H

#include "distributed_bellman_ford.h"
#include "message.h"
#include <stdbool.h>

// What a router prints: text for people, or one JSON object per line for a program. Each line has the time
// since the router started and its id.

typedef struct report {
    int router_id;
    bool as_json;
    bool colors;
    long long start_ms;
} tp_report;

void report_started(const tp_report *report, int port, int amount_of_neighbours);
void report_table(const tp_report *report, const tp_routing_table *table, int changes);
// "up" when the first vector of a neighbour comes, "lost" when the link fails
void report_neighbour(const tp_report *report, int neighbour_id, const char *state, const char *reason);
void report_delivered(const tp_report *report, const tp_message *message);
void report_forwarded(const tp_report *report, const tp_message *message, int next_hop);
void report_dropped(const tp_report *report, const tp_message *message, const char *reason);
void report_stopped(const tp_report *report, unsigned long control_sent, unsigned long control_received,
                    unsigned long ignored);

// Milliseconds of a clock that never goes back
long long now_ms(void);

#endif
