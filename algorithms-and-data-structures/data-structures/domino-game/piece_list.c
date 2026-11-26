#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define PIECE_MAX 7
#define INF 1123
#define PIECE_LENGTH 11
#define PIECE_HEIGHT 4
#define PIECES_PER_LINE 4

typedef struct piece {
    int right_number;
    int left_number;
    struct piece *right;
    struct piece *left;
} piece_t;

piece_t *new_list() {
    return NULL;
}

void print_pieces(piece_t *deck) {
    int i, piece_ind;
    int head_x, head_y;
    piece_t *p;

    if (deck == NULL)
        return;

    char **matrix = (char **)malloc(PIECE_HEIGHT * 10 * sizeof(char *));

    int number_order[6][2] = {{1, 1}, {2, 3}, {2, 1}, {1, 3}, {1, 2}, {2, 2}};

    for (i = 0; i < PIECE_HEIGHT * 10; i++) {
        matrix[i] = (char *)malloc(PIECE_LENGTH * PIECES_PER_LINE * sizeof(char) + sizeof(char));
        memset(matrix[i], ' ', PIECE_LENGTH * 4 * sizeof(char));
        matrix[i][PIECE_LENGTH * PIECES_PER_LINE] = '\0';
    }

    for (p = deck, piece_ind = 0; p != NULL; p = p->right, piece_ind++) {
        head_x = piece_ind % PIECES_PER_LINE * PIECE_LENGTH;
        head_y = piece_ind / PIECES_PER_LINE * PIECE_HEIGHT;

        for (i = 0; i < PIECE_LENGTH; i++) {
            matrix[head_y][head_x + i] = '-';
            matrix[head_y + PIECE_HEIGHT - 1][head_x + i] = '-';
        }

        for (i = 0; i < PIECE_HEIGHT; i++) {
            matrix[head_y + i][head_x] = '|';
            matrix[head_y + i][head_x + PIECE_LENGTH - 1] = '|';
        }

        for (i = 1; i < PIECE_HEIGHT - 1; i++) {
            matrix[head_y + i][head_x + 5] = '|';
        }

        for (i = 0; i < p->left_number; i++) {
            matrix[head_y + number_order[i][0]][head_x + number_order[i][1]] = 'o';
        }

        for (i = 0; i < p->right_number; i++) {
            matrix[head_y + number_order[i][0]][head_x + number_order[i][1] + 5] = 'o';
        }
    }

    for (i = 0; i < piece_ind / PIECES_PER_LINE * PIECE_HEIGHT + PIECE_HEIGHT; i++) {
        printf("%s\n", matrix[i]);
    }

    for (i = 0; i < PIECE_HEIGHT * 10; i++) {
        free(matrix[i]);
    }
    free(matrix);
}

piece_t *flip_piece(piece_t *piece) {
    int aux = piece->right_number;
    piece->right_number = piece->left_number;
    piece->left_number = aux;
    return piece;
}

int count_pieces(piece_t *list_a) {
    int i;
    piece_t *q;
    if (list_a == NULL)
        return 0;

    for (i = 0, q = list_a; q != NULL; q = q->right) {
        i++;
    }

    return i;
}

piece_t *add_left(piece_t *list_a, int right_number, int left_number) {
    piece_t *new_piece = (piece_t *)malloc(sizeof(piece_t));
    new_piece->right_number = right_number;
    new_piece->left_number = left_number;

    if (list_a == NULL) {
        new_piece->right = NULL;
        new_piece->left = NULL;
        return new_piece;
    }

    new_piece->right = list_a;
    list_a->left = new_piece;
    new_piece->left = NULL;

    return new_piece;
}

piece_t *add_right(piece_t *list_a, int right_number, int left_number) {
    piece_t *new_piece = (piece_t *)malloc(sizeof(piece_t));
    piece_t *r;
    new_piece->right_number = right_number;
    new_piece->left_number = left_number;

    if (list_a == NULL) {
        new_piece->right = NULL;
        new_piece->left = NULL;
        return new_piece;
    }

    for (r = list_a; r->right != NULL; r = r->right)
        ;

    r->right = new_piece;
    new_piece->left = r;
    new_piece->right = NULL;

    return list_a;
}

piece_t *new_set() { // returns a list with every piece of the game
    int i, j;
    piece_t *deck = new_list();

    for (i = 0; i <= 6; i++) {
        for (j = 0; j <= i; j++) {
            deck = add_left(deck, i, j);
        }
    }

    return deck;
}

int table_left_number(piece_t *deck_table) {
    if (deck_table == NULL)
        return -1;
    return deck_table->left_number;
}

int table_right_number(piece_t *deck_table) {
    piece_t *p;
    if (deck_table == NULL)
        return -1;

    for (p = deck_table; p->right != NULL; p = p->right)
        ;

    return p->right_number;
}

int playable(piece_t *piece, piece_t *table) {
    // Checks whether the piece can be played: returns 0 if it cannot,
    // -1 for the left end or 1 for the right end
    if (table == NULL)
        return 1;

    if (piece->left_number == table_right_number(table))
        return 1;

    if (piece->right_number == table_right_number(table)) {
        flip_piece(piece);
        return 1;
    }

    if (piece->right_number == table_left_number(table))
        return -1;
    if (piece->left_number == table_left_number(table)) {
        flip_piece(piece);
        return -1;
    }

    return 0;
}

int playable_numbers(piece_t *table, piece_t *player, int right_number, int left_number) {
    // a reuse of playable, to call it with only
    // the numbers of the piece

    piece_t *p;

    for (p = player; p != NULL; p = p->right) {
        if ((p->left_number == left_number && p->right_number == right_number) ||
            (p->left_number == right_number && p->right_number == left_number)) {
            return playable(p, table);
        }
    }

    return 0;
}

int number_is_in(int *freq_rank, int number) {
    int i;

    for (i = 0; i < PIECE_MAX; i++) {
        if (number == freq_rank[i])
            return 1;
    }
    return 0;
}

int *frequency(piece_t *list_a) {
    piece_t *p;
    int i, j;
    int minval, minind;

    int *freq = (int *)malloc(PIECE_MAX * sizeof(int));

    int *freq_rank = (int *)malloc(PIECE_MAX * sizeof(int));

    memset(freq, 0, PIECE_MAX * sizeof(int));
    memset(freq_rank, -1, PIECE_MAX * sizeof(int));

    if (list_a == NULL) {
        for (i = 0; i < PIECE_MAX; i++) {
            freq[i] = i;
        }
        free(freq_rank);
        return freq;
    }

    for (p = list_a; p != NULL; p = p->right) {
        if (p->left_number == p->right_number) {
            freq[p->left_number]++;
        } else {
            freq[p->left_number]++;
            freq[p->right_number]++;
        }
    }

    for (i = 0; i <= 6; i++) {
        minval = INF;
        for (j = 0; j <= 6; j++) {
            if (!number_is_in(freq_rank, j) && freq[j] < minval) {
                minval = freq[j];
                minind = j;
            }
        }
        freq_rank[i] = minind;
    }

    free(freq);
    return freq_rank;
}

piece_t *erase(piece_t *list_a, int right_number, int left_number) {
    piece_t *piece = list_a;

    if (piece == NULL)
        return list_a;

    while (piece->right != NULL &&
           (piece->right_number != right_number || piece->left_number != left_number)) {
        piece = piece->right;
    }

    if (piece->right == NULL && piece->left == NULL) {
        free(piece);
        return NULL;
    }

    if (piece->left == NULL) {
        list_a = list_a->right;
        list_a->left = NULL;
        free(piece);
        return list_a;
    }

    if (piece->right == NULL) {
        piece->left->right = NULL;
        free(piece);
        return list_a;
    }
    piece->left->right = piece->right;
    piece->right->left = piece->left;
    free(piece);
    return list_a;
}

piece_t *draw_piece(piece_t *list_a, piece_t **deck_back) {
    piece_t *back = *deck_back;
    int size = count_pieces(*deck_back);
    int position, i;
    srand((unsigned)time(NULL));

    if (size > 0)
        position = rand() % (size);
    else
        position = 0;

    if ((*deck_back) == NULL) {
        return list_a;
    }

    if ((*deck_back)->left == NULL && (*deck_back)->right == NULL) {
        list_a = add_left(list_a, (*deck_back)->right_number, (*deck_back)->left_number);
        *deck_back = erase((*deck_back), (*deck_back)->right_number, (*deck_back)->left_number);
        return list_a;
    }

    for (i = 1; i < (position + 1); i++) {
        back = back->right;
    }

    list_a = add_left(list_a, back->right_number, back->left_number);
    *deck_back = erase((*deck_back), back->right_number, back->left_number);
    return list_a;
}

piece_t *push_table(piece_t *list_a, piece_t **table, int right_value, int left_value) {
    piece_t *piece = list_a;

    if (list_a == NULL)
        return NULL;

    while (piece->right != NULL && (piece->right_number != right_value || piece->left_number != left_value)) {
        piece = piece->right;
    }

    if (piece->right_number != right_value || piece->left_number != left_value) {
        piece = list_a;
        while (piece->right != NULL &&
               (piece->right_number != left_value || piece->left_number != right_value)) {
            piece = piece->right;
        }
    }

    if (playable(piece, (*table)) == 1) {
        (*table) = add_right((*table), piece->right_number, piece->left_number);
        list_a = erase(list_a, piece->right_number, piece->left_number);
        return list_a;
    }

    if (playable(piece, (*table)) == -1) {
        (*table) = add_left((*table), piece->right_number, piece->left_number);
        list_a = erase(list_a, piece->right_number, piece->left_number);
        return list_a;
    }

    printf("\n\nIMPOSSIBLE!\n\n");
    return list_a;
}

piece_t *add(piece_t *list_a, piece_t *list_b) {
    piece_t *n = new_list();
    piece_t *p;

    for (p = list_a; p != NULL; p = p->right) {
        n = add_right(n, p->right_number, p->left_number);
    }

    for (p = list_b; p != NULL; p = p->right) {
        n = add_right(n, p->right_number, p->left_number);
    }

    return n;
}
