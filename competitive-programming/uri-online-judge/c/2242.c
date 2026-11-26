#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main() {
    int i, j, flag = 0;
    char laugh[51], vowels[51];
    scanf("%s", laugh);
    memset(vowels, '\0', sizeof(vowels));
    for (i = 0, j = 0; i < (int)strlen(laugh); i++) { // remove the consonants
        if (laugh[i] == 'a' || laugh[i] == 'e' || laugh[i] == 'i' || laugh[i] == 'o' || laugh[i] == 'u') {
            vowels[j] = laugh[i];
            j++;
        }
    }
    for (i = 0, j = strlen(vowels) - 1; i < (int)strlen(vowels); i++) {
        if (vowels[i] == vowels[j])
            flag++;
        else
            break;
        j--;
    }

    printf((int)strlen(vowels) == flag ? "S\n" : "N\n");

    return 0;
}