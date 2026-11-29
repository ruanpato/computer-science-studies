#include "../headers/message.h"
#include <stdio.h>
#include <stdio_ext.h>
#include <stdlib.h>
#include <string.h>

tp_message new_message(char payload[], char destination_router_id[], char origin_router_id[], char type[]) {
    tp_message message;
    // payload
    message.payload.payload_data = (char *)malloc(strlen(payload) + 1);
    strcpy(message.payload.payload_data, payload);

    // destination_router_id
    message.header.destination_router_id = (char *)malloc(strlen(destination_router_id) + 1);
    strcpy(message.header.destination_router_id, destination_router_id);

    // origin_router_id
    message.header.origin_router_id = (char *)malloc(strlen(origin_router_id) + 1);
    strcpy(message.header.origin_router_id, origin_router_id);

    // type
    message.header.type = (char *)malloc(strlen(type) + 1);
    strcpy(message.header.type, type);

    return message;
}

char *to_string_message(tp_message message) {
    size_t message_as_string_length = 201 + strlen(message.header.destination_router_id) +
                                      strlen(message.header.origin_router_id) + strlen(message.header.type) +
                                      strlen(message.payload.payload_data);
    char *message_as_string = (char *)malloc(message_as_string_length);
    strcpy(message_as_string, "{\n  \"header\": {\n");
    strcat(message_as_string, "    \"destination_router_id\": \"");
    strcat(message_as_string, message.header.destination_router_id);
    strcat(message_as_string, "\",\n    \"origin_router_id\": \"");
    strcat(message_as_string, message.header.origin_router_id);
    strcat(message_as_string, "\",\n    \"type\": \"");
    strcat(message_as_string, message.header.type);
    strcat(message_as_string, "\"\n  },\n  \"payload\": \"");
    strcat(message_as_string, message.payload.payload_data);
    strcat(message_as_string, "\"\n}\n");
    return message_as_string;
}
