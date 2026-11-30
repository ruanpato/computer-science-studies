#include <ctype.h>
#include <stdio.h>
#include <string.h>

// Latin alphabet {A, B, C, D, E, F, G, H, I, J, K, L, M, N, O, P, Q, R, S, T, U, V, W, X, Y, Z};
int alphabet[26] = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
char name[11234];

void letters_used();
void set_letters();
void permutations();

int main() {
    scanf("%11233[^\n]", name);
    letters_used();
    set_letters();
    permutations();

    return 0;
}

void letters_used() {
    int i;
    printf("%zu\n", strlen(name));
    for (i = 0; (size_t)i < strlen(name); i++) {
        // letters with accents are not counted
        if (name[i] == 'A' || name[i] == 'a') {
            alphabet[0] = 1;
        } else if (name[i] == 'B' || name[i] == 'b') {
            alphabet[1] = 1;
        } else if (name[i] == 'C' || name[i] == 'c') {
            alphabet[2] = 1;
        } else if (name[i] == 'D' || name[i] == 'd') {
            alphabet[3] = 1;
        } else if (name[i] == 'E' || name[i] == 'e') {
            alphabet[4] = 1;
        } else if (name[i] == 'F' || name[i] == 'f') {
            alphabet[5] = 1;
        } else if (name[i] == 'G' || name[i] == 'g') {
            alphabet[6] = 1;
        } else if (name[i] == 'H' || name[i] == 'h') {
            alphabet[7] = 1;
        } else if (name[i] == 'I' || name[i] == 'i') {
            alphabet[8] = 1;
        } else if (name[i] == 'J' || name[i] == 'j') {
            alphabet[9] = 1;
        } else if (name[i] == 'K' || name[i] == 'k') {
            alphabet[10] = 1;
        } else if (name[i] == 'L' || name[i] == 'l') {
            alphabet[11] = 1;
        } else if (name[i] == 'M' || name[i] == 'm') {
            alphabet[12] = 1;
        } else if (name[i] == 'N' || name[i] == 'n') {
            alphabet[13] = 1;
        } else if (name[i] == 'O' || name[i] == 'o') {
            alphabet[14] = 1;
        } else if (name[i] == 'P' || name[i] == 'p') {
            alphabet[15] = 1;
        } else if (name[i] == 'Q' || name[i] == 'q') {
            alphabet[16] = 1;
        } else if (name[i] == 'R' || name[i] == 'r') {
            alphabet[17] = 1;
        } else if (name[i] == 'S' || name[i] == 's') {
            alphabet[18] = 1;
        } else if (name[i] == 'T' || name[i] == 't') {
            alphabet[19] = 1;
        } else if (name[i] == 'U' || name[i] == 'u') {
            alphabet[20] = 1;
        } else if (name[i] == 'V' || name[i] == 'v') {
            alphabet[21] = 1;
        } else if (name[i] == 'W' || name[i] == 'w') {
            alphabet[22] = 1;
        } else if (name[i] == 'X' || name[i] == 'x') {
            alphabet[23] = 1;
        } else if (name[i] == 'Y' || name[i] == 'y') {
            alphabet[24] = 1;
        } else if (name[i] == 'Z' || name[i] == 'z') {
            alphabet[25] = 1;
        }
    }
    printf("Letters: { ");
    for (i = 0; i < 26; i++)
        if (alphabet[i] == 1)
            printf("%c ", (65 + i));
    printf("}\n");
}

void permutations() {
    FILE *file;
    char subset[26], filename[30];
    strcpy(filename, name);
    strcat(filename, ".txt");
    printf("%s\n", filename);
    file = fopen(filename, "w");
    unsigned max, mask, number;
    int i, j;

    max = ~(1 << strlen(name));

    /* The first number is 1. */
    number = 1;

    printf("{ }\n"); // the empty set
    fprintf(file, "{ }\n");
    /* When the number reaches max, the loop
     * ends.
     */
    while (max & number) {
        mask = 1;
        i = j = 0;

        while (max & mask) {
            /* True when number has a 1 bit
             * at the position given by mask. */
            if (number & mask) {
                /* Builds the combination in subset. */
                subset[i] = name[j];
                i++;
            }
            j++;
            /* Shifts the mask */
            mask = mask << 1;
        }

        subset[i] = 0;
        // the subset
        printf("{%s}\n", subset);
        fprintf(file, "{%s}\n", subset);
        number++;
    }
    fclose(file);
}

void set_letters() {
    int i;
    char aux[2] = {0, 0};
    strcpy(name, "");
    for (i = 0; i < 26; i++) {
        if (alphabet[i] == 1) {
            aux[0] = (65 + i);
            strcat(name, aux);
        }
    }
}
