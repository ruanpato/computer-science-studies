#include <stdio.h>
#include <stdlib.h>

typedef struct list {
    int value;
    struct list *next;
} list_t;

list_t *init_list() {
    return NULL;
}

list_t *insert(list_t *list, int value) {
    list_t *new_node, *cur = list;
    list_t *previous = init_list();

    while (cur != NULL && cur->value < value) {
        previous = cur;
        cur = cur->next;
    }

    new_node = malloc(sizeof(list_t));
    new_node->value = value;

    if (previous == NULL) {
        new_node->next = cur;
        return new_node;
    }

    new_node->next = previous->next;
    previous->next = new_node;

    return list;
}

list_t *erase(list_t *list, int value) {
    list_t *cur = list;
    list_t *previous = init_list();

    if (list == NULL)
        return list;

    while (cur != NULL && cur->value != value) {
        previous = cur;
        cur = cur->next;
    }

    if (cur != NULL) {
        if (previous == NULL) {
            cur = cur->next;
            free(list);
            return cur;
        }
        previous->next = cur->next;
        free(cur);
    }

    return list;
}

int main() {
    int n;
    list_t *cur, *list = init_list();

    printf("Fill the list with integers (type 0 to go on): ");
    while (scanf("%d", &n), n) {
        list = insert(list, n);
    }

    printf("Erase inserted values (type 0 to go on): ");
    while (scanf("%d", &n), n) {
        list = erase(list, n);
    }

    printf("Sorted values\n");
    for (cur = list; cur != NULL; cur = cur->next) {
        printf("%s%d", cur == list ? "" : " ", cur->value);
    }
    printf("\n");

    while (list != NULL) {
        list = erase(list, list->value);
    }

    return 0;
}
