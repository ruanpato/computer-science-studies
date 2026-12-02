#include "../headers/socket.h"
#include "../headers/custom_string.h"
#include <stdio.h>  //printf
#include <stdlib.h> //exit(0);
#include <string.h> //memset
#include <unistd.h> //close()

tp_socket create_destination(char *host, int port) {
    tp_socket new_socket;
    new_socket.socket = -1;
    memset((char *)&new_socket.address, 0, sizeof(new_socket.address));
    new_socket.address.sin_family = AF_INET;
    new_socket.address.sin_port = htons(port);
    if (inet_aton(host, &new_socket.address.sin_addr) == 0) {
        fprintf(stderr, "Can't start server at %s:%d\n", host, port);
        exit(1);
    }
    return new_socket;
}

tp_socket create_new_socket(char *host, int port) {
    tp_socket new_socket = create_destination(host, port);
    new_socket.socket = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    if (new_socket.socket == -1) {
        die("socket()");
    }
    return new_socket;
}

void bind_socket(tp_socket *my_socket) {
    if (bind(my_socket->socket, (struct sockaddr *)&my_socket->address, sizeof(my_socket->address)) == -1) {
        die("bind()");
    }
}

void die(char *s) {
    perror(s);
    exit(1);
}

char *retrieve_message_socket(tp_socket *my_socket, tp_socket *sender) {
    // One byte more than a message may have shows that the datagram is too large
    char buffer[MAX_BUFFER_LEN + 1];
    socklen_t address_length = sizeof(sender->address);
    sender->socket = -1;
    ssize_t length = recvfrom(my_socket->socket, buffer, sizeof buffer, 0,
                              (struct sockaddr *)&sender->address, &address_length);
    if (length < 0 || length > MAX_BUFFER_LEN || memchr(buffer, '\0', (size_t)length) != NULL) {
        return NULL;
    }
    char *message = allocate_more(NULL, (size_t)length + 1);
    memcpy(message, buffer, (size_t)length);
    message[length] = '\0';
    return message;
}

bool send_message_socket(tp_socket *origin_socket, tp_socket *destination_socket, const char *message) {
    size_t length = strlen(message);
    if (length > MAX_BUFFER_LEN) {
        return false;
    }
    return sendto(origin_socket->socket, message, length, 0, (struct sockaddr *)&destination_socket->address,
                  sizeof(destination_socket->address)) == (ssize_t)length;
}
