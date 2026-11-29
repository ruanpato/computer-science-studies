#include <arpa/inet.h>  // sockaddr_in
#include <stdbool.h>    // bool
#include <sys/socket.h> // socket()

#define MAX_BUFFER_LEN 512
#define DEFAULT_SERVER "127.0.0.1"

typedef struct socket {
    struct sockaddr_in address;
    int socket;
} tp_socket;

tp_socket create_new_socket(char *host, int port);
void die(char *s);
char *retrieve_message_socket(tp_socket *my_socket);
bool send_message_socket(tp_socket *origin_socket, tp_socket *destination_socket, char *message);
