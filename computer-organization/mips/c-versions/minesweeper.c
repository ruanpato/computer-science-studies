#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

void compute_bomb_counts(int *field, int num_rows);                                                                        // Computes the value of every cell that is not a bomb from the bombs next to it
void place_bombs(int *field, int num_rows);                                                                         // Places the bombs in the field
void show_field(char *user_field, int num_rows);                                                                        // Shows the minefield

int main(){
    int i, j, n, *field = (int*)malloc(sizeof(int)*82);
    char opt, *user_field = (char*)malloc(sizeof(char)*82);                                                                 // opt a) 5x5, b) 7x7 or c) 9x9 | user_field is what the player sees
    scanf("%c", &opt); n = (opt == 'a' ? 5 : (opt == 'b' ? 7 : 9));                                                     // Ternary to put line len
    memset(field, 0, (n*n)*sizeof(int));                                                                                         // Sets every position of the field to 0
    memset(user_field, '?', (n*n));                                                                                         // Sets every position of user_field to ?
    place_bombs(field, n);                                                                                            // Places the bombs in the field
    compute_bomb_counts(field, n);                                                                                           // Computes the value of the other cells
    while(1){
      
        show_field(user_field, n);
        printf("Type the row and the column of the position (separated by a space): ");
        scanf("%d %d", &j, &i);                                                                                         // Reads the row and the column
        if(*(field+((i-1)+(j-1)*n) ) == 9){                                                                             // If the chosen position has a bomb
            *(user_field+((i-1)+(j-1)*n) ) = (*(field+((i-1)+(j-1)*n) )+48);                                                // +48 turns the int into an ASCII digit
            printf("You picked a bomb and lost!\n");
            show_field(user_field, n);
            break;                                                                                                      // Leaves the loop, "ending the game"
        }else{
            *(user_field+((i-1)+(j-1)*n) ) = (*(field+((i-1)+(j-1)*n) )+48);                                                // +48 turns the int into an ASCII digit and reveals the cell played
        }
    }

    return 0;
}


/*Apparently OK*/
void compute_bomb_counts(int *field, int num_rows){                                                                        // Computes the value of every cell that is not a bomb from the bombs next to it
    for(int i = 0; i < (num_rows*num_rows); i++){
        if(*(field+i) !=9){                                                                                             // Checks that the cell is not a bomb
            if(i-num_rows > 0 && *(field+(i-num_rows)) == 9)                                                        // Checks for a bomb above
                *(field+i)+=1;
            if(i+num_rows < num_rows*num_rows && *(field+(i+num_rows)) == 9)                                    // checks for a bomb below
                *(field+i)+=1;
            if((i+1)%num_rows!=0 && i-1 >= 0 && *(field+(i-1)) == 9)                                                  // Checks for a bomb to the left
                *(field+i)+=1; 
            if((i+1)%num_rows!=num_rows && i+1 < num_rows*num_rows && *(field+(i+1)) == 9)                      // Checks for a bomb to the right
                *(field+i)+=1;
            if((i+1)%num_rows!=num_rows && i-num_rows >= 0 && *(field+(i-num_rows)+1) == 9)                     // Upper right diagonal
                *(field+i)+=1;
            if((i+1)%num_rows!=0 && i-num_rows >= 0 && *(field+(i-num_rows)-1) == 9)                              // Upper left diagonal
                *(field+i)+=1;
            if((i+1)%num_rows!=num_rows && i+num_rows < num_rows*num_rows && *(field+(i+num_rows)+1) == 9)  // Lower right diagonal
                *(field+i)+=1;
            if((i+1)%num_rows!=0 && i+num_rows < num_rows*num_rows && *(field+(i+num_rows)-1) == 9)           // Lower left diagonal
                *(field+i)+=1;
        }
    }
}

void place_bombs(int *field, int num_rows){                                                                         // Places the bombs in the field
    srand((unsigned)time(NULL));
    for(int i = 0; i < num_rows; i++){                                                                                // Puts bombs (value 9) in pseudo-random positions    
        *(field+(rand()%(num_rows*num_rows)+1)) = 9;                                                                // Puts a bomb in a position
    }
}

void show_field(char *user_field, int num_rows){                                                                        // Shows the minefield
    
    printf("  ");for(int i = 1; i <= num_rows; i++) printf(" %d", i); printf("\n");
    
    printf("  |");for(int i = 0; i <= num_rows*2-2; i++) printf("-"); printf("|\n");                                  // Prints the separator line
    for(int i = 0, j=0, k=1; i < (num_rows*num_rows); i++){
        if(j==0)
            printf("%d ", k);
        printf("|%c", *(user_field+i));
        if(j==num_rows-1){
            printf("|\n");
            j=0;k++;
            printf("  |");for(int i = 0; i <= num_rows*2-2; i++) printf("-"); printf("|\n");                          // Prints the separator line
        }else{
            j++;
        }
    }
}