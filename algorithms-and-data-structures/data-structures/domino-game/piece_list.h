#ifndef LISTA_H
#define LISTA_H


#include <stdlib.h>
#include <string.h>
#include <time.h>

#define PIECE_MAX 7
#define INF 1123

typedef struct _pecaDomino{
	int NumeroDireita;
	int NumeroEsquerda;
	struct _pecaDomino *right;
	struct _pecaDomino *left;
}TppecaDomino;

TppecaDomino * NovaLista();

void ImprimePecas(TppecaDomino * deck);

TppecaDomino * TPeca(TppecaDomino * peca);

int QntDominos(TppecaDomino * list_a);

TppecaDomino * EsquerdaAdd(TppecaDomino * list_a, int NumeroDireita, int NumeroEsquerda);

TppecaDomino * DireitaAdd(TppecaDomino * list_a, int NumeroDireita, int NumeroEsquerda);

TppecaDomino * NovaPecas();

int NumeroEsquerda(TppecaDomino * deck_table);

int NumeroDireta(TppecaDomino * deck_table);

int InGame(TppecaDomino * piece, TppecaDomino * table);

int _InGame(TppecaDomino * table, TppecaDomino * player, int NumeroDireita, int NumeroEsquerda);

int number_is_in(int * freq_rank, int number);

int * frequencia(TppecaDomino * list_a);

TppecaDomino * apaga(TppecaDomino * list_a, int NumeroDireita, int NumeroEsquerda);

TppecaDomino * selecionapeca(TppecaDomino * list_a, TppecaDomino ** deck_back);

TppecaDomino * push_table(TppecaDomino * list_a, TppecaDomino ** table, int right_value, int left_value);

TppecaDomino * add(TppecaDomino * list_a, TppecaDomino * list_b);

#endif
