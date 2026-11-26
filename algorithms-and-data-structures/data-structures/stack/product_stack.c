#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define NAME_SIZE 50

// The set of naturals means the non-negative integers {0, 1, 2, 3, ...}.
// The set of naturals is called _N in the comments of this code

typedef struct product { // a struct of type product
    int code;
    char name[NAME_SIZE];
    float price;
} product_t;

typedef struct product_stack { // a struct of type stack
    product_t *info;
    int top;
} product_stack_t;

void create_stack(product_stack_t *p, int size); // Function that allocates the space of the stack.
void display_stack(
    product_stack_t *stack); // Function that shows every element of the stack, if there are any.
void clear_screen();         // Function that clears the screen (dat UX).
void pop(product_stack_t
             *stack); // Function that removes the element on top of the stack, if there is one to remove.
void push(product_stack_t *stack, int count); // Function that adds an element to the stack, if the stack has
                                              // room(within the amount set at the start).

int main() {
    int opt = -1, count = -1;
    product_stack_t *stack;
    stack = (product_stack_t *)malloc(sizeof(product_stack_t)); // Allocates space for the stack structure
    clear_screen();
    printf("-How many products will this stack hold:\n->");
    scanf("%d", &count);
    clear_screen();
    create_stack(stack, count); // Function that allocates the space for the number of elements asked for
    do {
        printf("MENU OPTIONS\n(1) To push a product onto the stack.\n(2) To pop an element from the "
               "stack.\n(3) To list every field of the elements of the stack.\n(0) To end the program\n->");
        scanf("%d", &opt);
        if (opt == 1)
            push(stack, count);
        else if (opt == 2)
            pop(stack);
        else if (opt == 3)
            display_stack(stack);
        else if (opt == 0)
            printf("\n\n-Exiting...\n\n");
        else {
            clear_screen();
            printf("\n\n-Invalid Option.\n\n");
        }
    } while (opt != 0);

    free(stack->info);
    free(stack);

    return 0;
}

void create_stack(product_stack_t *p, int size) {
    product_t *items =
        (product_t *)malloc(size * sizeof(product_t)); // Allocates the number of products asked for.
    p->info = items;                                   // The list gets what was allocated.
    p->top = -1; // Using _N, where the stack starts at 0, so -1 means an empty stack.
}

void display_stack(product_stack_t *stack) {
    int i;
    size_t j;
    clear_screen();
    if (stack->top > -1) {
        printf("\n\n");
        for (i = stack->top; i > -1;
             i--) { // Since _N is still in use, it only prints when there is an element to print ( >= 0).
            if (i == stack->top)
                printf("-------------(Top)--------------\n");

            printf("-Product %d:\n-Code: %d\n-Name: ", i,
                   (stack->info + i)->code); // The variable i walks the stack from the top to the base

            for (j = 0; j < strlen((stack->info + i)->name); j++)
                printf("%c", (stack->info + i)->name[j]);

            printf("-Price: %.2f\n", (stack->info + i)->price);
            if (i > 0)
                printf("--------------------------------\n");
        }
        printf("-------------(base)-------------\n\n\n");
    } else
        printf("\n\n-Nothing to show, the stack is empty.\n\n");
}

void clear_screen() { //"Clearing" function
    const char *term = getenv("TERM");
    if (term == NULL || strcmp(term, "dumb") != 0) {
        printf("\033[H\033[2J");
    }
}

void pop(product_stack_t *stack) {
    clear_screen();
    if (stack->top >= 0) { // Since _N is used, there is an element to remove only when top is >= 0.
        stack->top--;
        printf("\n\n-Top element removed.\n\n");
    } else
        printf("\n\n-Cannot pop, the stack is empty.\n\n");
}

void push(product_stack_t *stack, int count) {
    clear_screen();
    if (stack->top + 1 < count &&
        count > 0) { // It can only push when top+1 is less than the amount given(top + 1 here, because if the
                     // user asks for 1 it would allow two pushes, since after the first one top would be 0).
        stack->top++;
        printf("-Type the code of the product:\n->");
        scanf("%d", &(stack->info + stack->top)->code);
        getchar();
        printf("-Type the name of the product(50 characters at most):\n->");
        fgets((stack->info + stack->top)->name, NAME_SIZE, stdin);
        printf("-Type the price of the product:\n->");
        scanf("%f", &(stack->info + stack->top)->price);
        printf("\n\n");
    } else
        printf("\n\n-Cannot push, the stack is full.\n\n");
}