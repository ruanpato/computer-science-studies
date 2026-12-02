#include "../headers/message.h"
#include "../headers/custom_string.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

tp_message new_message(const char payload[], const char destination_router_id[],
                       const char origin_router_id[], const char type[]) {
    tp_message message;
    message.payload.payload_data = copy_string(payload);
    message.header.destination_router_id = copy_string(destination_router_id);
    message.header.origin_router_id = copy_string(origin_router_id);
    message.header.type = copy_string(type);
    message.header.time_to_live = DEFAULT_TIME_TO_LIVE;
    message.received_from = 0;
    return message;
}

void destroy_message(tp_message *message) {
    free(message->payload.payload_data);
    free(message->header.destination_router_id);
    free(message->header.origin_router_id);
    free(message->header.type);
    memset(message, 0, sizeof *message);
}

char *to_string_message(tp_message message) {
    char *message_as_string = NULL;
    size_t length = 0;
    FILE *output = open_memstream(&message_as_string, &length);
    if (output == NULL) {
        perror("open_memstream()");
        exit(1);
    }
    fputs("{\n  \"header\": {\n    \"destination_router_id\": ", output);
    write_json_string(output, message.header.destination_router_id);
    fputs(",\n    \"origin_router_id\": ", output);
    write_json_string(output, message.header.origin_router_id);
    fputs(",\n    \"type\": ", output);
    write_json_string(output, message.header.type);
    fprintf(output, ",\n    \"time_to_live\": %d\n  },\n  \"payload\": ", message.header.time_to_live);
    write_json_string(output, message.payload.payload_data);
    fputs("\n}\n", output);
    if (fclose(output) != 0) {
        perror("fclose()");
        exit(1);
    }
    return message_as_string;
}

// ######## READING JSON ########
// Only what a message needs: objects with known names, strings and one number. Each function moves *cursor
// past what it read and returns false at the first thing that should not be there.

static void skip_spaces(const char **cursor) {
    *cursor += strspn(*cursor, " \t\r\n");
}

static bool read_character(const char **cursor, char expected) {
    skip_spaces(cursor);
    if (**cursor != expected)
        return false;
    (*cursor)++;
    return true;
}

// The four hexadecimal digits of a \uXXXX, or -1
static long read_hexadecimal(const char **cursor) {
    long value = 0;
    for (int i = 0; i < 4; i++) {
        char c = **cursor;
        if (c >= '0' && c <= '9')
            value = value * 16 + (c - '0');
        else if (c >= 'a' && c <= 'f')
            value = value * 16 + (c - 'a') + 10;
        else if (c >= 'A' && c <= 'F')
            value = value * 16 + (c - 'A') + 10;
        else
            return -1;
        (*cursor)++;
    }
    return value;
}

// Writes the character in UTF-8 and returns where it ends. A character outside the first 65536 comes as two
// \uXXXX, a high and a low surrogate.
static char *read_unicode_escape(const char **cursor, char *target) {
    long code = read_hexadecimal(cursor);
    if (code >= 0xD800 && code <= 0xDBFF) {
        if ((*cursor)[0] != '\\' || (*cursor)[1] != 'u')
            return NULL;
        *cursor += 2;
        long low = read_hexadecimal(cursor);
        if (low < 0xDC00 || low > 0xDFFF)
            return NULL;
        code = 0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00);
    } else if (code <= 0 || (code >= 0xDC00 && code <= 0xDFFF)) {
        return NULL; // not four digits, a zero, which would end the string, or a low surrogate alone
    }
    if (code < 0x80) {
        *target++ = (char)code;
    } else if (code < 0x800) {
        *target++ = (char)(0xC0 | code >> 6);
        *target++ = (char)(0x80 | (code & 0x3F));
    } else if (code < 0x10000) {
        *target++ = (char)(0xE0 | code >> 12);
        *target++ = (char)(0x80 | (code >> 6 & 0x3F));
        *target++ = (char)(0x80 | (code & 0x3F));
    } else {
        *target++ = (char)(0xF0 | code >> 18);
        *target++ = (char)(0x80 | (code >> 12 & 0x3F));
        *target++ = (char)(0x80 | (code >> 6 & 0x3F));
        *target++ = (char)(0x80 | (code & 0x3F));
    }
    return target;
}

static char *read_escape(const char **cursor, char *target) {
    static const char names[] = "\"\\/bfnrt";
    static const char values[] = "\"\\/\b\f\n\r\t";
    char name = *(*cursor)++;
    if (name == 'u')
        return read_unicode_escape(cursor, target);
    const char *found = name == '\0' ? NULL : strchr(names, name);
    if (found == NULL)
        return NULL;
    *target++ = values[found - names];
    return target;
}

// A string in memory of its own; *value has to be NULL, so that a name that comes twice is refused
static bool read_string(const char **cursor, char **value) {
    if (*value != NULL || !read_character(cursor, '"'))
        return false;
    // No escape is shorter than what it stands for, so the rest of the text is room enough
    char *start = allocate_more(NULL, strlen(*cursor) + 1);
    char *target = start;
    while (target != NULL && **cursor != '"') {
        if ((unsigned char)**cursor < 0x20) {
            target = NULL; // the end of the text, or a control character that was not escaped
        } else if (**cursor == '\\') {
            (*cursor)++;
            target = read_escape(cursor, target);
        } else {
            *target++ = *(*cursor)++;
        }
    }
    if (target == NULL) {
        free(start);
        return false;
    }
    (*cursor)++;
    *target = '\0';
    *value = start;
    return true;
}

static bool read_time_to_live(const char **cursor, int *value) {
    skip_spaces(cursor);
    int digits = 0;
    int number = 0;
    while (**cursor >= '0' && **cursor <= '9' && digits < 4) {
        number = number * 10 + (**cursor - '0');
        (*cursor)++;
        digits++;
    }
    if (*value >= 0 || digits == 0 || digits == 4)
        return false;
    *value = number;
    return true;
}

// Reads { "name": value, ... } and calls read_member for each name
static bool read_object(const char **cursor, tp_message *message,
                        bool (*read_member)(const char **cursor, const char *name, tp_message *message)) {
    if (!read_character(cursor, '{'))
        return false;
    do {
        char *name = NULL;
        bool read =
            read_string(cursor, &name) && read_character(cursor, ':') && read_member(cursor, name, message);
        free(name);
        if (!read)
            return false;
    } while (read_character(cursor, ','));
    return read_character(cursor, '}');
}

static bool read_header_member(const char **cursor, const char *name, tp_message *message) {
    if (strcmp(name, "destination_router_id") == 0)
        return read_string(cursor, &message->header.destination_router_id);
    if (strcmp(name, "origin_router_id") == 0)
        return read_string(cursor, &message->header.origin_router_id);
    if (strcmp(name, "type") == 0)
        return read_string(cursor, &message->header.type);
    if (strcmp(name, "time_to_live") == 0)
        return read_time_to_live(cursor, &message->header.time_to_live);
    return false;
}

static bool read_message_member(const char **cursor, const char *name, tp_message *message) {
    if (strcmp(name, "header") == 0)
        return read_object(cursor, message, read_header_member);
    if (strcmp(name, "payload") == 0)
        return read_string(cursor, &message->payload.payload_data);
    return false;
}

bool parse_message(const char *text, tp_message *message) {
    memset(message, 0, sizeof *message);
    message->header.time_to_live = -1;
    bool read = read_object(&text, message, read_message_member);
    skip_spaces(&text);
    if (read && *text == '\0' && message->header.destination_router_id != NULL &&
        message->header.origin_router_id != NULL && message->header.type != NULL &&
        message->header.time_to_live >= 0 && message->payload.payload_data != NULL)
        return true;
    destroy_message(message);
    return false;
}
