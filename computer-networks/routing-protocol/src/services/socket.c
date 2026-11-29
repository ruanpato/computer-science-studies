#include "../headers/socket.h"
#include <stdio.h>  //printf
#include <stdlib.h> //exit(0);
#include <string.h> //memset
#include <unistd.h> //close()

tp_socket create_new_socket(char *host, int port) {
    tp_socket new_socket;
    new_socket.socket = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    if (new_socket.socket == -1) {
        die("socket()");
    }

    memset((char *)&new_socket.address, 0, sizeof(new_socket.address));
    new_socket.address.sin_family = AF_INET;
    new_socket.address.sin_port = htons(port);
    if (inet_aton(host, &new_socket.address.sin_addr) == 0) {
        fprintf(stderr, "Can't start server at %s:%d\n", host, port);
        exit(1);
    }

    return new_socket;
}

void die(char *s) {
    perror(s);
    exit(1);
}

char *retrieve_message_socket(tp_socket *my_socket) {
    (void)my_socket;
    // TODO (#89): receive a message of at most MAX_BUFFER_LEN bytes on my_socket
    return NULL;
}
// bool send_message_socket(tp_socket* origin_socket, tp_socket* destination_socket, char* message);*/