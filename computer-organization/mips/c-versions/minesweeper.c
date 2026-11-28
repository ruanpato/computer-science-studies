#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

// Computes the value of every cell that is not a bomb from the bombs next to it
void compute_bomb_counts(int *field, int num_rows);
// Places the bombs in the field
void place_bombs(int *field, int num_rows);
// Shows the minefield
void show_field(char *user_field, int num_rows);

int main() {
    int i, j, n, *field = (int *)malloc(sizeof(int) * 82);
    // opt a) 5x5, b) 7x7 or c) 9x9 | user_field is what the player sees
    char opt, *user_field = (char *)malloc(sizeof(char) * 82);
    scanf("%c", &opt);
    // Ternary to put line len
    n = (opt == 'a' ? 5 : (opt == 'b' ? 7 : 9));
    // Sets every position of the field to 0
    memset(field, 0, (n * n) * sizeof(int));
    // Sets every position of user_field to ?
    memset(user_field, '?', (n * n));
    // Places the bombs in the field
    place_bombs(field, n);
    // Computes the value of the other cells
    compute_bomb_counts(field, n);
    while (1) {

        show_field(user_field, n);
        printf("Type the row and the column of the position (separated by a space): ");
        // Reads the row and the column
        scanf("%d %d", &j, &i);
        // If the chosen position has a bomb
        if (*(field + ((i - 1) + (j - 1) * n)) == 9) {
            // +48 turns the int into an ASCII digit
            *(user_field + ((i - 1) + (j - 1) * n)) = (*(field + ((i - 1) + (j - 1) * n)) + 48);
            printf("You picked a bomb and lost!\n");
            show_field(user_field, n);
            // Leaves the loop, "ending the game"
            break;
        } else {
            // +48 turns the int into an ASCII digit and reveals the cell played
            *(user_field + ((i - 1) + (j - 1) * n)) = (*(field + ((i - 1) + (j - 1) * n)) + 48);
        }
    }

    return 0;
}

/*Apparently OK*/
// Computes the value of every cell that is not a bomb from the bombs next to it
void compute_bomb_counts(int *field, int num_rows) {
    for (int i = 0; i < (num_rows * num_rows); i++) {
        // Checks that the cell is not a bomb
        if (*(field + i) != 9) {
            // Checks for a bomb above
            if (i - num_rows >= 0 && *(field + (i - num_rows)) == 9)
                *(field + i) += 1;
            // checks for a bomb below
            if (i + num_rows < num_rows * num_rows && *(field + (i + num_rows)) == 9)
                *(field + i) += 1;
            // Checks for a bomb to the left
            if (i % num_rows != 0 && i - 1 >= 0 && *(field + (i - 1)) == 9)
                *(field + i) += 1;
            // Checks for a bomb to the right
            if ((i + 1) % num_rows != 0 && i + 1 < num_rows * num_rows && *(field + (i + 1)) == 9)
                *(field + i) += 1;
            // Upper right diagonal
            if ((i + 1) % num_rows != 0 && i - num_rows >= 0 && *(field + (i - num_rows) + 1) == 9)
                *(field + i) += 1;
            // Upper left diagonal
            if (i % num_rows != 0 && i - num_rows >= 0 && *(field + (i - num_rows) - 1) == 9)
                *(field + i) += 1;
            // Lower right diagonal
            if ((i + 1) % num_rows != 0 && i + num_rows < num_rows * num_rows &&
                *(field + (i + num_rows) + 1) == 9)
                *(field + i) += 1;
            // Lower left diagonal
            if (i % num_rows != 0 && i + num_rows < num_rows * num_rows && *(field + (i + num_rows) - 1) == 9)
                *(field + i) += 1;
        }
    }
}

// Places the bombs in the field
void place_bombs(int *field, int num_rows) {
    srand((unsigned)time(NULL));
    // Puts bombs (value 9) in pseudo-random positions
    for (int i = 0; i < num_rows; i++) {
        // Puts a bomb in a position
        *(field + (rand() % (num_rows * num_rows) + 1)) = 9;
    }
}

// Shows the minefield
void show_field(char *user_field, int num_rows) {

    printf("  ");
    for (int i = 1; i <= num_rows; i++)
        printf(" %d", i);
    printf("\n");

    // Prints the separator line
    printf("  |");
    for (int i = 0; i <= num_rows * 2 - 2; i++)
        printf("-");
    printf("|\n");
    for (int i = 0, j = 0, k = 1; i < (num_rows * num_rows); i++) {
        if (j == 0)
            printf("%d ", k);
        printf("|%c", *(user_field + i));
        if (j == num_rows - 1) {
            printf("|\n");
            j = 0;
            k++;
            // Prints the separator line
            printf("  |");
            for (int i = 0; i <= num_rows * 2 - 2; i++)
                printf("-");
            printf("|\n");
        } else {
            j++;
        }
    }
}