#include "http.h"

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#define LARGEST_HEAD ((size_t)64 * 1024)
#define LARGEST_BODY ((size_t)64 * 1024 * 1024)

/* ---- Characters ------------------------------------------------------------------------------------------
 */

static bool is_digit(char c) {
    return c >= '0' && c <= '9';
}

static bool is_control(char c) {
    return (unsigned char)c < 0x20 || c == 0x7f;
}

/* Whether the text is a "token" of RFC 9110, section 5.6.2, which is what a header name has to be. */
static bool is_token(const char *text, size_t length) {
    for (size_t i = 0; i < length; i++) {
        char c = text[i];
        if (!is_digit(c) && !(c >= 'a' && c <= 'z') && !(c >= 'A' && c <= 'Z') &&
            (c == '\0' || strchr("!#$%&'*+-.^_`|~", c) == NULL))
            return false;
    }
    return length > 0;
}

/* Moves *start and *end past the spaces and tabs at both ends. */
static void trim(const char **start, const char **end) {
    while (*start < *end && (**start == ' ' || **start == '\t'))
        (*start)++;
    while (*end > *start && ((*end)[-1] == ' ' || (*end)[-1] == '\t'))
        (*end)--;
}

static char *copy_text(const char *start, size_t length) {
    char *copy = malloc(length + 1);
    if (copy != NULL) {
        memcpy(copy, start, length);
        copy[length] = '\0';
    }
    return copy;
}

/* ---- URL and request -------------------------------------------------------------------------------------
 */

/* The port in text[0..length), which may be empty and then is the default one. */
static const char *read_port(const char *text, size_t length, struct http_url *url) {
    static const char problem[] = "the port must be a number from 1 to 65535";
    long value = 0;
    if (length > 5)
        return problem;
    for (size_t i = 0; i < length; i++) {
        if (!is_digit(text[i]))
            return problem;
        value = value * 10 + (text[i] - '0');
    }
    if (length > 0 && (value < 1 || value > 65535))
        return problem;
    snprintf(url->port, sizeof url->port, "%d", length > 0 ? (int)value : 80);
    return NULL;
}

const char *http_parse_url(const char *text, struct http_url *url) {
    memset(url, 0, sizeof *url);
    for (const char *c = text; *c != '\0'; c++)
        if (is_control(*c) || *c == ' ')
            return "a URL has no spaces or control characters: write a space as %20";
    if (strncasecmp(text, "https://", 8) == 0)
        return "https needs TLS, which this client does not have: use an http:// URL";
    if (strncasecmp(text, "http://", 7) != 0)
        return "the URL must start with http://";

    const char *authority = text + 7;
    const char *authority_end = authority + strcspn(authority, "/?#");
    if (memchr(authority, '@', (size_t)(authority_end - authority)) != NULL)
        return "user names and passwords in the URL are not accepted";

    const char *host = authority;
    const char *host_end;
    const char *after_host;
    bool brackets = *host == '['; /* an IPv6 address, whose colons do not start the port */
    if (brackets) {
        host++;
        host_end = memchr(host, ']', (size_t)(authority_end - host));
        if (host_end == NULL)
            return "the '[' of the IPv6 address has no ']'";
        after_host = host_end + 1;
    } else {
        host_end = host + strcspn(host, ":/?#");
        after_host = host_end;
    }
    size_t host_length = (size_t)(host_end - host);
    if (host_length == 0)
        return "the URL has no host: write http://host/path";
    if (host_length >= sizeof url->host)
        return "the host is too long";
    memcpy(url->host, host, host_length);

    if (after_host < authority_end && *after_host != ':')
        return "only a port may follow the host";
    const char *port = after_host < authority_end ? after_host + 1 : after_host;
    const char *problem = read_port(port, (size_t)(authority_end - port), url);
    if (problem != NULL)
        return problem;
    bool default_port = strcmp(url->port, "80") == 0;
    snprintf(url->authority, sizeof url->authority, "%s%s%s%s%s", brackets ? "[" : "", url->host,
             brackets ? "]" : "", default_port ? "" : ":", default_port ? "" : url->port);

    /* The fragment stays in the client; an empty path is written as "/". */
    size_t target_length = strcspn(authority_end, "#");
    bool needs_slash = *authority_end != '/';
    if (target_length + needs_slash >= sizeof url->target)
        return "the path is too long";
    if (needs_slash)
        url->target[0] = '/';
    memcpy(url->target + needs_slash, authority_end, target_length);
    return NULL;
}

bool http_header_is_valid(const char *line) {
    const char *colon = strchr(line, ':');
    if (colon == NULL || !is_token(line, (size_t)(colon - line)))
        return false;
    for (const char *c = colon; *c != '\0'; c++)
        if (is_control(*c) && *c != '\t')
            return false;
    return true;
}

char *http_get_request(const struct http_url *url, char *const *extra_headers, size_t extra_count) {
    static const char format[] = "GET %s HTTP/1.1\r\n"
                                 "Host: %s\r\n"
                                 "User-Agent: sockets-http-client\r\n"
                                 "Accept: */*\r\n"
                                 "Connection: close\r\n";
    size_t size = sizeof format + strlen(url->target) + strlen(url->authority) + 3;
    for (size_t i = 0; i < extra_count; i++)
        size += strlen(extra_headers[i]) + 2;
    char *request = malloc(size);
    if (request == NULL)
        return NULL;
    size_t length = (size_t)snprintf(request, size, format, url->target, url->authority);
    for (size_t i = 0; i < extra_count; i++)
        length += (size_t)snprintf(request + length, size - length, "%s\r\n", extra_headers[i]);
    snprintf(request + length, size - length, "\r\n");
    return request;
}

/* ---- Response --------------------------------------------------------------------------------------------
 */

void http_response_init(struct http_response *response) {
    memset(response, 0, sizeof *response);
}

static void forget_head(struct http_response *response) {
    for (size_t i = 0; i < response->header_count; i++) {
        free(response->headers[i].name);
        free(response->headers[i].value);
    }
    free(response->headers);
    free(response->reason);
    response->headers = NULL;
    response->header_count = 0;
    response->reason = NULL;
}

void http_response_free(struct http_response *response) {
    forget_head(response);
    free(response->body);
    free(response->line);
    memset(response, 0, sizeof *response);
}

static bool fail(struct http_response *response, const char *format, ...) {
    va_list arguments;
    va_start(arguments, format);
    vsnprintf(response->error, sizeof response->error, format, arguments);
    va_end(arguments);
    response->state = HTTP_FAILED;
    return false;
}

static bool no_memory(struct http_response *response) {
    return fail(response, "out of memory");
}

/* Adds bytes to a buffer that doubles when it is full, so that n bytes cost O(n) whatever their pieces. */
static bool append(char **buffer, size_t *length, size_t *capacity, const char *data, size_t count) {
    if (*length + count > *capacity) {
        size_t larger = *capacity > 0 ? *capacity : 256;
        while (larger < *length + count)
            larger *= 2;
        char *moved = realloc(*buffer, larger);
        if (moved == NULL)
            return false;
        *buffer = moved;
        *capacity = larger;
    }
    if (count > 0)
        memcpy(*buffer + *length, data, count);
    *length += count;
    return true;
}

const char *http_find_header(const struct http_response *response, const char *name) {
    for (size_t i = 0; i < response->header_count; i++)
        if (strcasecmp(response->headers[i].name, name) == 0)
            return response->headers[i].value;
    return NULL;
}

/* HTTP/1.1 200 OK: the version, a space, three digits, a space and a reason that may be empty. Some servers
   leave out the last space too. */
static bool read_status_line(struct http_response *response, const char *line, size_t length) {
    if (length < 12 || memcmp(line, "HTTP/1.", 7) != 0 || !is_digit(line[7]) || line[8] != ' ' ||
        !is_digit(line[9]) || !is_digit(line[10]) || !is_digit(line[11]) || (length > 12 && line[12] != ' '))
        return fail(response, "the first line is not the status line of an HTTP/1 response");
    response->minor_version = line[7] - '0';
    response->status = (line[9] - '0') * 100 + (line[10] - '0') * 10 + (line[11] - '0');
    if (response->status < 100)
        return fail(response, "the status code %03d does not exist", response->status);
    response->reason = length > 13 ? copy_text(line + 13, length - 13) : copy_text("", 0);
    if (response->reason == NULL)
        return no_memory(response);
    response->state = HTTP_HEADERS;
    return true;
}

/* An old way of splitting a long value: a line that starts with a space goes on from the one before
   (RFC 9112, section 5.2). */
static bool continue_header(struct http_response *response, const char *line, const char *end) {
    if (response->header_count == 0)
        return fail(response, "the first header line starts with a space");
    struct http_header *last = &response->headers[response->header_count - 1];
    trim(&line, &end);
    size_t added = (size_t)(end - line);
    size_t old_length = strlen(last->value);
    char *longer = realloc(last->value, old_length + 1 + added + 1);
    if (longer == NULL)
        return no_memory(response);
    longer[old_length] = ' ';
    memcpy(longer + old_length + 1, line, added);
    longer[old_length + 1 + added] = '\0';
    last->value = longer;
    return true;
}

static bool add_header(struct http_response *response, const char *line, size_t length) {
    const char *end = line + length;
    if (line[0] == ' ' || line[0] == '\t')
        return continue_header(response, line, end);
    const char *colon = memchr(line, ':', length);
    if (colon == NULL)
        return fail(response, "a header line has no ':'");
    if (!is_token(line, (size_t)(colon - line)))
        return fail(response, "a header name has a character that is not allowed");
    const char *value = colon + 1;
    trim(&value, &end);
    struct http_header *more = realloc(response->headers, (response->header_count + 1) * sizeof *more);
    if (more == NULL)
        return no_memory(response);
    response->headers = more;
    struct http_header header = {copy_text(line, (size_t)(colon - line)),
                                 copy_text(value, (size_t)(end - value))};
    if (header.name == NULL || header.value == NULL) {
        free(header.name);
        free(header.value);
        return no_memory(response);
    }
    response->headers[response->header_count++] = header;
    return true;
}

/* Reads the digits of a number in base 10 or 16. Returns the end of the digits, or NULL when there is none or
   the number is above the limit. */
static const char *read_number(const char *text, const char *end, unsigned base, size_t limit,
                               size_t *value) {
    const char *c = text;
    *value = 0;
    for (; c < end; c++) {
        unsigned digit;
        if (is_digit(*c))
            digit = (unsigned)(*c - '0');
        else if (base == 16 && *c >= 'a' && *c <= 'f')
            digit = (unsigned)(*c - 'a') + 10;
        else if (base == 16 && *c >= 'A' && *c <= 'F')
            digit = (unsigned)(*c - 'A') + 10;
        else
            break;
        if (*value > (limit - digit) / base)
            return NULL;
        *value = *value * base + digit;
    }
    return c > text ? c : NULL;
}

/* A response may repeat Content-Length as long as every copy says the same. */
static bool read_content_length(struct http_response *response, bool *found) {
    *found = false;
    for (size_t i = 0; i < response->header_count; i++) {
        if (strcasecmp(response->headers[i].name, "Content-Length") != 0)
            continue;
        const char *value = response->headers[i].value;
        const char *end = value + strlen(value);
        size_t length;
        if (read_number(value, end, 10, LARGEST_BODY, &length) != end)
            return fail(response, "Content-Length is not a number up to %zu: '%.40s'", LARGEST_BODY, value);
        if (*found && length != response->content_length)
            return fail(response, "two Content-Length headers disagree");
        *found = true;
        response->content_length = length;
    }
    return true;
}

static bool is_chunked(struct http_response *response, bool *chunked) {
    *chunked = false;
    for (size_t i = 0; i < response->header_count; i++) {
        if (strcasecmp(response->headers[i].name, "Transfer-Encoding") != 0)
            continue;
        if (strcasecmp(response->headers[i].value, "chunked") != 0)
            return fail(response, "the transfer coding '%.40s' is not known, only chunked is",
                        response->headers[i].value);
        *chunked = true;
    }
    return true;
}

/* Chooses how the body ends, in the order of RFC 9112, section 6.3. */
static bool end_head(struct http_response *response) {
    if (response->status < 200 && response->status != 101) {
        /* 100 Continue and 103 Early Hints come before the real response. */
        forget_head(response);
        response->interim++;
        response->state = HTTP_STATUS_LINE;
        return true;
    }
    response->framing = HTTP_NO_BODY;
    response->state = HTTP_COMPLETE;
    if (response->status == 101 || response->status == 204 || response->status == 304)
        return true;
    bool chunked;
    if (!is_chunked(response, &chunked))
        return false;
    if (chunked) {
        response->framing = HTTP_CHUNKED;
        response->state = HTTP_CHUNK_SIZE;
        return true;
    }
    bool has_length;
    if (!read_content_length(response, &has_length))
        return false;
    if (has_length) {
        response->framing = HTTP_CONTENT_LENGTH;
        response->remaining = response->content_length;
        response->state = response->remaining > 0 ? HTTP_BODY : HTTP_COMPLETE;
        return true;
    }
    response->framing = HTTP_UNTIL_CLOSE;
    response->state = HTTP_BODY;
    return true;
}

/* A chunk starts with its size in hexadecimal; what follows a ';' is an extension, which is ignored. */
static bool read_chunk_size(struct http_response *response, const char *line, size_t length) {
    const char *end = line + length;
    const char *after = read_number(line, end, 16, LARGEST_BODY, &response->remaining);
    if (after != NULL)
        while (after < end && (*after == ' ' || *after == '\t'))
            after++;
    if (after == NULL || (after < end && *after != ';'))
        return fail(response, "the size of a chunk is not a hexadecimal number up to %zX", LARGEST_BODY);
    if (response->remaining == 0) {
        response->state = HTTP_TRAILERS;
    } else {
        response->chunks++;
        response->state = HTTP_CHUNK_DATA;
    }
    return true;
}

static bool read_line(struct http_response *response, const char *line, size_t length) {
    switch (response->state) {
    case HTTP_STATUS_LINE:
        return read_status_line(response, line, length);
    case HTTP_HEADERS:
        return length == 0 ? end_head(response) : add_header(response, line, length);
    case HTTP_CHUNK_SIZE:
        return read_chunk_size(response, line, length);
    case HTTP_CHUNK_END:
        if (length != 0)
            return fail(response, "a chunk is longer than its size says");
        response->state = HTTP_CHUNK_SIZE;
        return true;
    default: /* HTTP_TRAILERS: headers after the body, which are ignored */
        if (length == 0)
            response->state = HTTP_COMPLETE;
        return true;
    }
}

/* Takes bytes up to the end of the line. Returns how many, or 0 after an error. */
static size_t feed_line(struct http_response *response, const char *data, size_t length) {
    const char *newline = memchr(data, '\n', length);
    size_t taken = newline != NULL ? (size_t)(newline - data) + 1 : length;
    bool in_head = response->state == HTTP_STATUS_LINE || response->state == HTTP_HEADERS;
    if (in_head)
        response->head_length += taken;
    if (response->head_length > LARGEST_HEAD || response->line_length + taken > LARGEST_HEAD) {
        fail(response, "the %s larger than %zu bytes", in_head ? "headers are" : "line of a chunk is",
             LARGEST_HEAD);
        return 0;
    }
    if (!append(&response->line, &response->line_length, &response->line_capacity, data, taken)) {
        no_memory(response);
        return 0;
    }
    if (newline == NULL)
        return taken;
    size_t line_length = response->line_length - 1;
    if (line_length > 0 && response->line[line_length - 1] == '\r')
        line_length--;
    response->line_length = 0;
    if (memchr(response->line, '\0', line_length) != NULL) {
        fail(response, "a line has a zero byte");
        return 0;
    }
    return read_line(response, response->line, line_length) ? taken : 0;
}

/* Takes bytes of the body. Returns how many, or 0 after an error. */
static size_t feed_body(struct http_response *response, const char *data, size_t length) {
    bool counted = response->framing != HTTP_UNTIL_CLOSE;
    size_t taken = counted && response->remaining < length ? response->remaining : length;
    if (response->body_length + taken > LARGEST_BODY) {
        fail(response, "the body is larger than %zu bytes", LARGEST_BODY);
        return 0;
    }
    if (!append(&response->body, &response->body_length, &response->body_capacity, data, taken)) {
        no_memory(response);
        return 0;
    }
    if (counted) {
        response->remaining -= taken;
        if (response->remaining == 0)
            response->state = response->state == HTTP_CHUNK_DATA ? HTTP_CHUNK_END : HTTP_COMPLETE;
    }
    return taken;
}

bool http_response_feed(struct http_response *response, const char *data, size_t length) {
    while (length > 0 && response->state != HTTP_COMPLETE && response->state != HTTP_FAILED) {
        bool in_body = response->state == HTTP_BODY || response->state == HTTP_CHUNK_DATA;
        size_t taken = in_body ? feed_body(response, data, length) : feed_line(response, data, length);
        data += taken;
        length -= taken;
    }
    return response->state != HTTP_FAILED;
}

bool http_response_close(struct http_response *response) {
    if (response->state == HTTP_BODY && response->framing == HTTP_UNTIL_CLOSE)
        response->state = HTTP_COMPLETE;
    switch (response->state) {
    case HTTP_COMPLETE:
        return true;
    case HTTP_FAILED:
        return false;
    case HTTP_STATUS_LINE:
    case HTTP_HEADERS:
        return fail(response, "the server closed the connection before the end of the headers");
    case HTTP_BODY:
        return fail(response, "the body has %zu of the %zu bytes that Content-Length announced",
                    response->body_length, response->content_length);
    default:
        return fail(response, "the server closed the connection before the last chunk, after %zu bytes",
                    response->body_length);
    }
}
