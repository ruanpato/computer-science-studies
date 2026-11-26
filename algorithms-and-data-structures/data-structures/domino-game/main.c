#include <stdio.h>
#include <stdlib.h>
#include "piece_list.h"
#include "domino.h"

int main(void){
	int i;
	int parteesquerda, partedireita;
	int vitoria;

	TppecaDomino * p;

	TppecaDomino * deck_player = NovaLista();
	TppecaDomino * deck_pc = NovaLista();
	TppecaDomino * deck_table = NovaLista();
	TppecaDomino * deck_back = NovaPecas();


	for(i = 0; i < 7; i++){
		deck_player = selecionapeca(deck_player, &deck_back);
		deck_pc = selecionapeca(deck_pc, &deck_back);
	}

	while(1){
		while(1){//Rodada do player
			system("clear");
			printf("Para jogar uma peça insira os seus dois números, para pescar insira -1 -1 e para pular a vez -2 -2.\n");
			printf("\nMesa\n");
			ImprimePecas(deck_table);
			printf("Seu deck\n");
			ImprimePecas(deck_player);
			printf("O computador tem %d peças\n", QntDominos(deck_pc));
			printf("Sua jogada: ");
			scanf("%d %d", &parteesquerda, &partedireita);

			if(parteesquerda == -1 || partedireita == -1){
				if(deck_back == NULL) break;

				deck_player = selecionapeca(deck_player, &deck_back);
				continue;
			}

			else if(parteesquerda == -2 || partedireita == -2){
				break;
			}

			if(!_InGame(deck_table, deck_player, partedireita, parteesquerda)){
				printf("Escolha uma peça válida ou pule sua vez!\n");
				continue;
			}

			deck_player = push_table(deck_player, &deck_table, partedireita, parteesquerda);
			break;
		}

		if(deck_player == NULL) break;//Verifica se jogador ganhou(ou seja se as pecas dele acabaram)


		//Movimento AI
		deck_pc = Pcmove(deck_pc, deck_player, &deck_table, &deck_back);


		if(deck_back != NULL) continue;

		for(p = deck_player; p != NULL; p = p->right){
			if(InGame(p, deck_table)) continue;
		}

		for(p = deck_pc; p != NULL; p = p->right){
			if(InGame(p, deck_table)) continue;
		}

		break;
	}

	if(deck_player == NULL) vitoria = 1;
	else if (deck_pc == NULL) vitoria = 0;
	else if (QntDominos(deck_player) < QntDominos(deck_pc)) vitoria = 1;
	else if (QntDominos(deck_player) > QntDominos(deck_pc)) vitoria = 0;
	else vitoria = -1;

	if(vitoria == 1) printf("Você ganhou!\n");
	else if(vitoria == 0) printf("Você perdeu.\n");
	else printf("Empate!\n");

	return 0;
}
