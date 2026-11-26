#include "domino.h"
#include "piece_list.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void clear_screen();

int main(void) {
    int i;
    int left_part, right_part;
    int victory;

    piece_t *p;

    piece_t *deck_player = new_list();
    piece_t *deck_pc = new_list();
    piece_t *deck_table = new_list();
    piece_t *deck_back = new_set();

    for (i = 0; i < 7; i++) {
        deck_player = draw_piece(deck_player, &deck_back);
        deck_pc = draw_piece(deck_pc, &deck_back);
    }

    while (1) {
        while (1) { // Player's turn
            clear_screen();
            printf("To play a piece type its two numbers, to draw type -1 -1 and to pass -2 -2.\n");
            printf("\nTable\n");
            print_pieces(deck_table);
            printf("Your hand\n");
            print_pieces(deck_player);
            printf("The computer has %d pieces\n", count_pieces(deck_pc));
            printf("Your move: ");
            scanf("%d %d", &left_part, &right_part);

            if (left_part == -1 || right_part == -1) {
                if (deck_back == NULL)
                    break;

                deck_player = draw_piece(deck_player, &deck_back);
                continue;
            }

            else if (left_part == -2 || right_part == -2) {
                break;
            }

            if (!playable_numbers(deck_table, deck_player, right_part, left_part)) {
                printf("Choose a valid piece or pass!\n");
                continue;
            }

            deck_player = push_table(deck_player, &deck_table, right_part, left_part);
            break;
        }

        if (deck_player == NULL)
            break; // Checks whether the player won(that is, whether they have no pieces left)

        // Computer's move
        deck_pc = computer_move(deck_pc, deck_player, &deck_table, &deck_back);

        if (deck_back != NULL)
            continue;

        for (p = deck_player; p != NULL; p = p->right) {
            if (playable(p, deck_table))
                continue;
        }

        for (p = deck_pc; p != NULL; p = p->right) {
            if (playable(p, deck_table))
                continue;
        }

        break;
    }

    if (deck_player == NULL)
        victory = 1;
    else if (deck_pc == NULL)
        victory = 0;
    else if (count_pieces(deck_player) < count_pieces(deck_pc))
        victory = 1;
    else if (count_pieces(deck_player) > count_pieces(deck_pc))
        victory = 0;
    else
        victory = -1;

    if (victory == 1)
        printf("You won!\n");
    else if (victory == 0)
        printf("You lost.\n");
    else
        printf("Draw!\n");

    while (deck_player != NULL) {
        deck_player = erase(deck_player, deck_player->right_number, deck_player->left_number);
    }
    while (deck_pc != NULL) {
        deck_pc = erase(deck_pc, deck_pc->right_number, deck_pc->left_number);
    }
    while (deck_table != NULL) {
        deck_table = erase(deck_table, deck_table->right_number, deck_table->left_number);
    }
    while (deck_back != NULL) {
        deck_back = erase(deck_back, deck_back->right_number, deck_back->left_number);
    }

    return 0;
}

void clear_screen() {
    const char *term = getenv("TERM");
    if (term == NULL || strcmp(term, "dumb") != 0) {
        printf("\033[H\033[2J");
    }
}
