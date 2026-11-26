#include <stdio.h>

typedef struct {
    char items[112];
    int top;
} char_stack_t;

void init_stack(char_stack_t *p) {
    p->top = -1;
}

void push(char_stack_t *p, char c) {
    p->items[++p->top] = c;
}

char pop(char_stack_t *p) {
    return p->items[p->top--];
}

int main() {
    char str[1123];
    char_stack_t p;
    int i, j;

    printf("Sentence:\n");
    fgets(str, 1123, stdin);

    init_stack(&p);
    for (i = j = 0; str[i]; i++) {
        if (str[i] == ' ' || str[i] == '\n') {
            while (str[j] != ' ' && str[j] != '\n') {
                str[j++] = pop(&p);
            }
            j++;
        } else {
            push(&p, str[i]);
        }
    }
    printf("%s", str);

    return 0;
}
