/* The part of HTTP/1.1 that a client needs: splitting a URL, writing a GET request and reading a response.
   Nothing here uses a socket: the response is fed with the bytes as they come, in pieces of any size. */
#ifndef HTTP_H
#define HTTP_H

#include <stdbool.h>
#include <stddef.h>

struct http_url {
    char host[256];
    char port[6];
    char target[2048];   /* path and query, what goes in the request line */
    char authority[300]; /* host and port as the Host header writes them */
};

/* Splits http://host[:port][/path][?query]. Returns NULL, or what is wrong with the URL. */
const char *http_parse_url(const char *text, struct http_url *url);

/* Writes the request with the extra header lines ("Name: value"). Returns the text, which the caller frees,
   or NULL when there is no memory. */
char *http_get_request(const struct http_url *url, char *const *extra_headers, size_t extra_count);

/* Whether the line is "Name: value", without line breaks or other control characters. */
bool http_header_is_valid(const char *line);

struct http_header {
    char *name;
    char *value;
};

/* How the end of the body is found (RFC 9112, section 6.3). */
enum http_framing { HTTP_NO_BODY, HTTP_CONTENT_LENGTH, HTTP_CHUNKED, HTTP_UNTIL_CLOSE };

enum http_state {
    HTTP_STATUS_LINE,
    HTTP_HEADERS,
    HTTP_BODY,
    HTTP_CHUNK_SIZE,
    HTTP_CHUNK_DATA,
    HTTP_CHUNK_END,
    HTTP_TRAILERS,
    HTTP_COMPLETE,
    HTTP_FAILED
};

struct http_response {
    enum http_state state;
    enum http_framing framing;
    int minor_version;
    int status;
    char *reason;
    struct http_header *headers;
    size_t header_count;
    char *body;
    size_t body_length, body_capacity;
    size_t remaining;      /* bytes left of the body or of the chunk */
    size_t content_length; /* what the header announced, when framing is HTTP_CONTENT_LENGTH */
    unsigned chunks;       /* chunks with data */
    unsigned interim;      /* 1xx responses that came before the final one */
    size_t head_length;    /* bytes of the lines so far, which have a limit */
    char *line;
    size_t line_length, line_capacity;
    char error[160];
};

void http_response_init(struct http_response *response);
void http_response_free(struct http_response *response);

/* Takes the next bytes. Returns false when the response breaks the protocol, with the reason in `error`. Look
   at `state` to know whether the response is complete; bytes after its end are not looked at. */
bool http_response_feed(struct http_response *response, const char *data, size_t length);

/* Says that the server closed the connection. That completes a body without a length and is an error in the
   middle of anything else. */
bool http_response_close(struct http_response *response);

/* The value of the first header with that name, whatever its case, or NULL. */
const char *http_find_header(const struct http_response *response, const char *name);

#endif
