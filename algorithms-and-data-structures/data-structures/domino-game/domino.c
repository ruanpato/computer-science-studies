#include "piece_list.h"
#include <stdio.h>

#define PIECE_MAX 7

piece_t *computer_move(piece_t *deck_pc, piece_t *deck_player, piece_t **deck_table, piece_t **deck_back) {

    piece_t *p;

    int i;
    int bool1, bool2;

    piece_t *unknown = add(deck_player, *deck_back);

    int *freq_order = frequency(unknown);
    while (unknown != NULL) {
        unknown = erase(unknown, unknown->right_number, unknown->left_number);
    }
    unknown = NULL;

    for (i = 0; i < PIECE_MAX; i++) {

        for (p = deck_pc; p != NULL; p = p->right) {

            bool1 = (int)p->right_number == freq_order[i] &&
                    (*deck_table == NULL || p->left_number == table_left_number(*deck_table) ||
                     p->left_number == table_right_number(*deck_table));
            bool2 = (int)p->left_number == freq_order[i] &&
                    (*deck_table == NULL || p->right_number == table_left_number(*deck_table) ||
                     p->right_number == table_right_number(*deck_table));

            if (bool1 || bool2) {
                free(freq_order);
                deck_pc = push_table(deck_pc, deck_table, p->right_number, p->left_number);
                return deck_pc;
            }
        }

        if (i == PIECE_MAX - 1 && *deck_back != NULL) {
            deck_pc = draw_piece(deck_pc, deck_back);

            unknown = add(deck_player, *deck_back);
            free(freq_order);
            freq_order = frequency(unknown);
            while (unknown != NULL) {
                unknown = erase(unknown, unknown->right_number, unknown->left_number);
            }
            unknown = NULL;

            i = -1;
        }
    }

    free(freq_order);
    return deck_pc;
}

int can_play(piece_t *deck_a, piece_t *deck_table) {
    piece_t *p;

    for (p = deck_a; p != NULL; p = p->right) {
        if (playable(p, deck_table))
            return 1;
    }

    return 0;
}
