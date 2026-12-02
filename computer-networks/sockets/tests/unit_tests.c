/* Tests of the HTTP parser, of the URL reader and of the socket helpers, without any server. */
#include "../src/http.h"
#include "../src/net.h"

#include <arpa/inet.h>
#include <errno.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>

static int checks, failures;

static void check(bool passed, int line, const char *what) {
    checks++;
    if (!passed) {
        failures++;
        printf("FAILED  tests/unit_tests.c:%d: %s\n", line, what);
    }
}
#define CHECK(condition) check((condition), __LINE__, #condition)
#define CHECK_TEXT(text, expected)                                                                           \
    check((text) != NULL && strcmp((text), (expected)) == 0, __LINE__, #text " is " #expected)

/* Feeds the response in pieces of `size` bytes after a first one of `first` bytes, then closes. */
static bool parse(struct http_response *response, const char *data, size_t length, size_t first,
                  size_t size) {
    http_response_init(response);
    size_t start = 0;
    while (start < length) {
        size_t piece = start == 0 && first > 0 ? first : size;
        if (piece > length - start)
            piece = length - start;
        if (!http_response_feed(response, data + start, piece))
            return false;
        start += piece;
    }
    return http_response_close(response);
}

static const char chunked[] =
    "HTTP/1.1 103 Early Hints\r\nLink: </menu.css>\r\n\r\n"
    "HTTP/1.1 200 Fine, thanks\r\nTransfer-Encoding: Chunked\r\nX-Capybara:  calm\r\n"
    " and wet\r\n\r\n"
    "5\r\nagua \r\n00a;spout=left\r\nde coco\r\n!\r\n0\r\nX-After: yes\r\n\r\n";

static void check_chunked(struct http_response *response) {
    CHECK(response->state == HTTP_COMPLETE);
    CHECK(response->status == 200);
    CHECK(response->interim == 1);
    CHECK(response->framing == HTTP_CHUNKED);
    CHECK(response->chunks == 2);
    CHECK(response->header_count == 2);
    CHECK_TEXT(response->reason, "Fine, thanks");
    CHECK_TEXT(http_find_header(response, "x-capybara"), "calm and wet");
    CHECK(http_find_header(response, "X-After") == NULL);
    CHECK(response->body_length == 15 && memcmp(response->body, "agua de coco\r\n!", 15) == 0);
}

/* TCP may cut the stream anywhere, so every way of cutting it in two has to give the same response. */
static void test_every_cut(void) {
    size_t length = strlen(chunked);
    for (size_t cut = 1; cut <= length; cut++) {
        struct http_response response;
        CHECK(parse(&response, chunked, length, cut, length));
        check_chunked(&response);
        http_response_free(&response);
    }
    for (size_t size = 1; size <= 8; size++) {
        struct http_response response;
        CHECK(parse(&response, chunked, length, 0, size));
        check_chunked(&response);
        http_response_free(&response);
    }
}

/* Whatever the server sends before it closes, a response cut short is never taken as a whole one. */
static void test_every_truncation(void) {
    size_t length = strlen(chunked);
    for (size_t kept = 0; kept < length; kept++) {
        struct http_response response;
        CHECK(!parse(&response, chunked, kept, 0, 7));
        CHECK(response.state == HTTP_FAILED && response.error[0] != '\0');
        http_response_free(&response);
    }
}

static void test_bytes_after_the_end(void) {
    static const char data[] =
        "HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\noiHTTP/1.1 500 Not for you\r\n\r\n";
    struct http_response response;
    CHECK(parse(&response, data, strlen(data), 0, strlen(data)));
    CHECK(response.status == 200 && response.body_length == 2);
    http_response_free(&response);
}

static void test_body_until_close(void) {
    static const char data[] = "HTTP/1.0 200 OK\n\nline\n\n";
    struct http_response response;
    http_response_init(&response);
    CHECK(http_response_feed(&response, data, strlen(data)));
    CHECK(response.state == HTTP_BODY);
    CHECK(http_response_close(&response));
    CHECK(response.state == HTTP_COMPLETE && response.minor_version == 0 && response.body_length == 6);
    http_response_free(&response);
}

static void test_errors(void) {
    static const struct {
        const char *data, *error;
    } cases[] = {
        {"HTTP/2 200 OK\r\n\r\n", "status line"},
        {"HTTP/1.1 20 OK\r\n\r\n", "status line"},
        {"HTTP/1.1 2000 OK\r\n\r\n", "status line"},
        {"HTTP/1.1 099 Soon\r\n\r\n", "does not exist"},
        {"HTTP/1.1 200 OK\r\n folded\r\n\r\n", "starts with a space"},
        {"HTTP/1.1 200 OK\r\nno colon\r\n\r\n", "no ':'"},
        {"HTTP/1.1 200 OK\r\nName : value\r\n\r\n", "not allowed"},
        {"HTTP/1.1 200 OK\r\n: value\r\n\r\n", "not allowed"},
        {"HTTP/1.1 200 OK\r\nContent-Length: 5 bytes\r\n\r\nhello", "not a number"},
        {"HTTP/1.1 200 OK\r\nContent-Length:\r\n\r\nhello", "not a number"},
        {"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n\r\n", "hexadecimal"},
        {"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n-2\r\noi\r\n", "hexadecimal"},
        {"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n2 oi\r\noi\r\n", "hexadecimal"},
        {"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\nFFFFFFFFFFFFFFFFF\r\n", "hexadecimal"},
    };
    for (size_t i = 0; i < sizeof cases / sizeof cases[0]; i++) {
        struct http_response response;
        bool parsed = parse(&response, cases[i].data, strlen(cases[i].data), 0, 1);
        check(!parsed && strstr(response.error, cases[i].error) != NULL, __LINE__, cases[i].data);
        http_response_free(&response);
    }
    struct http_response response;
    http_response_init(&response);
    CHECK(!http_response_feed(&response, "HTTP/1.1 200 O\0K\r\n", 18));
    http_response_free(&response);
}

static void test_urls(void) {
    static const struct {
        const char *text, *host, *port, *authority, *target;
    } good[] = {
        {"http://capivara.example", "capivara.example", "80", "capivara.example", "/"},
        {"HTTP://capivara.example:8080/a/b?c=d#e", "capivara.example", "8080", "capivara.example:8080",
         "/a/b?c=d"},
        {"http://127.0.0.1:1?q=1", "127.0.0.1", "1", "127.0.0.1:1", "/?q=1"},
        {"http://[::1]:8080/", "::1", "8080", "[::1]:8080", "/"},
        {"http://[::1]", "::1", "80", "[::1]", "/"},
        {"http://capivara.example:/#top", "capivara.example", "80", "capivara.example", "/"},
        {"http://capivara.example:00080/", "capivara.example", "80", "capivara.example", "/"},
        {"http://capivara.example/http://x:1/", "capivara.example", "80", "capivara.example", "/http://x:1/"},
    };
    for (size_t i = 0; i < sizeof good / sizeof good[0]; i++) {
        struct http_url url;
        CHECK(http_parse_url(good[i].text, &url) == NULL);
        check(strcmp(url.host, good[i].host) == 0 && strcmp(url.port, good[i].port) == 0 &&
                  strcmp(url.authority, good[i].authority) == 0 && strcmp(url.target, good[i].target) == 0,
              __LINE__, good[i].text);
    }
    static const char *const bad[] = {
        "",
        "capivara.example",
        "ftp://capivara.example/",
        "https://capivara.example/",
        "http://",
        "http:///path",
        "http://:80/",
        "http://capivara.example:0/",
        "http://capivara.example:65536/",
        "http://capivara.example:80a/",
        "http://capivara.example:000080/",
        "http://@capivara.example/",
        "http://[::1/",
        "http://[::1]8080/",
        "http://capivara.example/a b",
        "http://capivara.example/a\r\nX-Injected: yes",
    };
    for (size_t i = 0; i < sizeof bad / sizeof bad[0]; i++) {
        struct http_url url;
        check(http_parse_url(bad[i], &url) != NULL, __LINE__, bad[i]);
    }
}

static void test_request(void) {
    struct http_url url;
    CHECK(http_parse_url("http://capivara.example:8080/menu?day=friday", &url) == NULL);
    char *extra[] = {"Accept-Language: pt-BR"};
    char *request = http_get_request(&url, extra, 1);
    CHECK_TEXT(request, "GET /menu?day=friday HTTP/1.1\r\n"
                        "Host: capivara.example:8080\r\n"
                        "User-Agent: sockets-http-client\r\n"
                        "Accept: */*\r\n"
                        "Connection: close\r\n"
                        "Accept-Language: pt-BR\r\n"
                        "\r\n");
    free(request);
    CHECK(http_header_is_valid("X-Pastel: de vento"));
    CHECK(!http_header_is_valid("no colon"));
    CHECK(!http_header_is_valid("two words: value"));
    CHECK(!http_header_is_valid("X-Pastel: a\r\nX-Injected: yes"));
}

/* A send() to a socket whose buffer is small takes only part of the bytes. net_send_all() has to go on, and
   the other side, which reads 1 to 997 bytes at a time, has to get every one in order. */
static void test_partial_writes(void) {
    enum { LENGTH = 1000000 };
    int pair[2];
    CHECK(socketpair(AF_UNIX, SOCK_STREAM, 0, pair) == 0);
    int small = 4096;
    setsockopt(pair[0], SOL_SOCKET, SO_SNDBUF, &small, sizeof small);
    CHECK(net_set_blocking(pair[0], false));
    unsigned char *data = malloc(LENGTH);
    for (size_t i = 0; i < LENGTH; i++)
        data[i] = (unsigned char)(i * 7 + i / 251);
    CHECK(send(pair[0], data, LENGTH, 0) < LENGTH); /* the premise: one send() is not enough */
    close(pair[0]);
    close(pair[1]);

    CHECK(socketpair(AF_UNIX, SOCK_STREAM, 0, pair) == 0);
    setsockopt(pair[0], SOL_SOCKET, SO_SNDBUF, &small, sizeof small);
    CHECK(net_set_blocking(pair[0], false));
    pid_t reader = fork();
    if (reader == 0) {
        close(pair[0]);
        unsigned char piece[1000];
        size_t total = 0;
        bool equal = true;
        ssize_t got;
        while ((got = recv(pair[1], piece, total % 997 + 1, 0)) > 0) {
            equal = equal && total + (size_t)got <= LENGTH && memcmp(piece, data + total, (size_t)got) == 0;
            total += (size_t)got;
        }
        _exit(equal && total == LENGTH ? 0 : 1);
    }
    close(pair[1]);
    CHECK(net_send_all(pair[0], data, LENGTH, 60000));
    close(pair[0]);
    int status = -1;
    CHECK(waitpid(reader, &status, 0) == reader && WIFEXITED(status) && WEXITSTATUS(status) == 0);
    free(data);
}

static void test_limits_of_the_waits(void) {
    int pair[2];
    CHECK(socketpair(AF_UNIX, SOCK_STREAM, 0, pair) == 0);
    CHECK(net_set_blocking(pair[0], false));
    char byte;
    long long start = net_now_ms();
    errno = 0;
    CHECK(net_receive(pair[0], &byte, 1, 50) == -1 && errno == ETIMEDOUT);
    CHECK(net_now_ms() - start >= 49);

    /* Nobody reads: the buffers fill up and the send has to give up too. */
    static char data[4000000];
    errno = 0;
    CHECK(!net_send_all(pair[0], data, sizeof data, 50) && errno == ETIMEDOUT);
    close(pair[0]);
    close(pair[1]);

    /* Closed is not the same as silent: it needs no wait. */
    CHECK(socketpair(AF_UNIX, SOCK_STREAM, 0, pair) == 0);
    close(pair[1]);
    CHECK(net_receive(pair[0], &byte, 1, 60000) == 0);
    close(pair[0]);
}

/* The system chooses the port, the server is only on 127.0.0.1, and a closed port refuses at once. */
static void test_ports(void) {
    int port = 0;
    int listener = net_listen_tcp(0, &port);
    CHECK(listener >= 0 && port > 0);
    int taken = 0;
    CHECK(net_listen_tcp(port, &taken) == -1 && errno == EADDRINUSE);
    struct sockaddr_storage address;
    socklen_t length = sizeof address;
    char text[80];
    char expected[80];
    CHECK(getsockname(listener, (struct sockaddr *)&address, &length) == 0);
    net_describe((struct sockaddr *)&address, length, text, sizeof text);
    snprintf(expected, sizeof expected, "127.0.0.1:%d", port);
    CHECK_TEXT(text, expected);

    const char *error = NULL;
    snprintf(expected, sizeof expected, "%d", port);
    int client = net_connect("127.0.0.1", expected, SOCK_STREAM, 60000, &error);
    CHECK(client >= 0);
    close(client);
    close(listener);

    /* Bound and not listening. A port that is free could be given to the client, which would then connect to
       itself. */
    struct sockaddr_in closed;
    memset(&closed, 0, sizeof closed);
    closed.sin_family = AF_INET;
    closed.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    length = sizeof closed;
    int bound = socket(AF_INET, SOCK_STREAM, 0);
    CHECK(bind(bound, (struct sockaddr *)&closed, length) == 0);
    CHECK(getsockname(bound, (struct sockaddr *)&closed, &length) == 0);
    snprintf(expected, sizeof expected, "%d", ntohs(closed.sin_port));
    CHECK(net_connect("127.0.0.1", expected, SOCK_STREAM, 60000, &error) == -1);
    CHECK_TEXT(error, strerror(ECONNREFUSED));
    close(bound);
}

int main(void) {
    static const struct {
        const char *name;
        void (*run)(void);
    } tests[] = {
        {"a response cut in two anywhere, or in pieces of 1 to 8 bytes, is read the same", test_every_cut},
        {"a chunked response cut short anywhere is an error", test_every_truncation},
        {"bytes after the end of a response are not part of it", test_bytes_after_the_end},
        {"a body without a length ends when the connection does", test_body_until_close},
        {"a response that breaks the protocol is refused with the reason", test_errors},
        {"URLs are split, and the wrong ones refused", test_urls},
        {"the request has the Host header and the extra headers", test_request},
        {"a million bytes arrive in order through a buffer that takes a few thousand at a time",
         test_partial_writes},
        {"waiting for a silent or a stuck peer ends at the limit", test_limits_of_the_waits},
        {"the server listens on 127.0.0.1 at a port chosen by the system", test_ports},
    };
    signal(SIGPIPE, SIG_IGN);
    for (size_t i = 0; i < sizeof tests / sizeof tests[0]; i++) {
        int before = failures;
        tests[i].run();
        printf("%s  %s\n", failures == before ? "ok    " : "FAILED", tests[i].name);
    }
    printf("%d checks, %d failed\n", checks, failures);
    return failures == 0 ? 0 : 1;
}
