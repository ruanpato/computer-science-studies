#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char name[50];
    char address[100];
    int id_number;
} student_t;

int main() {
    int count, i;
    student_t *v;
    printf("Type the length of vector: ");
    scanf("%d", &count);
    getchar();
    v = (student_t *)malloc(sizeof(student_t) * count);

    for (i = 0; i < count; i++) {
        printf("Type the name of student:\n->");
        fgets((v + i)->name, 50, stdin);
        (v + i)->name[strlen((v + i)->name) - 1] = '\0';
        printf("Type the address of student:\n->");
        fgets((v + i)->address, 100, stdin);
        (v + i)->address[strlen((v + i)->address) - 1] = '\0';
        printf("Type the id of student:\n->");
        scanf("%d", &(v + i)->id_number);
        getchar();
    }

    for (i = 0; i < count; i++) {
        printf("|Position [%d].\nAddress(pointer) [%p].\n|->Name: %s\n|->Student address: %s\n|-> Student "
               "id: %d\n",
               i, (void *)(v + i), (v + i)->name, (v + i)->address, (v + i)->id_number);
    }

    free(v);
    return 0;
}