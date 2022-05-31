typedef struct header_message {
   char* destination_router_id;
   char* origin_router_id;
   char* type;
} tp_header_message;

typedef struct message {
   tp_header_message header;
   char* payload;
} tp_message;

tp_message new_message(char payload[], char destination_router_id[], char origin_router_id[], char type[]);
char* to_string_message(tp_message message);
