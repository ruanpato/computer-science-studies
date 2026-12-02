/* Records what the computer player of domino-game does in random positions, for tests/test_players.py.
 *
 * It calls computer_move of domino-game/domino.c, unchanged, in positions where at least one piece fits, and
 * prints one line per position: the hand in the order of its list, the two ends (- - for an empty table), the
 * other hand with the pile, the piece played, and the two ends after it. README.md has the command. */
#include "domino.h"
#include <stdio.h>

enum { PIECE_COUNT = 28, POSITIONS = 600 };

static unsigned long long random_state = 20261202;

/* A linear congruential generator, so that the file is the same on every system. */
static int below(int limit) {
    random_state = random_state * 6364136223846793005ULL + 1442695040888963407ULL;
    return (int)((random_state >> 33) % (unsigned long long)limit);
}

static void print_hand(piece_t *hand) {
    const char *separator = "";
    for (piece_t *p = hand; p != NULL; p = p->right) {
        printf("%s%d%d", separator, p->left_number, p->right_number);
        separator = " ";
    }
}

static int has(piece_t *hand, int a, int b) {
    for (piece_t *p = hand; p != NULL; p = p->right)
        if ((p->left_number == a && p->right_number == b) || (p->left_number == b && p->right_number == a))
            return 1;
    return 0;
}

static void clear(piece_t *list) {
    while (list != NULL)
        list = erase(list, list->right_number, list->left_number);
}

int main(void) {
    int pieces[PIECE_COUNT][2];
    int recorded = 0;

    printf("# hand | ends | unseen pieces | piece played | ends after it\n");
    while (recorded < POSITIONS) {
        int count = 0;
        for (int a = 0; a <= 6; a++)
            for (int b = a; b <= 6; b++, count++) {
                pieces[count][0] = a;
                pieces[count][1] = b;
            }
        for (int i = PIECE_COUNT - 1; i > 0; i--) {
            int j = below(i + 1), a = pieces[i][0], b = pieces[i][1];
            pieces[i][0] = pieces[j][0];
            pieces[i][1] = pieces[j][1];
            pieces[j][0] = a;
            pieces[j][1] = b;
        }

        int own = 1 + below(7), others = below(8), in_pile = below(8);
        int before[7][2];
        piece_t *hand = new_list(), *other = new_list(), *pile = new_list(), *table = new_list();
        for (int i = 0; i < own; i++)
            hand = add_right(hand, pieces[i][1], pieces[i][0]);
        for (int i = 0; i < others; i++)
            other = add_right(other, pieces[own + i][1], pieces[own + i][0]);
        for (int i = 0; i < in_pile; i++)
            pile = add_right(pile, pieces[own + others + i][1], pieces[own + others + i][0]);
        if (below(8) > 0) /* One stand-in for the whole line: only its ends matter. */
            table = add_right(table, below(7), below(7));

        if (table == NULL || can_play(hand, table)) {
            print_hand(hand);
            if (table == NULL)
                printf(" | - - | ");
            else
                printf(" | %d %d | ", table_left_number(table), table_right_number(table));
            print_hand(other);
            if (other != NULL && pile != NULL)
                printf(" ");
            print_hand(pile);
            for (int i = 0; i < own; i++) {
                before[i][0] = pieces[i][0];
                before[i][1] = pieces[i][1];
            }
            hand = computer_move(hand, other, &table, &pile);
            for (int i = 0; i < own; i++)
                if (!has(hand, before[i][0], before[i][1]))
                    printf(" | %d%d", before[i][0], before[i][1]);
            printf(" | %d %d\n", table_left_number(table), table_right_number(table));
            recorded++;
        }
        clear(hand);
        clear(other);
        clear(pile);
        clear(table);
    }
    return 0;
}
