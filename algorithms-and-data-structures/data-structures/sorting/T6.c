#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef struct _produto{
	int codigo;
	char nome[200];
	float preco;
}TpProduto;

typedef struct _nodo{
	TpProduto info;
	struct _nodo *prev;
	struct _nodo *next;
}TpNodo;

typedef struct _lista{
	int nItens;
	TpNodo *first;
	TpNodo *last;
}TpLista;

void _binarySearch(TpNodo *left, TpNodo *right, int listLen, int opti, int codigo, int preco);
TpLista *_criaLista();
void _destroiLista(TpLista *lista);
void _display(TpLista *lista, int display);
int _insertionSort(TpLista *lista);
void _limpaTela();
int _pop(TpLista *lista, int flag);
int _push(TpLista *lista);
void _preencheLista(TpLista *lista);
int _selectionSort(TpLista *lista);
int indice = 1;

int main(){
	TpLista *lista = _criaLista();
	int opt, ord = 0, opti, codigo, preco;

	_limpaTela();
	do{
		printf("OPÇÕES DO MENU:\n(1) Para inserir um produto na lista.\n(2) Para excluir um elemento da lista.\n");
		printf("(3) Para listar todos os campos dos elementos da lista.\n(4) Para elementos na lista (randomicamente).\n(5) Ordenar via Insertion Sort.\n(6) Ordenar via Selection Sort.\n");
		printf("(7) Ordenar via Quick Sort.(Não implementado)\n(8) Ordenar via Merge Sort.(Não implementado)\n%s", ord == 1 ? "(9) Para buscar um elemento e exibir seus dados com busca binária.\n(11) Apagar todos elementos da lista." : "(11) Apagar todos elementos da lista.");
		printf("\n(0) Para finalizar o programa.\n-> ");
		scanf("%d", &opt);
		switch(opt){
			case 1:
				ord = _push(lista);
			break;
			case 2:
				ord = _pop(lista, 1);
			break;
			case 3:
				_display(lista, 1);
			break;
			case 4:
				_preencheLista(lista);
			break;
			case 5:
				ord = _insertionSort(lista);
			break;
			case 6:
				ord = _selectionSort(lista);
			break;
			case 7:
				//_quickSort(lista);
					_limpaTela();
					printf("Opção inválida\n");
			break;
			case 8:
				//_mergeSort(lista);
					_limpaTela();
					printf("Opção inválida\n");
			break;
			case 9:
				if(ord == 1){
					_limpaTela();
					printf("Deseja busca por código 0 ou por preço 1\n-> ");
					scanf("%d", &opti);
					if(opti == 0){
						printf("Digite o código\n-> ");
						scanf("%d", &codigo);
						_binarySearch(lista->first, lista->last, lista->nItens, opti, codigo, preco);
					}else if(opti == 1){
						printf("Deseja busca por código 0 ou por preço 1\n");
						scanf("%d", &preco);
						_binarySearch(lista->first, lista->last, lista->nItens, opti, codigo, preco);
					}else{
						_limpaTela();
						printf("Opção inválida\n");
					}
				}else{
					_limpaTela();
					printf("Opção inválida\n");
				}
			break;
			case 10:
					//_bubbleSort(lista);
					_limpaTela();
					printf("Opção inválida\n");
			break;
			case 11:
				ord = _pop(lista, 0);
			break;
			case 0:
				_limpaTela();
				printf("Programa encerrado.\n");
				_destroiLista(lista);
				exit(0);
			break;
			default:
				_limpaTela();
				printf("Opção inválida!\n");
		}
	}while(opt != 0);
	_destroiLista(lista);

	return 0;
}

void _binarySearch(TpNodo *left, TpNodo *right, int listLen, int opti, int codigo, int preco){
	int i;
	TpNodo *getmid;
	//Essa parte faz com que a busca binária seja possível em lista dupla da maneira que a mesma foi implementada, porém é mais eficiente em vetor usando "indices"
	for(i = 0, getmid = left; i < (int)(listLen/2); i++){
		getmid = getmid->next;
	}
	if(opti == 0){
		if(getmid->info.codigo == codigo){
			printf("Produto encontrado:\nNome: %s\nPreço: %.f\nCódigo: %d\n", getmid->info.nome, getmid->info.preco, getmid->info.codigo);
		}else if(getmid->info.codigo > codigo){
			_binarySearch(left, getmid, (int)(listLen/2), opti, codigo, preco);
		}else if(getmid->info.codigo < codigo){
			_binarySearch(getmid, right, (int)(listLen/2), opti, codigo, preco);
		}else{
			_limpaTela();
			printf("Produto não pode estar na lista.\n");
		}
	}else if(opti == 1){
		if(getmid->info.preco == preco){
			printf("Produto encontrado:\nNome: %s\nPreço: %.f\nCódigo: %d\n", getmid->info.nome, getmid->info.preco, getmid->info.codigo);
		}else if(getmid->info.preco > preco){
			_binarySearch(left, getmid, (int)(listLen/2), opti, codigo, preco);
		}else if(getmid->info.preco < preco){
			_binarySearch(getmid, right, (int)(listLen/2), opti, codigo, preco);
		}else{
			_limpaTela();
			printf("Produto não pode estar na lista.\n");
		}
	}else{
		printf("Opção inválida.\n");
	}
}

TpLista *_criaLista(){
	TpLista *auxCria = (TpLista*) malloc(sizeof(TpLista));
	auxCria->first = NULL;
	auxCria->last = NULL;
	auxCria->nItens = 0;
	return auxCria;
}

void _display(TpLista *lista, int display){
	TpNodo *nodo;
	int opt;
	_limpaTela();
	if(lista->nItens == 0){
		printf("Lista vazia!\n");
	}else{
		if(display == 1){
			printf("Digite 0 para imprimir do inicio ao fim ou 1 para imprimir do fim para o inicio.\n-> ");
			scanf("%d", &opt);
			if(opt == 0){
				printf("Produtos: \n---------------------------------------------------\n");
				for(nodo = lista->first; nodo != NULL; nodo = nodo->next){
					printf("Código: %d\nNome: %s\nPreço: R$ %.2f\n---------------------------------------------------\n", nodo->info.codigo, nodo->info.nome, nodo->info.preco);
				}
			}else if(opt == 1){
				printf("Produtos: \n---------------------------------------------------\n");
				for(nodo = lista->last; nodo != NULL; nodo = nodo->prev){
					printf("Código: %d\nNome: %s\nPreço: R$ %.2f\n---------------------------------------------------\n", nodo->info.codigo, nodo->info.nome, nodo->info.preco);
				}
			}else{
				printf("Opção inválida\n");
			}
		}else{
				printf("Produtos: \n---------------------------------------------------\n");
				for(nodo = lista->first; nodo != NULL; nodo = nodo->next){
					printf("Código: %d\nNome: %s\nPreço: R$ %.2f\n---------------------------------------------------\n", nodo->info.codigo, nodo->info.nome, nodo->info.preco);
				}
		}

			
	}
}

void _destroiLista(TpLista *lista){
	TpNodo *auxRemove, *auxRemoveNext;
	for(auxRemove = lista->first; auxRemove != NULL; auxRemove = auxRemoveNext){
		auxRemoveNext = auxRemove->next;
		if(auxRemove->prev == NULL && auxRemove->next == NULL){
			lista->first = NULL;
			lista->last = NULL;
			lista->nItens--;
			free(auxRemove);
		}else if(auxRemove->prev == NULL){
			lista->first = auxRemove->next;
			lista->first->prev = NULL;
			lista->nItens--;
			free(auxRemove);
		}else if(auxRemove->next == NULL){
			lista->last = auxRemove->prev;
			lista->last->next = NULL;
			lista->nItens--;
			free(auxRemove);
		}else{
			auxRemove->prev->next = auxRemove->next;
			auxRemove->next->prev = auxRemove->prev;
			lista->nItens--;
			free(auxRemove);
		}
	}
	free(lista);
}

int _insertionSort(TpLista *lista){	
	TpNodo *I , *J, *auxTroca, *auxAnterior;
	int opt;
	_limpaTela();
	if(lista->nItens >= 2){
		printf("Para ordenar por código digite 0 para ordenar pelo preço 1.\n-> ");
		scanf("%d", &opt);
		if(opt == 0){
			for(I = lista->first->next; I != NULL; I = I->next){
				for(J = I; J != NULL; J = auxAnterior){//verifica se não é o primeiro elemento e se o atual é menor que o anterior
					auxAnterior = J->prev;
					if (J->prev != NULL && J->info.codigo < J->prev->info.codigo){
						auxTroca = J->prev;
						if(auxTroca->prev == NULL && J->next == NULL){
							auxTroca->next = J->next;
							J->next = auxTroca;
							J->prev = auxTroca->prev;
							J->next->prev = J;

							lista->first = J;
							lista->last = J->next;
						}else if(auxTroca->prev == NULL){
							auxTroca->next = J->next;
							J->next = auxTroca;
							
							auxTroca->next->prev = auxTroca;
							
							J->prev = auxTroca->prev;
							J->next->prev = J;

							lista->first = J;
						}else if(J->next == NULL){
							auxTroca->next = J->next;
							auxTroca->prev->next = J;

							J->next = auxTroca;
							
							J->prev = auxTroca->prev;
							J->next->prev = J;

							lista->last = J->next;
						}else{
							auxTroca->next = J->next;
							J->next = auxTroca;

							auxTroca->prev->next = J;
							auxTroca->next->prev = auxTroca;

							J->prev = auxTroca->prev;
							J->next->prev = J;                                                          
						}	
					}
				}
			}
			_limpaTela();
			printf("Ordenado por código via Insertion Sort.\n");
			return 1;
		}else if(opt == 1){
			for(I = lista->first->next; I != NULL; I = I->next){
				for(J = I; J != NULL; J = auxAnterior){//verifica se não é o primeiro elemento e se o atual é menor que o anterior
					auxAnterior = J->prev;
					if (J->prev != NULL && J->info.preco < J->prev->info.preco){
						auxTroca = J->prev;
						if(auxTroca->prev == NULL && J->next == NULL){
							auxTroca->next = J->next;
							J->next = auxTroca;
							J->prev = auxTroca->prev;
							J->next->prev = J;

							lista->first = J;
							lista->last = J->next;
						}else if(auxTroca->prev == NULL){
							auxTroca->next = J->next;
							J->next = auxTroca;
							
							auxTroca->next->prev = auxTroca;
							
							J->prev = auxTroca->prev;
							J->next->prev = J;

							lista->first = J;
						}else if(J->next == NULL){
							auxTroca->next = J->next;
							auxTroca->prev->next = J;

							J->next = auxTroca;
							
							J->prev = auxTroca->prev;
							J->next->prev = J;

							lista->last = J->next;
						}else{
							auxTroca->next = J->next;
							J->next = auxTroca;

							auxTroca->prev->next = J;
							auxTroca->next->prev = auxTroca;

							J->prev = auxTroca->prev;
							J->next->prev = J;                                                          
						}	
					}
				}
			}
			_limpaTela();
			printf("Ordenado por preço via Insertion Sort.\n");
			return 1;
		}else{
			_limpaTela();
			printf("Opção inválida.\n");
		}
		if(opt == 1 || opt == 0){	
			free(I);
			free(J);
			free(auxTroca);
			free(auxAnterior);
		}
	}else{
		_limpaTela();
		printf("Não há elementos o suficiente para ordenar.\n");
	}
	return 0;
}

void _limpaTela(){
	#ifdef win32
		system("cls");
	#elif linux
		system("clear");
	#endif
}

int _pop(TpLista *lista, int flag){
	TpNodo *auxRemove, *auxRemoveNext;
	int codigo;
	if(lista->nItens == 0 ){
		_limpaTela();
		printf("Lista vazia!\n");
	}else{
		if(flag == 1){
			printf("Digite o código do produto a ser removido: \n-> ");
			scanf("%d", &codigo);
			for(auxRemove = lista->first; auxRemove != NULL; auxRemove = auxRemove->next){
				if(auxRemove->info.codigo == codigo){
					if(auxRemove->prev == NULL && auxRemove->next == NULL){
						lista->first = NULL;
						lista->last = NULL;
						lista->nItens--;
						free(auxRemove);
					}else if(auxRemove->prev == NULL){
						lista->first = auxRemove->next;
						lista->first->prev = NULL;
						lista->nItens--;
						free(auxRemove);
					}else if(auxRemove->next == NULL){
						lista->last = auxRemove->prev;
						lista->last->next = NULL;
						lista->nItens--;
						free(auxRemove);
					}else{
						auxRemove->prev->next = auxRemove->next;
						auxRemove->next->prev = auxRemove->prev;
						lista->nItens--;
						free(auxRemove);
					}
				}
			}
			_limpaTela();
			printf("Elemento da lista removido com sucesso.\n");
		}else{
			for(auxRemove = lista->first; auxRemove != NULL; auxRemove = auxRemoveNext){
				auxRemoveNext = auxRemove->next;
				if(auxRemove->prev == NULL && auxRemove->next == NULL){
					lista->first = NULL;
					lista->last = NULL;
					lista->nItens--;
					free(auxRemove);
				}else if(auxRemove->prev == NULL){
					lista->first = auxRemove->next;
					lista->first->prev = NULL;
					lista->nItens--;
					free(auxRemove);
				}else if(auxRemove->next == NULL){
					lista->last = auxRemove->prev;
					lista->last->next = NULL;
					lista->nItens--;
					free(auxRemove);
				}else{
					auxRemove->prev->next = auxRemove->next;
					auxRemove->next->prev = auxRemove->prev;
					lista->nItens--;
					free(auxRemove);
				}
			}
			_limpaTela();
			printf("Todos elementos da lista foram apagados.\n");
		}
	}
	return 0;
}

int _push(TpLista *lista){
	TpNodo *aux = (TpNodo*) malloc(sizeof(TpNodo));
	_limpaTela();
	printf("Digite o código do produto: \n-> ");
	scanf("%d", &aux->info.codigo);
	printf("Digite o nome do produto: \n-> ");
	getchar();
	fgets(aux->info.nome, 20, stdin);
	aux->info.nome[strlen(aux->info.nome) - 1] = '\0';
	printf("Digite o preço do produto: \n-> ");
	scanf("%f", &aux->info.preco);

	if(lista->nItens == 0){//Lista vazia
		aux->prev = NULL;
		aux->next = NULL;
		lista->first = aux;
		lista->last = aux;
		lista->nItens++;
	}else{//Insere em sequência
		lista->last->next = aux;
		aux->prev = lista->last;
		aux->next = NULL;
		lista->last = aux;
		lista->nItens++;
	}
	return 0;
}

void _preencheLista(TpLista *lista){
	int i, siz;
	char aux[112];
	srand(time(NULL));
	_limpaTela();
	printf("Digite a quantidade de números pra gerar aleatóriamente(caso queira 100 digite um valor <= 0)\n-> ");
	scanf("%d", &siz);
	if(siz <= 0)
		siz = 100;
	for(i = 0; i < siz; i++){
		TpNodo *nodo = (TpNodo*) malloc(sizeof(TpNodo));
		nodo->info.codigo = rand() % 1000;
		sprintf(aux, "%d", indice);
		strcpy(nodo->info.nome, "Nº");
		strcat(nodo->info.nome, aux);
		strcat(nodo->info.nome, " gerado \"aleatoriamente\".");
		nodo->info.preco = ((float)(rand() % (1000) - (rand() % 1000)/rand()%100)*100.3)/100.5;
		if(lista->nItens == 0){//Lista vazia
			nodo->prev = NULL;
			nodo->next = NULL;
			lista->first = nodo;
			lista->last = nodo;
			lista->nItens++;
		}else{//Insere em sequência
			lista->last->next = nodo;
			nodo->prev = lista->last;
			nodo->next = NULL;
			lista->last = nodo;
			lista->nItens++;
		}
		indice++;
	}
}

int _selectionSort(TpLista *lista){
	TpNodo *auxTroca, *J, *I, *menor, *Inext;
	int opt;
	if(lista->nItens >= 2){
		_limpaTela();
		printf("Para ordenar por código digite 0 para ordenar pelo preço 1\n-> ");
		scanf("%d", &opt);
		if(opt == 0){
			for(I = lista->first; I != NULL; I = Inext){
				menor = I;
				for(J = I->next; J != NULL; J = J->next){
					if(menor->info.codigo > J->info.codigo)
						menor = J;
				}
				Inext = I->next;
				if(menor != I){
					if(I->prev == NULL && menor->next == NULL){
						menor->next = I->next;
						menor->next->prev = menor;
							
						I->prev = menor->prev;

						menor->prev = NULL;

						I->prev->next = I;
						I->next = NULL;

						lista->first = menor;
						lista->last = I;
					}else if(menor->next == NULL){
						I->prev->next = menor;
						menor->next = I->next;

						menor->next->prev = menor;
						I->next = NULL;

						menor->prev->next = I;
						auxTroca = I->prev;

						I->prev = menor->prev;
						menor->prev = auxTroca;

						lista->last = I;
					}else if(I->prev == NULL){
						I->prev = menor->prev;
						I->prev->next = I;

						menor->prev = NULL;

						auxTroca = menor->next;

						menor->next = I->next;
						menor->next->prev = menor;

						I->next = auxTroca;
						I->next->prev = I;

						lista->first = menor;  
					}else{
						 auxTroca = I->prev;

						 I->prev = menor->prev;
						 I->prev->next = I;

						 menor->prev = auxTroca;
						 menor->prev->next = menor;

						 auxTroca = menor->next;

						 menor->next = I->next;
						 menor->next->prev = menor;

						 I->next = auxTroca;
						 I->next->prev = I;
					}

				}
			}
			_limpaTela();
			printf("Ordenado por código via Selection Sort\n");
			return 1;
		}else if(opt == 1){
			for(I = lista->first; I != NULL; I = Inext){
				menor = I;
				for(J = I->next; J != NULL; J = J->next){
					if(menor->info.preco > J->info.preco)
						menor = J;
				}
				Inext = I->next;
				if(menor != I){
					if(I->prev == NULL && menor->next == NULL){
						menor->next = I->next;
						menor->next->prev = menor;
							
						I->prev = menor->prev;

						menor->prev = NULL;

						I->prev->next = I;
						I->next = NULL;

						lista->first = menor;
						lista->last = I;
					}else if(menor->next == NULL){
						I->prev->next = menor;
						menor->next = I->next;

						menor->next->prev = menor;
						I->next = NULL;

						menor->prev->next = I;
						auxTroca = I->prev;

						I->prev = menor->prev;
						menor->prev = auxTroca;

						lista->last = I;
					}else if(I->prev == NULL){
						I->prev = menor->prev;
						I->prev->next = I;

						menor->prev = NULL;

						auxTroca = menor->next;

						menor->next = I->next;
						menor->next->prev = menor;

						I->next = auxTroca;
						I->next->prev = I;

						lista->first = menor;  
					}else{
						 auxTroca = I->prev;

						 I->prev = menor->prev;
						 I->prev->next = I;

						 menor->prev = auxTroca;
						 menor->prev->next = menor;

						 auxTroca = menor->next;

						 menor->next = I->next;
						 menor->next->prev = menor;

						 I->next = auxTroca;
						 I->next->prev = I;
					}
				}
			}
			_limpaTela();
			printf("Ordenado por código via Selection Sort\n");
			return 1;
		}else{
			_limpaTela();
			printf("Opção inválida\n");
		}
		if(opt == 1 || opt == 0){	
			free(I);
			free(J);
			free(menor);
			free(Inext);
			free(auxTroca);
		}
	}else{
		_limpaTela();
		printf("Não há elementos o suficiente para ordenar\n");
	}
	return 0;
}