#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdio_ext.h>
#define TAM 100

typedef struct _produto{
	int cod;
	char nome[TAM];
	float preco;
}tp_produto;

typedef struct nodo{
	tp_produto produto;
	struct nodo *next;
	struct nodo *prev;

}tp_nodo;

typedef struct lista{
	int nItens;
	tp_nodo *first;
	tp_nodo *last;

}tp_lista;

tp_lista *inicia(tp_lista *Lista){
	Lista->nItens = 0;	
	Lista->first = NULL;
	Lista->last = NULL;

	return Lista;
}

tp_lista *push(tp_lista *Lista){
	tp_nodo *novo;

	novo = (tp_nodo*)malloc(sizeof(tp_nodo));

	if(Lista->first == NULL && Lista->last == NULL){
		printf("Código: ");
		scanf("%i",&((novo->produto).cod));
		printf("Nome: ");
		scanf("%s",((novo->produto).nome));
		printf("Valor: ");
		scanf("%f",&(novo->produto).preco);

		novo->next=NULL;
		novo->prev=NULL;

		Lista->first=novo;
		Lista->last=novo;
		Lista->nItens++;
	}else{
		tp_nodo *novo, *aux;

		novo = (tp_nodo*)malloc(sizeof(tp_nodo));

		printf("Código: ");
		scanf("%i",&((novo->produto).cod));
		printf("Nome: ");
		scanf("%s",((novo->produto).nome));
		printf("Valor: ");
		scanf("%f",&(novo->produto).preco);

		for(aux=Lista->first;aux!=NULL;aux=aux->next){
			if(aux->next == NULL){
				aux->next=novo;
				novo->prev=aux;
				novo->next=NULL;

				Lista->last=novo;
				Lista->nItens++;
			}
		}
	}


	return Lista;
}

tp_lista *pop(tp_lista *Lista){
	tp_nodo *aux, *ult;
	int cod;

	ult=NULL;
	aux=Lista->first;

	if(Lista->nItens != 0){

		printf("Código do produto que será removido: ");
		scanf("%i",&cod);

		if((aux->produto).cod==cod){
			aux=aux->next;
			Lista->first=aux;
			Lista->nItens--;

			if(Lista->nItens==0){
				Lista->first=NULL;
				Lista->last=NULL;
			}
			return Lista;
		}

		for(aux=Lista->first;aux!=NULL;aux=aux->next){
			if((aux->produto).cod==cod && Lista->last!=aux){
				ult->next=aux->next;
				aux=aux->next;
				aux->prev=ult;
				Lista->nItens--;
				return Lista;
			}
			if((aux->produto).cod==cod && Lista->last==aux){
				ult->next=NULL;
				Lista->nItens--;
				Lista->last=ult;
				return Lista;
			}
			ult=aux;
		}
	}else{
		printf("Vazia");
	}

	return Lista;
}

void display(tp_lista *Lista){
	tp_nodo *aux;

	if(Lista->nItens != 0){
		for(aux=Lista->first;aux!=NULL;aux=aux->next){
			printf("Código : %i\n",(aux->produto).cod);
			printf("Nome : %s\n",(aux->produto).nome);
			printf("Preço : %0.2f\n\n",(aux->produto).preco);
		}
	}else{
		printf("Lista vazia\n\n");
	}

}

int main(){
	tp_lista *lista;
	int op=1;

	lista = (tp_lista*)malloc(sizeof(tp_lista));

	lista=inicia(lista);

	while(op>0 && op<5){
		printf("(1) Inserir um produto na lista\n");
		printf("(2) Excluir elemento da lista\n");
		printf("(3) Listar todos campos dos elementos da lista\n");
		printf("(0) Sair\n");
		scanf("%i",&op);

		switch (op){
			case 1:
				lista=push(lista);
			break;

			case 2:
				lista=pop(lista);
			break;

			case 3:
				display(lista);
			break;

			case 0:
				free(lista);
				return 0;
			break;

			default:
				printf("Opção inválida!!!\n");
				op=2;
			break;
		}
	}

	return 0;
}
