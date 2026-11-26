#include <stdio.h>
#include <stdio_ext.h>
#include <stdlib.h>
#include <string.h>

typedef struct product {
    int code;
    char name[20];
    float price;
} product_t;

typedef struct node {
    product_t info;
    struct node *next;
    struct node *prev;
} node_t;

typedef struct list {
    int item_count;
    node_t *first;
    node_t *last;
} list_t;

void destroy_list(list_t *list);
void display_list(list_t *list);
list_t *create_list();
void clear_screen();
void pop(list_t *list);
void push(list_t *list);
int code_exists(list_t *list, int code);

int main() {
    int opt;
    list_t *list = create_list();

    do {
        printf("MENU OPTIONS:\n(1) To insert a product into the list.\n(2) To remove an element from the "
               "list.\n(3) To list every element of the list.\n(0) To end the program\n");
        scanf("%d", &opt);
        switch (opt) {
        case 1:
            push(list);
            break;
        case 2:
            pop(list);
            break;
        case 3:
            display_list(list);
            break;
        case 0:
            clear_screen();
            printf("Program ended.\n");
            destroy_list(list);
            exit(0);
            break;
        default:
            clear_screen();
            printf("\n\n\nInvalid option\n\n");
        }
    } while (opt != 0);
    destroy_list(list);

    return 0;
}

void display_list(list_t *list) {
    node_t *aux;
    clear_screen();
    if (list->item_count == 0) {
        printf("\nEmpty list.\n");
    } else {
        int i = 1;
        printf("PRODUCTS:\n-------------------------------------------------\n");
        for (aux = list->first; aux != NULL; aux = aux->next) {
            printf("Product %d\nCode: %d\nName: %s.\nPrice: R$ "
                   "%.f.\n-------------------------------------------------\n",
                   i, aux->info.code, aux->info.name, aux->info.price);
            i++;
        }
        printf("\n\n");
    }
}

list_t *create_list() {
    list_t *list = (list_t *)malloc(sizeof(list_t));
    list->first = NULL;
    list->last = NULL;
    list->item_count = 0;
    return list;
}

void clear_screen() {
    const char *term = getenv("TERM");
    if (term == NULL || strcmp(term, "dumb") != 0) {
        printf("\033[H\033[2J");
    }
}

void pop(list_t *list) {
    int code;
    clear_screen();
    node_t *to_remove, *next;
    if (list->item_count == 0) {
        printf("Empty list!\n");
    } else {
        do {
            printf("Type the code of the product to remove from the list: \n");
            scanf("%d", &code);
            if (code_exists(list, code) == 0) {
                clear_screen();
                printf("Product code not registered.\n");
            }
        } while (code_exists(list, code) != 1);

        for (to_remove = list->first; to_remove != NULL; to_remove = next) {
            next = to_remove->next;
            if (to_remove->info.code == code) {
                if (to_remove->prev == NULL &&
                    to_remove->next == NULL) { // Removal when the list has a single element.
                    list->first = NULL;
                    list->last = NULL;
                    list->item_count--;
                    free(to_remove);
                } else if (to_remove->prev == NULL) { // Removal of the first element of the list.
                    to_remove->next->prev = NULL;
                    list->first = to_remove->next;
                    list->item_count--;
                    free(to_remove);
                } else if (to_remove->next == NULL) { // Removal of the last element of the list.
                    list->last = to_remove->prev;
                    to_remove->prev->next = NULL;
                    list->item_count--;
                    free(to_remove);
                } else { // Removal of an element in the middle of the list.
                    to_remove->next->prev = to_remove->prev;
                    to_remove->prev->next = to_remove->next;
                    list->item_count--;
                    free(to_remove);
                }
            }
        }
    }
}

void push(list_t *list) {
    node_t *new_node = (node_t *)malloc(sizeof(node_t));
    clear_screen();
    do {
        printf("Type the code of the product: \n");
        scanf("%d", &new_node->info.code);
        if (code_exists(list, new_node->info.code) == 1) {
            clear_screen();
            printf("A product with this code already exists!\n");
        }
    } while ((code_exists(list, new_node->info.code) != 0));
    printf("Type the name of the product:\n");
    getchar();
    fgets(new_node->info.name, 20, stdin);
    new_node->info.name[strlen(new_node->info.name) - 1] = '\0';
    printf("Type the price of the product:\n");
    scanf("%f", &new_node->info.price);

    if (list->item_count == 0) { // Empty list
        new_node->prev = NULL;
        new_node->next = NULL;
        list->first = new_node;
        list->last = new_node;
        list->item_count++;
    } else {
        new_node->prev = list->last;
        list->last->next = new_node;
        new_node->next = NULL;
        list->last = new_node;
        list->item_count++;
    }
}

int code_exists(list_t *list, int code) {
    node_t *aux;
    if (list->item_count == 0) {
        return 0;
    } else {
        for (aux = list->first; aux != NULL; aux = aux->next) {
            if (aux->info.code == code)
                return 1;
        }
        return 0;
    }
}

void destroy_list(list_t *list) {
    node_t *to_remove, *next;

    for (to_remove = list->first; to_remove != NULL; to_remove = next) {
        next = to_remove->next;
        if (to_remove->prev == NULL &&
            to_remove->next == NULL) { // Removal when the list has a single element.
            list->first = NULL;
            list->last = NULL;
            list->item_count--;
            free(to_remove);
        } else if (to_remove->prev == NULL) { // Removal of the first element of the list.
            to_remove->next->prev = NULL;
            list->first = to_remove->next;
            list->item_count--;
            free(to_remove);
        } else if (to_remove->next == NULL) { // Removal of the last element of the list.
            list->last = to_remove->prev;
            to_remove->prev->next = NULL;
            list->item_count--;
            free(to_remove);
        } else { // Removal of an element in the middle of the list.
            to_remove->next->prev = to_remove->prev;
            to_remove->prev->next = to_remove->next;
            list->item_count--;
            free(to_remove);
        }
    }
    free(list);
}