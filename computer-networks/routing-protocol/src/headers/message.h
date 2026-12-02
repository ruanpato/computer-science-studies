#ifndef MESSAGE_H
#define MESSAGE_H

#include <stdbool.h>

#define TYPE_MESSAGE_CONTROL "MESSAGE_CONTROL"
#define TYPE_MESSAGE_DATA "MESSAGE_DATA"
// What a person types in the console of a router. It never goes to the network.
#define TYPE_MESSAGE_COMMAND "MESSAGE_COMMAND"

// How many times a message may be passed on: a path without cycles never needs more
#define DEFAULT_TIME_TO_LIVE 32

typedef struct message_header {
    char *destination_router_id;
    char *origin_router_id;
    char *type;
    int time_to_live;
} tp_header_message;

typedef struct message {
    tp_header_message header;
    union payload {
        char *payload_data; // the text of a data message, or the distance vector of a control message
    } payload;
    int received_from; // the neighbour that sent it, or 0; it is not part of what goes to the network
} tp_message;

tp_message new_message(const char payload[], const char destination_router_id[],
                       const char origin_router_id[], const char type[]);
// Free the strings of the message
void destroy_message(tp_message *message);

// The message as JSON, in memory that the caller frees
char *to_string_message(tp_message message);
// Read a message written by to_string_message, or by any other program, as JSON.
// Returns true if it succeeds; otherwise there is nothing to free.
bool parse_message(const char *text, tp_message *message);

#endif
