#ifndef DOMINO_H
#define DOMINO_H

#include "piece_list.h"

piece_t *computer_move(piece_t *deck_pc, piece_t *deck_player, piece_t **_deck_table, piece_t **_deck_back);

int can_play(piece_t *deck_a, piece_t *deck_table, piece_t *deck_back);

#endif
