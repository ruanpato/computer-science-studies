#ifndef MESSAGE_H
#define MESSAGE_H

#define TYPE_MESSAGE_CONTROL "MESSAGE_CONTROL";
#define TYPE_MESSAGE_DATA "MESSAGE_DATA";

typedef struct message_header {
    char *destination_router_id;
    char *origin_router_id;
    char *type;
} tp_header_message;

typedef struct message {
    tp_header_message header;
    union payload {
        char *payload_data;
        // tp_distance_vector* payload_routing;
    } payload;
} tp_message;

tp_message new_message(char payload[], char destination_router_id[], char origin_router_id[], char type[]);
int copy_message(tp_message *target, const tp_message *origin); // TODO Returns 1 if it succeeds, otherwise 0
char *to_string_message(tp_message message);
char *get_message_type(tp_message message);
void show_routing_of_control_message(
    tp_message message); // TODO show all routing if the message is of type = CONTROL_MESSAGE

#endif
