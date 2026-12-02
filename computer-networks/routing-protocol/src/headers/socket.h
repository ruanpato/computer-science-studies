#ifndef SOCKET_H
#define SOCKET_H

#include <arpa/inet.h>  // sockaddr_in
#include <stdbool.h>    // bool
#include <sys/socket.h> // socket()

// The largest datagram. Every host has to accept IP packets of 576 bytes, which hold one of 512 with its
// headers.
#define MAX_BUFFER_LEN 512
#define DEFAULT_SERVER "127.0.0.1"

typedef struct socket {
    struct sockaddr_in address;
    int socket;
} tp_socket;

// Open a UDP socket and fill the address; the program ends if the address is not valid
tp_socket create_new_socket(char *host, int port);
// Only the address, for a program on the other side: its socket is -1
tp_socket create_destination(char *host, int port);
// Give the socket its address, so that datagrams sent to that port reach it; the program ends if it is taken
void bind_socket(tp_socket *my_socket);
void die(char *s);

// Wait for a datagram and say who sent it. Returns its text, which the caller frees, or NULL if the datagram
// is larger than MAX_BUFFER_LEN, is not text or could not be received.
char *retrieve_message_socket(tp_socket *my_socket, tp_socket *sender);
// Send the text as one datagram. Returns false if it is larger than MAX_BUFFER_LEN or the system refuses it.
bool send_message_socket(tp_socket *origin_socket, tp_socket *destination_socket, const char *message);

#endif
