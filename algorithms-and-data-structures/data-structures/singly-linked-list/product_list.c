#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#define MAX 50

typedef struct produto{
	int codigo;
	char nome[MAX];
	float preco;

} tp_produto;

typedef struct nodo{
	tp_produto produto;
	struct nodo* prox;
} tp_nodo;

void display(tp_nodo* li);
tp_nodo* _cria();
tp_nodo* _pop(tp_nodo* li, int n, bool* verificador, int numElementos);
tp_nodo* _push(tp_nodo* li, tp_produto prod);
void registerProduct(tp_produto* produto);
int _sizList(tp_nodo* li);


int main(){
	bool verificador;
	int opc, codigo, numElementos;
	tp_nodo* li;
	li = NULL;
	tp_produto aux_produto;
	do{
		printf("\n\n\n|   OPÇÕES DO MENU:\n|   (1) Para inserir um produto na lista.|\n|   (2) Para excluir um elemento da lista.|\n|   (3) Para listar todos os campos dos elementos da lista.|\n|   (0) Para finalizar o programa.|\n-> ");		
		scanf("%d", &opc);
		switch(opc){
			case 1:{
				getchar();
				registerProduct(&aux_produto);
				li = _push(li, aux_produto);
				break;
			}case 2:{
				printf("\n|   Digite o codigo do produto que deseja remover|\n-> ");
				scanf("%d", &codigo);
				numElementos = _sizList(li);
				li = _pop(li, codigo, &verificador, numElementos);
				if(verificador){
					printf("\n\n\n|   Operação bem sucedida\n\n");
				}
				else{
					printf("\n\n\n|   Elemento não pertencente à lista\n\n");
				}
			break;
			}case 3:{
				display(li);
			break;
			}
			case 0:{
				printf("\n\n\n|   Saindo...|\n\n");
			break;
			}default:{
				printf("\n\n\n|   Opção inválida|\n\n");
			}
		}

	} while(opc != 0);
	return 0;
}

tp_nodo* _push(tp_nodo* li, tp_produto prod){
	tp_nodo* novoNode = (tp_nodo*) malloc(sizeof(tp_nodo));
	novoNode->produto = prod;
 	novoNode->prox = li;
}

void registerProduct(tp_produto* produto){
	printf("\n\n|   Digite o nome do produto|\n-> ");
	fgets(produto->nome, 50, stdin);
	produto->nome[strlen(produto->nome) - 1] = '\0';
	printf("|   Digite o preço do produto|\n-> ");
	scanf("%f", &produto->preco);
	printf("|   Digite o codigo do produto|\n-> ");
	scanf("%d", &produto->codigo);
}


void display(tp_nodo* li){
	tp_nodo* aux = li;
	if(li == NULL)
		printf("\n\n\n|   Lista Vazia|\n\n");
	else{
		printf("\n\n--------------------------------\n");
		for(aux; aux != NULL; aux = aux->prox){
			printf("|   Código: %d|\n", aux->produto.codigo);
			printf("|   Produto: %s|\n", aux->produto.nome);
			printf("|   Preço: R$ %.2f|\n", aux->produto.preco);
			printf("--------------------------------\n");
		}
	}
}

int _sizList(tp_nodo* li){
	int count;
	for(li; li != NULL; li = li->prox)
		count++;

	return count;
}

tp_nodo* _pop(tp_nodo* li, int n, bool* verificador, int numElementos){
	int count = 0;
	tp_nodo* aux = li, *aux_anterior, *t_aux;
	aux_anterior = NULL;
	for(aux; aux != NULL; aux = aux->prox){
		if(aux->produto.codigo == n && aux_anterior != NULL){
			aux_anterior->prox = aux->prox;
			free(aux);
			*verificador = true;
			return li;
		}else if(aux->produto.codigo == n && aux_anterior == NULL){
			li = aux->prox;
			free(aux);
			*verificador = true;
			return li;
		}
		else{
			count++;
			*verificador = false;
		}
		aux_anterior = aux;
	}
	return li;
}

tp_nodo* _cria(){
	tp_nodo* li = (tp_nodo*) malloc(sizeof(tp_nodo));
	li->prox = NULL;
	return li;

}