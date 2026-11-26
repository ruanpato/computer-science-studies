#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <stdio_ext.h>

typedef struct _produto{
	int codigo;
	char nome[20];
	float preco;
} TpProduto;

typedef struct _nodo{
	TpProduto info;
	struct _nodo *next;
	struct _nodo *prev;
} TpNodo;

typedef struct _lista{
	int nItens;
	TpNodo *first;
	TpNodo *last;
} TpLista;

void _destroiLista(TpLista *lista);
void _display(TpLista *lista);
TpLista *_iniciaLista();
void _limpaTela();
void _pop(TpLista *lista);
void _push(TpLista *lista);
int _verificaCodigo(TpLista *lista, int cod);

int main(){
	int opt;
	TpLista *lista = _iniciaLista();

	do{
		printf("OPÇÕES DO MENU:\n(1) Para inserir um produto na lista.\n(2) Para excluir um elemento da lista.\n(3) Para listar todos elementos da lista.\n(0) Para finalizar o programa\n");
		scanf("%d", &opt);
		switch(opt){
			case 1:
				_push(lista);
			break;
			case 2:
				_pop(lista);
			break;
			case 3:
				_display(lista);
			break;
			case 0:
				_limpaTela();
				printf("Programa encerrado.\n");
				_destroiLista(lista);
				exit(0);
			break;
			default:
				_limpaTela();
				printf("\n\n\nOpção inválida\n\n");
		}
	}while(opt != 0);
	_destroiLista(lista);

	return 0;
}

void _display(TpLista *lista){
	TpNodo *aux;
	_limpaTela();
	if(lista->nItens == 0){
		printf("\nLista vazia.\n");
	}else{
		int i = 1;
		printf("PRODUTOS:\n-------------------------------------------------\n");
		for(aux = lista->first; aux != NULL; aux = aux->next){
			printf("Produto %d\nCódigo: %d\nNome: %s.\nPreço: R$ %.f.\n-------------------------------------------------\n", i, aux->info.codigo, aux->info.nome, aux->info.preco);
			i++;
		}printf("\n\n");
	}
}

TpLista *_iniciaLista(){
	TpLista * lista = (TpLista*) malloc(sizeof(TpLista));
	lista->first = NULL;
	lista->last = NULL;
	lista->nItens = 0;
	return lista;
}

void _limpaTela(){
	#ifdef WIN32
		system("cls");
	#endif
		system("clear");
}

void _pop(TpLista *lista){
	int cod;
	_limpaTela();
	TpNodo *auxRemove = (TpNodo*) malloc(sizeof(TpNodo));
	if(lista->nItens == 0){
		printf("Lista vazia!\n");
	}else{
		do{
			printf("Digite o código do produto que deseja remover da lista: \n");
			scanf("%d", &cod);
			if(_verificaCodigo(lista, cod) == 0){
				_limpaTela();
				printf("Código de produto não cadastrado.\n");
			}
		}while(_verificaCodigo(lista, cod) != 1);


		for(auxRemove = lista->first; auxRemove != NULL; auxRemove = auxRemove->next){
			if(auxRemove->info.codigo == cod){
				if(auxRemove->prev == NULL && auxRemove->next == NULL){//Remoção no caso de um único elemento na lista.
					lista->first = NULL;
					lista->last = NULL;
					lista->nItens--;
					free(auxRemove);
				}else if(auxRemove->prev == NULL){//Remoção do próximo elemento da lista.
					auxRemove->next->prev = NULL;
					lista->first = auxRemove->next;
					lista->nItens--;
					free(auxRemove);
				}else if(auxRemove->next == NULL){//Remoção do último elemento da lista.
					lista->last = auxRemove->prev;
					auxRemove->prev->next = NULL;
					lista->nItens--;
					free(auxRemove);
				}else{//Remoção de elemento no meio da lista.
					auxRemove->next->prev = auxRemove->prev;
					auxRemove->prev->next = auxRemove->next;
					lista->nItens--;
					free(auxRemove);
				}
			}
		}	
	}
}

void _push(TpLista *lista){
	int cod;
	TpNodo *novoNodo = (TpNodo*) malloc(sizeof(TpNodo));
	_limpaTela();
	do{
		printf("Digite o código do produto: \n");
		scanf("%d", &novoNodo->info.codigo);
		if(_verificaCodigo(lista, novoNodo->info.codigo) == 1){
			_limpaTela();
			printf("Já existe um produto com este código!\n");
		}
	}while( (_verificaCodigo(lista, novoNodo->info.codigo) != 0));
	printf("Digite o nome do produto:\n");
	getchar();
	fgets(novoNodo->info.nome, 20, stdin);
	novoNodo->info.nome[strlen(novoNodo->info.nome) -1 ] = '\0';
	printf("Digite o preço do produto:\n");
	scanf("%f", &novoNodo->info.preco);

	if(lista->nItens == 0){//Lista vazia
		novoNodo->prev = NULL;
		novoNodo->next = NULL;
		lista->first = novoNodo;
		lista->last = novoNodo;
		lista->nItens++;
	}else{
		novoNodo->prev = lista->last;
		lista->last->next = novoNodo;
		novoNodo->next = NULL;
		lista->last = novoNodo;
		lista->nItens++;
	}
}

int _verificaCodigo(TpLista *lista, int cod){
	TpNodo *aux;
	if(lista->nItens == 0){
		return 0;
	}else{
		for(aux = lista->first; aux != NULL; aux = aux->next){
			if(aux->info.codigo == cod)
				return 1;
		}
		return 0;
	}
}

void _destroiLista(TpLista *lista){
	TpNodo *auxRemove;
	
	for(auxRemove = lista->first; auxRemove != NULL; auxRemove = auxRemove->next){
		if(auxRemove->prev == NULL && auxRemove->next == NULL){//Remoção no caso de um único elemento na lista.
			lista->first = NULL;
			lista->last = NULL;
			lista->nItens--;
			free(auxRemove);
		}else if(auxRemove->prev == NULL){//Remoção do próximo elemento da lista.
			auxRemove->next->prev = NULL;
			lista->first = auxRemove->next;
			lista->nItens--;
			free(auxRemove);
		}else if(auxRemove->next == NULL){//Remoção do último elemento da lista.
			lista->last = auxRemove->prev;
			auxRemove->prev->next = NULL;
			lista->nItens--;
			free(auxRemove);
		}else{//Remoção de elemento no meio da lista.
			auxRemove->next->prev = auxRemove->prev;
			auxRemove->prev->next = auxRemove->next;
			lista->nItens--;
			free(auxRemove);
		}
	}	
	free(lista);
}