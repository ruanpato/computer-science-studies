/* An HTTP/1.1 client: sends one GET and prints the status line, the headers and the body. */
#include "http.h"
#include "net.h"
#include "options.h"

#include <errno.h>
#include <getopt.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define PROGRAM "http_client"
#define MAX_EXTRA_HEADERS 32

struct options {
    int timeout_ms;
    size_t buffer_size;
    bool trace;
    bool no_color;
    bool body_only;
    char *headers[MAX_EXTRA_HEADERS];
    size_t header_count;
};

static void trace_request(const char *text) {
    while (*text != '\0') {
        size_t length = strcspn(text, "\r");
        fprintf(stderr, "> %.*s\n", (int)length, text);
        text += length + 2;
    }
}

static void trace_body(const struct http_response *response) {
    fprintf(stderr, "* body: %zu bytes, ", response->body_length);
    switch (response->framing) {
    case HTTP_CONTENT_LENGTH:
        fprintf(stderr, "as many as Content-Length says\n");
        break;
    case HTTP_CHUNKED:
        fprintf(stderr, "in %u %s\n", response->chunks, response->chunks == 1 ? "chunk" : "chunks");
        break;
    case HTTP_UNTIL_CLOSE:
        fprintf(stderr, "until the server closed the connection\n");
        break;
    default:
        fprintf(stderr, "because %d never has one\n", response->status);
    }
}

/* Receives until the response is complete: its end is where the headers say, not where a recv() ends. */
static bool receive_response(int fd, const struct options *options, struct http_response *response) {
    char *buffer = malloc(options->buffer_size);
    if (buffer == NULL) {
        snprintf(response->error, sizeof response->error, "out of memory");
        return false;
    }
    bool working = true;
    while (working && response->state != HTTP_COMPLETE) {
        ssize_t received = net_receive(fd, buffer, options->buffer_size, options->timeout_ms);
        if (received < 0) {
            if (errno == ETIMEDOUT)
                snprintf(response->error, sizeof response->error,
                         "the server was silent for %d ms. --timeout waits longer", options->timeout_ms);
            else
                snprintf(response->error, sizeof response->error, "%s", strerror(errno));
            working = false;
        } else if (received == 0) {
            if (options->trace)
                fprintf(stderr, "* the server closed the connection\n");
            working = http_response_close(response);
        } else {
            if (options->trace)
                fprintf(stderr, "* received %zd bytes\n", received);
            working = http_response_feed(response, buffer, (size_t)received);
        }
    }
    free(buffer);
    return working;
}

static const char *status_color(int status) {
    if (status < 300)
        return "\033[32m";
    return status < 400 ? "\033[33m" : "\033[31m";
}

static void print_response(const struct http_response *response, const struct options *options) {
    if (!options->body_only) {
        bool colors = use_colors(STDOUT_FILENO, options->no_color);
        const char *reset = colors ? "\033[0m" : "";
        printf("%sHTTP/1.%d %d %s%s\n", colors ? status_color(response->status) : "", response->minor_version,
               response->status, response->reason, reset);
        for (size_t i = 0; i < response->header_count; i++)
            printf("%s%s%s: %s\n", colors ? "\033[36m" : "", response->headers[i].name, reset,
                   response->headers[i].value);
        putchar('\n');
    }
    if (response->body_length == 0)
        return;
    fwrite(response->body, 1, response->body_length, stdout);
    /* The shell prompt, or the next line of a script, starts on a line of its own. */
    if (!options->body_only && response->body[response->body_length - 1] != '\n')
        putchar('\n');
}

static void print_help(void) {
    printf("Usage: " PROGRAM " [options] URL\n"
           "Sends a GET request to an http:// URL and prints the status line, the headers and the body.\n\n"
           "  --header LINE   add a header, such as 'Accept-Language: pt-BR'; may be repeated\n"
           "  --body          print only the body, byte for byte\n"
           "  --timeout MS    longest silence of the server to wait for (default 5000)\n"
           "  --buffer N      most bytes taken by one recv(), from 1 to 65536 (default 4096)\n"
           "  --trace         print the request, the size of each piece received and how the body ended\n"
           "  --no-color      plain output (also NO_COLOR=1)\n"
           "  --help          this text\n\n"
           "The exit status is 0 when a whole response came, whatever its code, and 1 when it did not.\n");
}

static struct options read_options(int argc, char **argv) {
    static const struct option names[] = {
        {"header", required_argument, NULL, 'H'},  {"body", no_argument, NULL, 'b'},
        {"timeout", required_argument, NULL, 'T'}, {"buffer", required_argument, NULL, 'B'},
        {"trace", no_argument, NULL, 't'},         {"no-color", no_argument, NULL, 'c'},
        {"help", no_argument, NULL, 'h'},          {NULL, 0, NULL, 0},
    };
    struct options options = {.timeout_ms = 5000, .buffer_size = 4096};
    int option;
    while ((option = getopt_long(argc, argv, "", names, NULL)) != -1) {
        switch (option) {
        case 'H':
            if (!http_header_is_valid(optarg))
                usage_error(PROGRAM, "--header takes 'Name: value', not '%s'.", optarg);
            if (options.header_count == MAX_EXTRA_HEADERS)
                usage_error(PROGRAM, "at most %d headers can be added.", MAX_EXTRA_HEADERS);
            options.headers[options.header_count++] = optarg;
            break;
        case 'b':
            options.body_only = true;
            break;
        case 'T':
            options.timeout_ms = parse_number(PROGRAM, "--timeout", optarg, 1, 600000);
            break;
        case 'B':
            options.buffer_size = (size_t)parse_number(PROGRAM, "--buffer", optarg, 1, 65536);
            break;
        case 't':
            options.trace = true;
            break;
        case 'c':
            options.no_color = true;
            break;
        case 'h':
            print_help();
            exit(EXIT_OK);
        default:
            usage_error(PROGRAM, "the command line has a mistake.");
        }
    }
    return options;
}

int main(int argc, char **argv) {
    struct options options = read_options(argc, argv);
    if (optind + 1 != argc)
        usage_error(PROGRAM, "give one URL, such as http://127.0.0.1:8080/.");
    struct http_url url;
    const char *problem = http_parse_url(argv[optind], &url);
    if (problem != NULL)
        usage_error(PROGRAM, "%s.", problem);

    signal(SIGPIPE, SIG_IGN);
    char *request = http_get_request(&url, options.headers, options.header_count);
    if (request == NULL) {
        fprintf(stderr, PROGRAM ": out of memory\n");
        return EXIT_NETWORK;
    }
    const char *error = NULL;
    int fd = net_connect(url.host, url.port, SOCK_STREAM, options.timeout_ms, &error);
    if (fd < 0) {
        fprintf(stderr, PROGRAM ": cannot connect to %s port %s: %s\n", url.host, url.port, error);
        free(request);
        return EXIT_NETWORK;
    }
    if (options.trace)
        trace_request(request);

    struct http_response response;
    http_response_init(&response);
    bool received = false;
    if (net_send_all(fd, request, strlen(request), options.timeout_ms))
        received = receive_response(fd, &options, &response);
    else
        snprintf(response.error, sizeof response.error, "cannot send the request: %s", strerror(errno));
    if (received) {
        if (options.trace)
            trace_body(&response);
        print_response(&response, &options);
    } else {
        fprintf(stderr, PROGRAM ": %s\n", response.error);
    }
    free(request);
    http_response_free(&response);
    close(fd);
    return received ? EXIT_OK : EXIT_NETWORK;
}
