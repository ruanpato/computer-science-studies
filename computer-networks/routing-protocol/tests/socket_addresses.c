/* Sends datagrams between two UDP sockets, then asks for a socket on an address that is not valid. */
#include "../src/headers/socket.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static void show(const char *what, tp_socket *receiver, const tp_socket *sender) {
    tp_socket from;
    char *text = retrieve_message_socket(receiver, &from);
    if (text == NULL)
        printf("%s: nothing that is a message\n", what);
    else
        printf("%s: %zu bytes, %s\n", what, strlen(text),
               from.address.sin_port == sender->address.sin_port ? "from the port of the sender"
                                                                 : "from elsewhere");
    free(text);
}

/* Gives the socket a port that the system chooses, and stores it. */
static tp_socket open_anywhere(void) {
    tp_socket opened = create_new_socket(DEFAULT_SERVER, 0);
    bind_socket(&opened);
    socklen_t length = sizeof(opened.address);
    getsockname(opened.socket, (struct sockaddr *)&opened.address, &length);
    return opened;
}

int main(void) {
    tp_socket one = open_anywhere();
    tp_socket two = open_anywhere();
    printf("sockets open: %s\n", one.socket >= 0 && two.socket >= 0 ? "yes" : "no");
    char text[MAX_BUFFER_LEN + 2];
    memset(text, 'a', sizeof text);
    text[MAX_BUFFER_LEN + 1] = '\0';
    printf("513 bytes sent: %s\n", send_message_socket(&one, &two, text) ? "yes" : "no");
    text[MAX_BUFFER_LEN] = '\0';
    printf("512 bytes sent: %s\n", send_message_socket(&one, &two, text) ? "yes" : "no");
    show("received", &two, &one);
    printf("hello sent: %s\n", send_message_socket(&two, &one, "hello") ? "yes" : "no");
    show("received", &one, &two);
    /* What another program can send: too large, and with a zero in the middle. */
    sendto(one.socket, text, sizeof text, 0, (struct sockaddr *)&two.address, sizeof(two.address));
    show("513 bytes", &two, &one);
    sendto(one.socket, "a\0b", 3, 0, (struct sockaddr *)&two.address, sizeof(two.address));
    show("a zero byte", &two, &one);
    close(one.socket);
    close(two.socket);
    fflush(stdout);
    create_new_socket("not an address", 9000);
    printf("not reached\n");
    return 0;
}
