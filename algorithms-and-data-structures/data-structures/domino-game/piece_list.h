#ifndef PIECE_LIST_H
#define PIECE_LIST_H


#include <stdlib.h>
#include <string.h>
#include <time.h>

#define PIECE_MAX 7
#define INF 1123

typedef struct piece{
	int right_number;
	int left_number;
	struct piece *right;
	struct piece *left;
}piece_t;

piece_t * new_list();

void print_pieces(piece_t * deck);

piece_t * flip_piece(piece_t * piece);

int count_pieces(piece_t * list_a);

piece_t * add_left(piece_t * list_a, int right_number, int left_number);

piece_t * add_right(piece_t * list_a, int right_number, int left_number);

piece_t * new_set();

int table_left_number(piece_t * deck_table);

int table_right_number(piece_t * deck_table);

int playable(piece_t * piece, piece_t * table);

int playable_numbers(piece_t * table, piece_t * player, int right_number, int left_number);

int number_is_in(int * freq_rank, int number);

int * frequency(piece_t * list_a);

piece_t * erase(piece_t * list_a, int right_number, int left_number);

piece_t * draw_piece(piece_t * list_a, piece_t ** deck_back);

piece_t * push_table(piece_t * list_a, piece_t ** table, int right_value, int left_value);

piece_t * add(piece_t * list_a, piece_t * list_b);

#endif
