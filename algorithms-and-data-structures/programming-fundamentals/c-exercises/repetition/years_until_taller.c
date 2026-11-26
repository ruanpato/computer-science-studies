#include <stdio.h>

int main(void) {
    int Chico = 150, Ze = 110, years = 0;
    while (Chico > Ze) {
        Chico += 2;
        Ze += 3;
        years++;
    }
    printf("It will take %d years for Ze to be taller than Chico\n", years);
    return 0;
}
