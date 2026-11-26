#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define NAME_SIZE 50

typedef struct product {
    int code;
    char name[NAME_SIZE];
    float price;

} product_t;

typedef struct node {
    product_t product;
    struct node *next;
} node_t;

void display(node_t *list);
node_t *create_node();
node_t *pop(node_t *list, int n, bool *found, int element_count);
node_t *push(node_t *list, product_t prod);
void register_product(product_t *product);
int list_size(node_t *list);

int main() {
    bool found;
    int option, code, element_count;
    node_t *list;
    list = NULL;
    product_t new_product;
    do {
        printf("\n\n\n|   MENU OPTIONS:\n|   (1) To insert a product into the list.|\n|   (2) To remove an "
               "element from the list.|\n|   (3) To list every field of the elements of the list.|\n|   (0) "
               "To end the program.|\n-> ");
        scanf("%d", &option);
        switch (option) {
        case 1: {
            getchar();
            register_product(&new_product);
            list = push(list, new_product);
            break;
        }
        case 2: {
            printf("\n|   Type the code of the product to remove|\n-> ");
            scanf("%d", &code);
            element_count = list_size(list);
            list = pop(list, code, &found, element_count);
            if (found) {
                printf("\n\n\n|   Operation succeeded\n\n");
            } else {
                printf("\n\n\n|   Element not in the list\n\n");
            }
            break;
        }
        case 3: {
            display(list);
            break;
        }
        case 0: {
            printf("\n\n\n|   Exiting...|\n\n");
            break;
        }
        default: {
            printf("\n\n\n|   Invalid option|\n\n");
        }
        }

    } while (option != 0);
    return 0;
}

node_t *push(node_t *list, product_t prod) {
    node_t *new_node = (node_t *)malloc(sizeof(node_t));
    new_node->product = prod;
    new_node->next = list;
    return new_node;
}

void register_product(product_t *product) {
    printf("\n\n|   Type the name of the product|\n-> ");
    fgets(product->name, 50, stdin);
    product->name[strlen(product->name) - 1] = '\0';
    printf("|   Type the price of the product|\n-> ");
    scanf("%f", &product->price);
    printf("|   Type the code of the product|\n-> ");
    scanf("%d", &product->code);
}

void display(node_t *list) {
    node_t *aux = list;
    if (list == NULL)
        printf("\n\n\n|   Empty List|\n\n");
    else {
        printf("\n\n--------------------------------\n");
        for (aux; aux != NULL; aux = aux->next) {
            printf("|   Code: %d|\n", aux->product.code);
            printf("|   Product: %s|\n", aux->product.name);
            printf("|   Price: R$ %.2f|\n", aux->product.price);
            printf("--------------------------------\n");
        }
    }
}

int list_size(node_t *list) {
    int count;
    for (list; list != NULL; list = list->next)
        count++;

    return count;
}

node_t *pop(node_t *list, int n, bool *found, int element_count) {
    int count = 0;
    node_t *aux = list, *previous, *temp;
    previous = NULL;
    for (aux; aux != NULL; aux = aux->next) {
        if (aux->product.code == n && previous != NULL) {
            previous->next = aux->next;
            free(aux);
            *found = true;
            return list;
        } else if (aux->product.code == n && previous == NULL) {
            list = aux->next;
            free(aux);
            *found = true;
            return list;
        } else {
            count++;
            *found = false;
        }
        previous = aux;
    }
    return list;
}

node_t *create_node() {
    node_t *list = (node_t *)malloc(sizeof(node_t));
    list->next = NULL;
    return list;
}