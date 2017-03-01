#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define PIECE_MAX 7
#define INF 1123
#define PIECE_LENGTH 11
#define PIECE_HEIGHT 4
#define PIECES_PER_LINE 4

typedef struct _pecaDomino{
	int NumeroDireita;
	int NumeroEsquerda;
	struct _pecaDomino *right;
	struct _pecaDomino *left;
}TppecaDomino;

TppecaDomino * NovaLista(){
	return NULL;
}

void ImprimePecas(TppecaDomino * deck){
	int i, piece_ind;
	int head_x, head_y;
	TppecaDomino * p;

	if(deck == NULL) return;

	char ** matrix = (char**)malloc(PIECE_HEIGHT * 10 * sizeof(char*));

	int number_order[6][2] = {
		{1, 1},
		{2, 3},
		{2, 1},
		{1, 3},
		{1, 2},
		{2, 2}
	};

	for(i = 0; i < PIECE_HEIGHT * 10; i++){
		matrix[i] = (char*)malloc(PIECE_LENGTH * PIECES_PER_LINE * sizeof(char) + sizeof(char));
		memset(matrix[i], ' ', PIECE_LENGTH * 4 * sizeof(char));
		matrix[i][PIECE_LENGTH * PIECES_PER_LINE] = '\0';
	}

	for(p = deck, piece_ind = 0; p != NULL; p = p->right, piece_ind++){
		head_x = piece_ind % PIECES_PER_LINE * PIECE_LENGTH;
		head_y = piece_ind / PIECES_PER_LINE * PIECE_HEIGHT;

		for(i = 0; i < PIECE_LENGTH; i++){
			matrix[head_y][head_x + i] = '-';
			matrix[head_y + PIECE_HEIGHT - 1][head_x + i] = '-';
		}

		for(i = 0; i < PIECE_HEIGHT; i++){
			matrix[head_y + i][head_x] = '|';
			matrix[head_y + i][head_x + PIECE_LENGTH -1] = '|';
		}

		for(i = 1; i < PIECE_HEIGHT - 1; i++){
			matrix[head_y + i][head_x + 5] = '|';
		}

		for(i = 0; i < p->NumeroEsquerda; i++){
			matrix[head_y + number_order[i][0]][head_x + number_order[i][1]] = 'o';
		}

		for(i = 0; i < p->NumeroDireita; i++){
			matrix[head_y + number_order[i][0]][head_x + number_order[i][1] + 5] = 'o';
		}
	}

	for(i = 0; i < piece_ind / PIECES_PER_LINE * PIECE_HEIGHT + PIECE_HEIGHT; i++){
		printf("%s\n", matrix[i]);
	}


	free(matrix);
}

TppecaDomino * TPeca(TppecaDomino * peca){
	int aux = peca->NumeroDireita;
	peca->NumeroDireita = peca->NumeroEsquerda;
	peca->NumeroEsquerda = aux;
	return peca;
}

int QntDominos(TppecaDomino * list_a){
	int i;
	TppecaDomino * q;
	if(list_a == NULL) return 0;

	for(i = 0, q = list_a; q != NULL; q = q->right){
		i++;
	}

	return i;
}

TppecaDomino * EsquerdaAdd(TppecaDomino * list_a, int NumeroDireita, int NumeroEsquerda){
	TppecaDomino * new_piece = (TppecaDomino*)malloc(sizeof(TppecaDomino));
	new_piece->NumeroDireita = NumeroDireita;
	new_piece->NumeroEsquerda =  NumeroEsquerda;

	if(list_a == NULL){
		new_piece->right = NULL;
		new_piece->left = NULL;
		return new_piece;
	}

	new_piece->right = list_a;
	list_a->left = new_piece;
	new_piece->left = NULL;

	return new_piece;
}

TppecaDomino * DireitaAdd(TppecaDomino * list_a, int NumeroDireita, int NumeroEsquerda){
	TppecaDomino * new_piece = (TppecaDomino*)malloc(sizeof(TppecaDomino));
	TppecaDomino * r;
	new_piece->NumeroDireita = NumeroDireita;
	new_piece->NumeroEsquerda = NumeroEsquerda;

	if(list_a == NULL){
		new_piece->right = NULL;
		new_piece->left = NULL;
		return new_piece;
	}

	for(r = list_a; r->right != NULL; r = r->right);

	r->right = new_piece;
	new_piece->left = r;
	new_piece->right = NULL;

	return list_a;
}

TppecaDomino * NovaPecas(){ //retorna uma lista com todas as peças do jogo
	int i, j;
	TppecaDomino * deck = NovaLista();

	for(i = 0; i <= 6; i++){
		for(j = 0; j <= i; j++){
			deck = EsquerdaAdd(deck, i, j);
		}
	}

	return deck;
}

int NumeroEsquerda(TppecaDomino * deck_table){
	if(deck_table == NULL) return -1;
	return deck_table->NumeroEsquerda;
}

int NumeroDireta(TppecaDomino * deck_table){
	TppecaDomino * p;
	if(deck_table == NULL) return -1;

	for(p = deck_table; p->right != NULL; p = p->right);

	return p->NumeroDireita;
}

int InGame(TppecaDomino * piece, TppecaDomino * table){
	// Verifica se é possível jogar: Retorna 0 se não for possível,
	// -1 para esquerda ou 1 para direita
	if(table == NULL) return 1;

	if(piece->NumeroEsquerda == NumeroDireta(table)) return 1;

	if(piece->NumeroDireita == NumeroDireta(table)){
		TPeca(piece);
		return 1;
	}

	if(piece->NumeroDireita == NumeroEsquerda(table)) return -1;
	if(piece->NumeroEsquerda == NumeroEsquerda(table)){
		TPeca(piece);
		return -1;
	}

	return 0;
}

int _InGame(TppecaDomino * table, TppecaDomino * player, int NumeroDireita, int NumeroEsquerda){
	//uma reutilização de InGame para poder usar a função apenas com
	//os números da peça

	TppecaDomino * p;

	for(p = player; p != NULL; p = p->right){
		if( (p->NumeroEsquerda == NumeroEsquerda && p->NumeroDireita == NumeroDireita) ||
				(p->NumeroEsquerda == NumeroDireita && p->NumeroDireita == NumeroEsquerda) ){
			return InGame(p, table);
		}
	}

	return 0;
}

int number_is_in(int * freq_rank, int number){
	int i;

	for(i = 0; i < PIECE_MAX; i++){
		if(number == freq_rank[i]) return 1;
	}
	return 0;
}

int * frequencia(TppecaDomino * list_a){
	TppecaDomino * p;
	int i, j;
	int minval, minind;

	int * freq = (int*)malloc(PIECE_MAX * sizeof(int));

	int * freq_rank = (int*)malloc(PIECE_MAX * sizeof(int));

	memset(freq, 0, PIECE_MAX * sizeof(int));
	memset(freq_rank, -1, PIECE_MAX * sizeof(int));

	if(list_a == NULL){
		for(i = 0; i < PIECE_MAX; i++){
			freq[i] = i;
		}
		return freq;
	}

	for(p = list_a; p != NULL; p = p->right){
		if(p->NumeroEsquerda == p->NumeroDireita){
			freq[p->NumeroEsquerda]++;
		}
		else{
			freq[p->NumeroEsquerda]++;
			freq[p->NumeroDireita]++;
		}
	}

	for(i = 0; i <= 6; i++){
		minval = INF;
		for(j = 0; j <= 6; j++){
			if(!number_is_in(freq_rank, j) && freq[j] < minval){
				minval = freq[j];
				minind = j;
			}
		}
		freq_rank[i] = minind;
	}

	return freq_rank;
}

TppecaDomino * apaga(TppecaDomino * list_a, int NumeroDireita, int NumeroEsquerda){
	TppecaDomino * piece = list_a;

	if(piece == NULL) return list_a;

	while(piece->right != NULL && (piece->NumeroDireita != NumeroDireita || piece->NumeroEsquerda != NumeroEsquerda)){
		piece = piece->right;
	}

	if(piece->right == NULL && piece->left == NULL){
		free(piece);
		return NULL;
	}

	if(piece->left == NULL){
		list_a = list_a->right;
		list_a->left = NULL;
		free(piece);
		return list_a;
	}

	if(piece->right == NULL){
		piece->left->right = NULL;
		free(piece);
		return list_a;
	}
	piece->left->right = piece->right;
	piece->right->left = piece->left;
	free(piece);
	return list_a;
}

TppecaDomino * selecionapeca(TppecaDomino * list_a, TppecaDomino ** deck_back){
	TppecaDomino * back = *deck_back;
	int size = QntDominos(*deck_back);
	int position, i;
	srand( (unsigned)time(NULL));

	if(size > 0) position = rand() % (size);
	else position = 0;

	if((*deck_back) == NULL){
		return list_a;
	}

	if((*deck_back)->left == NULL && (*deck_back)->right == NULL){
		list_a = EsquerdaAdd(list_a, (*deck_back)->NumeroDireita, (*deck_back)->NumeroEsquerda);
		*deck_back = apaga((*deck_back), (*deck_back)->NumeroDireita, (*deck_back)->NumeroEsquerda);
		return list_a;
	}

	for(i=1; i < (position + 1); i++){
		back = back->right;
	}

	list_a = EsquerdaAdd(list_a, back->NumeroDireita, back->NumeroEsquerda);
	*deck_back = apaga((*deck_back), back->NumeroDireita, back->NumeroEsquerda);
	return list_a;
}

TppecaDomino * push_table(TppecaDomino * list_a, TppecaDomino ** table, int right_value, int left_value){
	TppecaDomino * piece = list_a;

	if(list_a == NULL) return NULL;

	while(piece->right != NULL && (piece->NumeroDireita != right_value || piece->NumeroEsquerda != left_value)){
		piece = piece->right;
	}

	if(piece->NumeroDireita != right_value || piece->NumeroEsquerda != left_value){
		piece = list_a;
		while(piece->right != NULL && (piece->NumeroDireita != left_value || piece->NumeroEsquerda != right_value)){
			piece = piece->right;
		}
	}

	if(InGame(piece, (*table)) == 1){
		(*table) = DireitaAdd((*table), piece->NumeroDireita, piece->NumeroEsquerda);
		list_a = apaga(list_a, piece->NumeroDireita, piece->NumeroEsquerda);
		return list_a;
	}

	if(InGame(piece, (*table)) == -1){
		(*table) = EsquerdaAdd((*table), piece->NumeroDireita, piece->NumeroEsquerda);
		list_a = apaga(list_a, piece->NumeroDireita, piece->NumeroEsquerda);
		return list_a;
	}

	printf("\n\nIMPOSSÍVEL!\n\n");
	return list_a;
}

TppecaDomino * add(TppecaDomino * list_a, TppecaDomino * list_b){
	TppecaDomino * n = NovaLista();
	TppecaDomino * p;

	for(p = list_a; p != NULL; p = p->right){
		n = DireitaAdd(n, p->NumeroDireita, p->NumeroEsquerda);
	}

	for(p = list_b; p != NULL; p = p->right){
		n = DireitaAdd(n, p->NumeroDireita, p->NumeroEsquerda);
	}

	return n;
}
