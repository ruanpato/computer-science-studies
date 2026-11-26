#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAX 8

typedef struct node {
    int value;
    struct node *next;
} node_t;

typedef struct bucket {
    node_t *first;
} bucket_t;

void display(bucket_t *table[]);
void search(bucket_t *table[]);
void start(bucket_t *table[]);
void push(bucket_t *table[]);
void clear_screen();

int main() {
    int i, op = -1;
    bucket_t *table[MAX];
    start(table);

    do {
        printf("\nMENU:\n(1) Insert an element\n(2) Search for an element\n(3) Show every element\n(0) "
               "Exit\n->");
        scanf("%d", &op);
        if (op == 1) {
            clear_screen();
            push(table);
        } else if (op == 2) {
            clear_screen();
            search(table);
        } else if (op == 3) {
            display(table);
        } else if (op == 0) {
            clear_screen();
            printf("Exiting...\n");
        } else {
            printf("\n\n\nInvalid option!\n\n");
        }

    } while (op != 0);
    for (i = 0; i < MAX; i++) {
        while (table[i]->first != NULL) {
            node_t *next = table[i]->first->next;
            free(table[i]->first);
            table[i]->first = next;
        }
        free(table[i]);
    }

    return 0;
}

void display(bucket_t *table[]) {
    int i;
    node_t *aux;
    for (i = 0; i != MAX; i++) {
        if (table[i]->first != NULL) {
            printf("Key [%d] = ", i);
            for (aux = table[i]->first; aux != NULL; aux = aux->next) {
                printf("%d\n", aux->value);
            }
            printf("\n");
        } else {
            printf("Key [%d] has no elements\n", i);
        }
    }
}

void search(bucket_t *table[]) {
    int n, i;
    printf("Type the value of the element to search for\n->");
    scanf("%d", &n);
    i = (n % MAX + MAX) % MAX;
    for (node_t *aux = table[i]->first; aux != NULL; aux = aux->next) {
        if (aux->value == n) {
            printf("The value is in %d\n", i);
            return;
        }
    }
    printf("\n\n\nThe value given is not in this data set\n\n");
}

void start(bucket_t *table[]) {
    int i;
    for (i = 0; i != MAX; i++) {
        table[i] = (bucket_t *)malloc(sizeof(bucket_t));
        table[i]->first = NULL;
    }
}

void push(bucket_t *table[]) {
    int i;
    node_t *aux = NULL;
    node_t *new_node = (node_t *)malloc(sizeof(node_t));
    printf("Type the value of the element to insert\n->");
    scanf("%d", &new_node->value);
    new_node->next = NULL;
    i = (new_node->value % MAX + MAX) % MAX;
    if (table[i]->first == NULL) {
        table[i]->first = new_node;
    } else {
        for (aux = table[i]->first; aux != NULL; aux = aux->next)
            printf("%d\n", aux->value);
        for (aux = table[i]->first; aux->next != NULL; aux = aux->next)
            ;
        aux->next = new_node;
    }
    printf("\n");
}

void clear_screen() {
    const char *term = getenv("TERM");
    if (term == NULL || strcmp(term, "dumb") != 0) {
        printf("\033[H\033[2J");
    }
}
