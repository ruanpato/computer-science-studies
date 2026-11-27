#include <stdio.h>
#include <string.h>

int main() {
    char sex[20];
    fgets(sex, 20, stdin);
    printf(sex[0] == 'M' ? "Male\n" : sex[0] == 'F' ? "Female\n" : "Other\n");
    return 0;
}
