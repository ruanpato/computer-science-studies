/* The socket calls that the programs share: opening a socket, waiting with a limit, and sending every byte.
 */
#ifndef NET_H
#define NET_H

#include <signal.h>
#include <stdbool.h>
#include <stddef.h>
#include <sys/socket.h>
#include <sys/types.h>

#define WAIT_FOREVER (-1)

/* Milliseconds of a clock that never goes back. */
long long net_now_ms(void);

/* Opens a socket on 127.0.0.1 and stores the port it got; port 0 lets the system choose one.
   The TCP socket listens. Both return -1 with errno when a call fails. */
int net_listen_tcp(int port, int *bound_port);
int net_bind_udp(int port, int *bound_port);

/* Looks up the host and connects a socket of that type (SOCK_STREAM or SOCK_DGRAM), trying every address
   it finds. Returns the socket, in non-blocking mode, or -1 with the reason in *error. */
int net_connect(const char *host, const char *port, int type, int timeout_ms, const char **error);

bool net_set_blocking(int fd, bool blocking);

/* Waits until the socket is ready for the events of poll(). Returns 1 when it is, 0 after timeout_ms
   milliseconds, and -1 on an error. A signal does not shorten the wait. */
int net_wait(int fd, short events, int timeout_ms);

/* Sends every byte, going on after a partial write. Fails with errno, ETIMEDOUT when the other side takes
   nothing for timeout_ms. */
bool net_send_all(int fd, const void *data, size_t length, int timeout_ms);

/* Receives what there is, at most `size` bytes: 0 means that the other side closed the connection.
   Returns -1 with errno, ETIMEDOUT when nothing arrives for timeout_ms. */
ssize_t net_receive(int fd, void *data, size_t size, int timeout_ms);

/* Writes an address as "127.0.0.1:9000". */
void net_describe(const struct sockaddr *address, socklen_t length, char *text, size_t size);

/* Catches SIGINT and SIGTERM, and SIGCHLD when asked, and returns a descriptor that becomes readable when one
   arrives, so that poll() can wait for sockets and signals together. net_stop_requested() says whether
   SIGINT or SIGTERM came, and net_clear_wakeups() empties the descriptor. SIGPIPE is ignored: a send to a
   connection that is gone returns EPIPE. */
int net_catch_signals(bool children_too);
bool net_stop_requested(void);
void net_clear_wakeups(void);
/* Blocks SIGINT and SIGTERM and gives the mask to go back to: a thread or a process starts with the mask of
   who creates it, and the signals have to reach the main thread of the server. */
void net_hold_stop_signals(sigset_t *previous);
/* Makes the descriptor of net_catch_signals() readable, from any thread. */
void net_wake(void);

#endif
