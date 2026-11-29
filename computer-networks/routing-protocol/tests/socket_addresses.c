/* Opens a UDP socket, asks it for a message, then asks for a socket on an address that is not valid. */
#include "../src/headers/socket.h"
#include <stdio.h>
#include <unistd.h>

int main(void) {
    tp_socket valid = create_new_socket(DEFAULT_SERVER, 9000);
    printf("socket open: %s, port %d\n", valid.socket >= 0 ? "yes" : "no", ntohs(valid.address.sin_port));
    printf("retrieved: %s\n", retrieve_message_socket(&valid) == NULL ? "nothing" : "a message");
    fflush(stdout);
    close(valid.socket);
    create_new_socket("not an address", 9000);
    printf("not reached\n");
    return 0;
}
