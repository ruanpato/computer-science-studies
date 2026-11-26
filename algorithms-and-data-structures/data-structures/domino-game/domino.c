#include "piece_list.h"
#include <stdio.h>

#define PIECE_MAX 7

TppecaDomino * Pcmove(TppecaDomino * deck_pc, TppecaDomino * deck_player, TppecaDomino ** deck_table, TppecaDomino ** deck_back){

	TppecaDomino * p;

	int i;
	int bool1, bool2;

	TppecaDomino * unknown = add(deck_player, *deck_back);


	int * freq_order = frequencia(unknown);
	free(unknown);
	unknown = NULL;

	for(i = 0; i < PIECE_MAX; i++){

		for(p = deck_pc; p != NULL; p = p->right){


			bool1 = (int)p->NumeroDireita == freq_order[i] &&
				(*deck_table == NULL || p->NumeroEsquerda == NumeroEsquerda(*deck_table) || p->NumeroEsquerda == NumeroDireta(*deck_table));
			bool2 = (int)p->NumeroEsquerda == freq_order[i] &&
				(*deck_table == NULL || p->NumeroDireita == NumeroEsquerda(*deck_table) || p->NumeroDireita == NumeroDireta(*deck_table));

			if(bool1 || bool2){
				deck_pc = push_table(deck_pc, deck_table, p->NumeroDireita, p->NumeroEsquerda);
				return deck_pc;
			}
		}

		if(i == PIECE_MAX - 1 && *deck_back != NULL){
			deck_pc = selecionapeca(deck_pc, deck_back);

			unknown = add(deck_player, *deck_back);
			freq_order = frequencia(unknown);
			free(unknown);
			unknown = NULL;

			i = -1;
		}
	}

	return deck_pc;
}

int possibilidadedejogo(TppecaDomino * deck_a, TppecaDomino * deck_table, TppecaDomino * deck_back){
	TppecaDomino * p;

	for(p = deck_a; p != NULL; p = p->right){
		if(InGame(p, deck_table)) return 1;
	}

	return 0;
}
