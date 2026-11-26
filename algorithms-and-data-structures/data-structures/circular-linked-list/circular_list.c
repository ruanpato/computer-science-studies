#include <stdio.h>
#include <stdlib.h>
/*Struct---------------------------------------------------------------------------------------------------------------------------------------------------*/

typedef struct node {
    int value;
    struct node *next;
} list_t;

/*Initialise-----------------------------------------------------------------------------------------------------------------------------------------------*/

list_t *init_list() {
    return NULL;
}

/*Insertion--------------------------------------------------------------------------------------------------------------------------------------------*/

list_t *insert(list_t *head, int value) {
    list_t *n = (list_t *)malloc(sizeof(list_t));
    list_t *r, *p, *a, *b;
    int aux;

    n->value = value;

    if (head == NULL) {
        head = n;
        n->next = n;
        return head;
    }

    if (head->next == head) {
        head->next = n;
        n->next = head;
        if (head->value < n->value) {
            aux = head->value;
            head->value = n->value;
            n->value = aux;
        }
        return head;
    }

    r = p = head;
    r = r->next;
    for (; r != head; r = r->next) {
        p = r;
    }

    p->next = n;
    n->next = r;

    a = b = head;
    a = a->next;
    for (; a != head; a = a->next) {
        if (a->value > b->value) {
            aux = a->value;
            a->value = b->value;
            b->value = aux;
        }
        b = a;
    }

    return head;
}

/*Remove------------------------------------------------------------------------------------------------------------------------------------------------*/

list_t *erase(list_t *head, int value) {
    list_t *p, *r;
    p = r = head;
    if (head->next == head) {
        if (head->value == value) {
            free(head);
            head = NULL;
        }
        return head;
    }

    r = r->next;
    for (; r != head; r = r->next) {
        if (r->value == value) {
            p->next = r->next;
            free(r);
            r = NULL;
            return head;
        }
        p = r;
    }
    return head;
}

/*Printing------------------------------------------------------------------------------------------------------------------------------------------------*/

void print_list(list_t *head) {
    list_t *p = head;

    if (p != NULL) {
        do {
            printf("%d\n", p->value);
            p = p->next;
        } while (p != head);
    } else {
        printf("\nThe list is empty\n");
    }
}

/*Main-----------------------------------------------------------------------------------------------------------------------------------------------------*/

int main() {
    list_t *head = init_list();
    head = insert(head, 2);
    head = insert(head, 1);
    head = insert(head, 13);
    head = insert(head, 37);
    head = insert(head, 559);
    head = insert(head, 5591);
    head = insert(head, 1123);
    print_list(head);
    erase(head, 5);
    erase(head, 5591);
    printf("\n/"
           "================================================================================================="
           "==========================================================/\n\n");
    print_list(head);
    while (head->next != head) {
        head = erase(head, head->next->value);
    }
    erase(head, head->value);
    return 0;
}

/*END==========================================================================================================================================================*/