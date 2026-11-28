#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef struct product {
    int code;
    char name[200];
    float price;
} product_t;

typedef struct node {
    product_t info;
    struct node *prev;
    struct node *next;
} node_t;

typedef struct list {
    int item_count;
    node_t *first;
    node_t *last;
} list_t;

void binary_search(node_t *left, node_t *right, int list_length, int search_by, int code, int price);
list_t *create_list();
void destroy_list(list_t *list);
void display_list(list_t *list, int display);
int insertion_sort(list_t *list);
void clear_screen();
int pop(list_t *list, int flag);
int push(list_t *list);
void fill_list(list_t *list);
int selection_sort(list_t *list);
int next_index = 1;

int main() {
    list_t *list = create_list();
    int opt, sorted = 0, search_by, code, price;

    clear_screen();
    do {
        printf("MENU OPTIONS:\n(1) To insert a product into the list.\n(2) To remove an element from the "
               "list.\n");
        printf("(3) To list every field of the elements of the list.\n(4) To fill the list (at random).\n(5) "
               "Sort with Insertion Sort.\n(6) Sort with Selection Sort.\n");
        printf("(7) Sort with Quick Sort.(Not implemented)\n(8) Sort with Merge Sort.(Not implemented)\n%s",
               sorted == 1 ? "(9) To find an element by binary search and show its data.\n(11) Erase every "
                             "element of the list."
                           : "(11) Erase every element of the list.");
        printf("\n(0) To end the program.\n-> ");
        scanf("%d", &opt);
        switch (opt) {
        case 1:
            sorted = push(list);
            break;
        case 2:
            sorted = pop(list, 1);
            break;
        case 3:
            display_list(list, 1);
            break;
        case 4:
            fill_list(list);
            break;
        case 5:
            sorted = insertion_sort(list);
            break;
        case 6:
            sorted = selection_sort(list);
            break;
        case 7:
            //_quickSort(list);
            clear_screen();
            printf("Invalid option\n");
            break;
        case 8:
            //_mergeSort(list);
            clear_screen();
            printf("Invalid option\n");
            break;
        case 9:
            if (sorted == 1) {
                clear_screen();
                printf("Search by code 0 or by price 1\n-> ");
                scanf("%d", &search_by);
                if (search_by == 0) {
                    printf("Type the code\n-> ");
                    scanf("%d", &code);
                    binary_search(list->first, list->last, list->item_count, search_by, code, price);
                } else if (search_by == 1) {
                    printf("Type the price\n-> ");
                    scanf("%d", &price);
                    binary_search(list->first, list->last, list->item_count, search_by, code, price);
                } else {
                    clear_screen();
                    printf("Invalid option\n");
                }
            } else {
                clear_screen();
                printf("Invalid option\n");
            }
            break;
        case 10:
            //_bubbleSort(list);
            clear_screen();
            printf("Invalid option\n");
            break;
        case 11:
            sorted = pop(list, 0);
            break;
        case 0:
            clear_screen();
            printf("Program ended.\n");
            destroy_list(list);
            exit(0);
            break;
        default:
            clear_screen();
            printf("Invalid option!\n");
        }
    } while (opt != 0);
    destroy_list(list);

    return 0;
}

void binary_search(node_t *left, node_t *right, int list_length, int search_by, int code, int price) {
    int i;
    node_t *middle;
    if (list_length <= 0) {
        clear_screen();
        printf("The product cannot be in the list.\n");
        return;
    }
    // This part makes binary search possible on the doubly linked list as it was implemented, but it is more
    // efficient on an array, with "indexes"
    for (i = 0, middle = left; i < (int)(list_length / 2); i++) {
        middle = middle->next;
    }
    if (search_by == 0) {
        if (middle->info.code == code) {
            printf("Product found:\nName: %s\nPrice: %.f\nCode: %d\n", middle->info.name, middle->info.price,
                   middle->info.code);
        } else if (middle->info.code > code) {
            binary_search(left, middle->prev, (int)(list_length / 2), search_by, code, price);
        } else if (middle->info.code < code) {
            binary_search(middle->next, right, list_length - (int)(list_length / 2) - 1, search_by, code,
                          price);
        } else {
            clear_screen();
            printf("The product cannot be in the list.\n");
        }
    } else if (search_by == 1) {
        if (middle->info.price == price) {
            printf("Product found:\nName: %s\nPrice: %.f\nCode: %d\n", middle->info.name, middle->info.price,
                   middle->info.code);
        } else if (middle->info.price > price) {
            binary_search(left, middle->prev, (int)(list_length / 2), search_by, code, price);
        } else if (middle->info.price < price) {
            binary_search(middle->next, right, list_length - (int)(list_length / 2) - 1, search_by, code,
                          price);
        } else {
            clear_screen();
            printf("The product cannot be in the list.\n");
        }
    } else {
        printf("Invalid option.\n");
    }
}

list_t *create_list() {
    list_t *new_list = (list_t *)malloc(sizeof(list_t));
    new_list->first = NULL;
    new_list->last = NULL;
    new_list->item_count = 0;
    return new_list;
}

void display_list(list_t *list, int display) {
    node_t *node;
    int opt;
    clear_screen();
    if (list->item_count == 0) {
        printf("Empty list!\n");
    } else {
        if (display == 1) {
            printf("Type 0 to print from start to end or 1 to print from end to start.\n-> ");
            scanf("%d", &opt);
            if (opt == 0) {
                printf("Products: \n---------------------------------------------------\n");
                for (node = list->first; node != NULL; node = node->next) {
                    printf("Code: %d\nName: %s\nPrice: R$ "
                           "%.2f\n---------------------------------------------------\n",
                           node->info.code, node->info.name, node->info.price);
                }
            } else if (opt == 1) {
                printf("Products: \n---------------------------------------------------\n");
                for (node = list->last; node != NULL; node = node->prev) {
                    printf("Code: %d\nName: %s\nPrice: R$ "
                           "%.2f\n---------------------------------------------------\n",
                           node->info.code, node->info.name, node->info.price);
                }
            } else {
                printf("Invalid option\n");
            }
        } else {
            printf("Products: \n---------------------------------------------------\n");
            for (node = list->first; node != NULL; node = node->next) {
                printf("Code: %d\nName: %s\nPrice: R$ "
                       "%.2f\n---------------------------------------------------\n",
                       node->info.code, node->info.name, node->info.price);
            }
        }
    }
}

void destroy_list(list_t *list) {
    node_t *to_remove, *next_to_remove;
    for (to_remove = list->first; to_remove != NULL; to_remove = next_to_remove) {
        next_to_remove = to_remove->next;
        if (to_remove->prev == NULL && to_remove->next == NULL) {
            list->first = NULL;
            list->last = NULL;
            list->item_count--;
            free(to_remove);
        } else if (to_remove->prev == NULL) {
            list->first = to_remove->next;
            list->first->prev = NULL;
            list->item_count--;
            free(to_remove);
        } else if (to_remove->next == NULL) {
            list->last = to_remove->prev;
            list->last->next = NULL;
            list->item_count--;
            free(to_remove);
        } else {
            to_remove->prev->next = to_remove->next;
            to_remove->next->prev = to_remove->prev;
            list->item_count--;
            free(to_remove);
        }
    }
    free(list);
}

int insertion_sort(list_t *list) {
    node_t *I, *J, *swap, *previous, *next_i;
    int opt;
    clear_screen();
    if (list->item_count >= 2) {
        printf("To sort by code type 0, to sort by price 1.\n-> ");
        scanf("%d", &opt);
        if (opt == 0) {
            for (I = list->first->next; I != NULL; I = next_i) {
                next_i = I->next; // I may move back, so the loop goes on from the node after its old place
                for (J = I; J != NULL; J = previous) { // checks that it is not the first element and that the
                                                       // current one is smaller than the previous one
                    previous = J->prev;
                    if (J->prev != NULL && J->info.code < J->prev->info.code) {
                        swap = J->prev;
                        if (swap->prev == NULL && J->next == NULL) {
                            swap->next = J->next;
                            J->next = swap;
                            J->prev = swap->prev;
                            J->next->prev = J;

                            list->first = J;
                            list->last = J->next;
                        } else if (swap->prev == NULL) {
                            swap->next = J->next;
                            J->next = swap;

                            swap->next->prev = swap;

                            J->prev = swap->prev;
                            J->next->prev = J;

                            list->first = J;
                        } else if (J->next == NULL) {
                            swap->next = J->next;
                            swap->prev->next = J;

                            J->next = swap;

                            J->prev = swap->prev;
                            J->next->prev = J;

                            list->last = J->next;
                        } else {
                            swap->next = J->next;
                            J->next = swap;

                            swap->prev->next = J;
                            swap->next->prev = swap;

                            J->prev = swap->prev;
                            J->next->prev = J;
                        }
                    }
                }
            }
            clear_screen();
            printf("Sorted by code with Insertion Sort.\n");
            return 1;
        } else if (opt == 1) {
            for (I = list->first->next; I != NULL; I = next_i) {
                next_i = I->next; // I may move back, so the loop goes on from the node after its old place
                for (J = I; J != NULL; J = previous) { // checks that it is not the first element and that the
                                                       // current one is smaller than the previous one
                    previous = J->prev;
                    if (J->prev != NULL && J->info.price < J->prev->info.price) {
                        swap = J->prev;
                        if (swap->prev == NULL && J->next == NULL) {
                            swap->next = J->next;
                            J->next = swap;
                            J->prev = swap->prev;
                            J->next->prev = J;

                            list->first = J;
                            list->last = J->next;
                        } else if (swap->prev == NULL) {
                            swap->next = J->next;
                            J->next = swap;

                            swap->next->prev = swap;

                            J->prev = swap->prev;
                            J->next->prev = J;

                            list->first = J;
                        } else if (J->next == NULL) {
                            swap->next = J->next;
                            swap->prev->next = J;

                            J->next = swap;

                            J->prev = swap->prev;
                            J->next->prev = J;

                            list->last = J->next;
                        } else {
                            swap->next = J->next;
                            J->next = swap;

                            swap->prev->next = J;
                            swap->next->prev = swap;

                            J->prev = swap->prev;
                            J->next->prev = J;
                        }
                    }
                }
            }
            clear_screen();
            printf("Sorted by price with Insertion Sort.\n");
            return 1;
        } else {
            clear_screen();
            printf("Invalid option.\n");
        }
    } else {
        clear_screen();
        printf("There are not enough elements to sort.\n");
    }
    return 0;
}

void clear_screen() {
    const char *term = getenv("TERM");
    if (term == NULL || strcmp(term, "dumb") != 0) {
        printf("\033[H\033[2J");
    }
}

int pop(list_t *list, int flag) {
    node_t *to_remove, *next_to_remove;
    int code;
    if (list->item_count == 0) {
        clear_screen();
        printf("Empty list!\n");
    } else {
        if (flag == 1) {
            printf("Type the code of the product to remove: \n-> ");
            scanf("%d", &code);
            for (to_remove = list->first; to_remove != NULL; to_remove = next_to_remove) {
                next_to_remove = to_remove->next;
                if (to_remove->info.code == code) {
                    if (to_remove->prev == NULL && to_remove->next == NULL) {
                        list->first = NULL;
                        list->last = NULL;
                        list->item_count--;
                        free(to_remove);
                    } else if (to_remove->prev == NULL) {
                        list->first = to_remove->next;
                        list->first->prev = NULL;
                        list->item_count--;
                        free(to_remove);
                    } else if (to_remove->next == NULL) {
                        list->last = to_remove->prev;
                        list->last->next = NULL;
                        list->item_count--;
                        free(to_remove);
                    } else {
                        to_remove->prev->next = to_remove->next;
                        to_remove->next->prev = to_remove->prev;
                        list->item_count--;
                        free(to_remove);
                    }
                }
            }
            clear_screen();
            printf("Element removed from the list.\n");
        } else {
            for (to_remove = list->first; to_remove != NULL; to_remove = next_to_remove) {
                next_to_remove = to_remove->next;
                if (to_remove->prev == NULL && to_remove->next == NULL) {
                    list->first = NULL;
                    list->last = NULL;
                    list->item_count--;
                    free(to_remove);
                } else if (to_remove->prev == NULL) {
                    list->first = to_remove->next;
                    list->first->prev = NULL;
                    list->item_count--;
                    free(to_remove);
                } else if (to_remove->next == NULL) {
                    list->last = to_remove->prev;
                    list->last->next = NULL;
                    list->item_count--;
                    free(to_remove);
                } else {
                    to_remove->prev->next = to_remove->next;
                    to_remove->next->prev = to_remove->prev;
                    list->item_count--;
                    free(to_remove);
                }
            }
            clear_screen();
            printf("Every element of the list was erased.\n");
        }
    }
    return 0;
}

int push(list_t *list) {
    node_t *aux = (node_t *)malloc(sizeof(node_t));
    clear_screen();
    printf("Type the code of the product: \n-> ");
    scanf("%d", &aux->info.code);
    printf("Type the name of the product: \n-> ");
    getchar();
    fgets(aux->info.name, 20, stdin);
    aux->info.name[strlen(aux->info.name) - 1] = '\0';
    printf("Type the price of the product: \n-> ");
    scanf("%f", &aux->info.price);

    if (list->item_count == 0) { // Empty list
        aux->prev = NULL;
        aux->next = NULL;
        list->first = aux;
        list->last = aux;
        list->item_count++;
    } else { // Inserts at the end
        list->last->next = aux;
        aux->prev = list->last;
        aux->next = NULL;
        list->last = aux;
        list->item_count++;
    }
    return 0;
}

void fill_list(list_t *list) {
    int i, siz;
    char aux[112];
    srand(time(NULL));
    clear_screen();
    printf("Type how many numbers to generate at random(for 100 type a value <= 0)\n-> ");
    scanf("%d", &siz);
    if (siz <= 0)
        siz = 100;
    for (i = 0; i < siz; i++) {
        node_t *node = (node_t *)malloc(sizeof(node_t));
        node->info.code = rand() % 1000;
        sprintf(aux, "%d", next_index);
        strcpy(node->info.name, "Nº");
        strcat(node->info.name, aux);
        strcat(node->info.name, " gerado \"aleatoriamente\".");
        node->info.price = ((float)(rand() % (1000) - (rand() % 1000) / rand() % 100) * 100.3) / 100.5;
        if (list->item_count == 0) { // Empty list
            node->prev = NULL;
            node->next = NULL;
            list->first = node;
            list->last = node;
            list->item_count++;
        } else { // Inserts at the end
            list->last->next = node;
            node->prev = list->last;
            node->next = NULL;
            list->last = node;
            list->item_count++;
        }
        next_index++;
    }
}

int selection_sort(list_t *list) {
    node_t *swap, *J, *I, *smallest, *next_i;
    int opt;
    if (list->item_count >= 2) {
        clear_screen();
        printf("To sort by code type 0, to sort by price 1\n-> ");
        scanf("%d", &opt);
        if (opt == 0) {
            for (I = list->first; I != NULL; I = next_i) {
                smallest = I;
                for (J = I->next; J != NULL; J = J->next) {
                    if (smallest->info.code > J->info.code)
                        smallest = J;
                }
                next_i = I->next;
                if (smallest != I) {
                    if (I->prev == NULL && smallest->next == NULL) {
                        smallest->next = I->next;
                        smallest->next->prev = smallest;

                        I->prev = smallest->prev;

                        smallest->prev = NULL;

                        I->prev->next = I;
                        I->next = NULL;

                        list->first = smallest;
                        list->last = I;
                    } else if (smallest->next == NULL) {
                        I->prev->next = smallest;
                        smallest->next = I->next;

                        smallest->next->prev = smallest;
                        I->next = NULL;

                        smallest->prev->next = I;
                        swap = I->prev;

                        I->prev = smallest->prev;
                        smallest->prev = swap;

                        list->last = I;
                    } else if (I->prev == NULL) {
                        I->prev = smallest->prev;
                        I->prev->next = I;

                        smallest->prev = NULL;

                        swap = smallest->next;

                        smallest->next = I->next;
                        smallest->next->prev = smallest;

                        I->next = swap;
                        I->next->prev = I;

                        list->first = smallest;
                    } else {
                        swap = I->prev;

                        I->prev = smallest->prev;
                        I->prev->next = I;

                        smallest->prev = swap;
                        smallest->prev->next = smallest;

                        swap = smallest->next;

                        smallest->next = I->next;
                        smallest->next->prev = smallest;

                        I->next = swap;
                        I->next->prev = I;
                    }
                }
            }
            clear_screen();
            printf("Sorted by code with Selection Sort\n");
            return 1;
        } else if (opt == 1) {
            for (I = list->first; I != NULL; I = next_i) {
                smallest = I;
                for (J = I->next; J != NULL; J = J->next) {
                    if (smallest->info.price > J->info.price)
                        smallest = J;
                }
                next_i = I->next;
                if (smallest != I) {
                    if (I->prev == NULL && smallest->next == NULL) {
                        smallest->next = I->next;
                        smallest->next->prev = smallest;

                        I->prev = smallest->prev;

                        smallest->prev = NULL;

                        I->prev->next = I;
                        I->next = NULL;

                        list->first = smallest;
                        list->last = I;
                    } else if (smallest->next == NULL) {
                        I->prev->next = smallest;
                        smallest->next = I->next;

                        smallest->next->prev = smallest;
                        I->next = NULL;

                        smallest->prev->next = I;
                        swap = I->prev;

                        I->prev = smallest->prev;
                        smallest->prev = swap;

                        list->last = I;
                    } else if (I->prev == NULL) {
                        I->prev = smallest->prev;
                        I->prev->next = I;

                        smallest->prev = NULL;

                        swap = smallest->next;

                        smallest->next = I->next;
                        smallest->next->prev = smallest;

                        I->next = swap;
                        I->next->prev = I;

                        list->first = smallest;
                    } else {
                        swap = I->prev;

                        I->prev = smallest->prev;
                        I->prev->next = I;

                        smallest->prev = swap;
                        smallest->prev->next = smallest;

                        swap = smallest->next;

                        smallest->next = I->next;
                        smallest->next->prev = smallest;

                        I->next = swap;
                        I->next->prev = I;
                    }
                }
            }
            clear_screen();
            printf("Sorted by price with Selection Sort\n");
            return 1;
        } else {
            clear_screen();
            printf("Invalid option\n");
        }
    } else {
        clear_screen();
        printf("There are not enough elements to sort\n");
    }
    return 0;
}