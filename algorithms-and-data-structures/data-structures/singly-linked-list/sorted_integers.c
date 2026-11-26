#include <stdio.h>
#include <stdlib.h>

typedef struct List {
	int Valor;
	struct List *Proximo;
} List;

List *Ini(){
	return NULL;
}

List *Insere(List *l, int Valor){
	List *Novo, *al = l;
	List *Ultimo = Ini();

	while(al != NULL && al->Valor < Valor){
		Ultimo = al;
		al = al->Proximo;
	}

	Novo = malloc(sizeof(List));
	Novo->Valor = Valor;

	if(Ultimo == NULL){
		Novo->Proximo = al;
		return Novo;
	}

	Novo->Proximo = Ultimo->Proximo;
	Ultimo->Proximo = Novo;

	return l;
}

List *Apaga(List *l, int Valor){
	List *al = l;
	List *Ultimo = Ini();

	if(l == NULL) return l;

	while(al != NULL && al->Valor != Valor){
		Ultimo = al;
		al = al->Proximo;
	}

	if(al != NULL){
		if(Ultimo == NULL){
			al = al->Proximo; free(l);
			return al;
		}
		Ultimo->Proximo = al->Proximo;
		free(al);
	}

	return l;
}


int main(){
	int n;
	List *al, *l = Ini();

	printf("Preencha a lista com inteiros (digite 0 para prosseguir): ");
	while(scanf("%d", &n), n){
		l = Insere(l, n);
	}

	printf("Apagar valores inseridos (digite 0 para prosseguir): ");
	while(scanf("%d", &n), n){
		l = Apaga(l, n);
	}

	printf("Valores ordenados\n");
	for(al = l; al != NULL; al = al->Proximo){
		printf("%s%d", al == l ? "" : " ",al->Valor);
	}
	printf("\n");

	return 0;
}
