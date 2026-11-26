#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

//<#### Appearence defines ####>//
#define CB_DEF "\x1b[49m"    //Default background color
#define CB_BLA "\x1b[40m"    //Black background color
#define CB_RED "\x1b[41m"    //Red background color
#define CB_GRE "\x1b[42m"    //Green background color
#define CB_YEL "\x1b[43m"    //Yellow background color
#define CB_BLU "\x1b[44m"    //Blue background color
#define CB_MAG "\x1b[45m"    //Magenta background color
#define CB_CYA "\x1b[46m"    //Cyan background color
#define CB_WHI "\x1b[47m"    //White background color
#define CB_lGRY "\x1b[100m"  //Light Grey background color
#define CB_lRED "\x1b[101m"  //Light Red background color
#define CB_lGRE "\x1b[102m"  //Light Green background color
#define CB_lYEL "\x1b[103m"  //Light Yellow background color
#define CB_lBLU "\x1b[104m"  //Light Blue background color
#define CB_lMAG "\x1b[105m"  //Light Magenta background color
#define CB_lCYA "\x1b[106m"  //Light Cyan background color
#define CB_lWHI "\x1b[107m"  //Light White background color
#define C_BOLDon "\x1b[1m"   //Bold font on
#define C_BOLDoff "\x1b[21m" //Bold font off
#define C_DEF "\x1b[0m"      //Default font color
#define C_BLA "\x1b[30m"     //Black font color
#define C_RED "\x1b[31m"     //Red font color
#define C_GRE "\x1b[32m"     //Green font color
#define C_YEL "\x1b[33m"     //Yellow font color
#define C_BLU "\x1b[34m"     //Blue font color
#define C_MAG "\x1b[35m"     //Magenta font color
#define C_CYA "\x1b[36m"     //Cyan font color
#define C_WHI "\x1b[37m"     //White font color
#define C_lGRY "\x1b[90m"    //Light Grey font color
#define C_lRED "\x1b[91m"    //Light Red font color
#define C_lGRE "\x1b[92m"    //Light Green font color
#define C_lYEL "\x1b[93m"    //Light Yellow font color
#define C_lBLU "\x1b[94m"    //Light Blue font color
#define C_lMAG "\x1b[95m"    //Light Magenta font color
#define C_lCYA "\x1b[96m"    //Light Cyan font color
#define C_lWHI "\x1b[97m"    //Light White font color
//</#### Appearence defines ####>//

typedef struct ArvBin{
	int info;
	struct ArvBin *esq;
	struct ArvBin *dir;
}NO;

//Uma função para fazer o percurso EmOrdem na Árvore de Busca Binária
void emordem(NO *raiz);
//Imprimir Árvore "2D" [Não implementada ainda]

//Imprimir Árvore com parênteses(Tipo diagarama de Venn) [Não implementada ainda]

//Função para iniciar a árvore
void iniciaArvore(NO **raiz);
//Uma função para inserir um novo nó com uma dada chave (info) na Árvore de Busca Binária
NO *insere(NO *no, int info);
//Uma função para tentar inserir uma quantidade N de nós com chaves(info) pseudoaleatórias na Árvore de Busca Binária
void insereAleatorio(NO **no);
//Uma função para limpar a tela quando chamada
void _limpaTela();
//Um função para criar um novo nó na Árvore de Busca Binária.
NO *novoNo(int item);
//Pré Ordem.
void preOrdem(NO *no);
//Pós Ordem.
void posOrdem(NO *no);
//Remove o nodo desejado caso encontre.
void removeNodo(NO **pRaiz, int numero);
//Função que retorna o "maior elemento da árvore (ou seja o mais da direita).
NO *MaiorNodoDir(NO **no);
//Função que retorna o menor elemento da árvore (ou seja o mais da esquerda).
NO *MenorNodoEsq(NO **no);

int main(){
	int opcao, valor, opt;
	NO *raiz = NULL;
    raiz = insere(raiz, 1);
    raiz = NULL;
    _limpaTela();
    do{
    	printf(C_RED C_BOLDon"[1]" C_DEF C_WHI " Inserir na árvore.\n" C_RED C_BOLDon "[2]" C_DEF C_WHI " Remover da árvore.\n" C_RED C_BOLDon "[3]" C_DEF C_WHI " Para elementos na ABB (randomicamente).\n" C_RED C_BOLDon "[4]" C_DEF C_WHI " Exibir em ordem simétrica.\n" C_RED C_BOLDon "[5]" C_DEF C_WHI " Exibir em pré ordem.\n" C_RED C_BOLDon "[6]" C_DEF C_WHI " Exibir em pós ordem.\n" C_RED C_BOLDon "[0]" C_DEF C_WHI" Encerrar programa.\n" C_BLU C_BOLDon "-> "C_DEF);
    	scanf("%d", &opcao);
    	if(opcao == 1){
            _limpaTela();
    		printf(C_lGRE C_BOLDon "[?] Digite o valor a ser inserido na árvore.\n" C_BLU "-> " C_DEF);
    		scanf("%d", &valor);
    		raiz = insere(raiz, valor);
    	}else if(opcao == 2){
            _limpaTela();
            printf(C_RED C_BOLDon "[?] Digite o valor que deseja remover da árvore\n" C_BLU "-> " C_DEF);
            scanf("%d", &opt);
            removeNodo(&raiz, opt);
    	}else if(opcao == 3){
            _limpaTela();
            insereAleatorio(&raiz);
    	}else if(opcao == 4){
            _limpaTela();
            if(raiz != NULL){
                printf(C_MAG C_BOLDon "[*] Percurso em ordem: [ " C_DEF);
                emordem(raiz);
                printf(C_MAG C_BOLDon "]\n" C_DEF);
            }else{
                printf(C_RED C_BOLDon "[!] A árvore está vazia!\n" C_DEF);
            }
        }else if(opcao == 5){
            _limpaTela();
            if(raiz != NULL){
        		printf(C_MAG C_BOLDon "[*] Pré ordem: [ " C_DEF);
        		preOrdem(raiz);
        		printf(C_MAG C_BOLDon "]\n" C_DEF);
            }else{
                printf(C_RED C_BOLDon "[!] A árvore está vazia!\n" C_DEF);
            }
    	}else if(opcao == 6){
            _limpaTela();
            if(raiz != NULL){
                printf(C_MAG C_BOLDon "[*] Pós ordem: [ " C_DEF);
                posOrdem(raiz);
                printf(C_MAG C_BOLDon "]\n" C_DEF);
            }else{
                printf(C_RED C_BOLDon "[!]A árvore está vazia!\n" C_DEF);
            }
        }else if(opcao == 0){
    		_limpaTela();
    		printf(C_RED C_BOLDon "[*] Programa encerrado.\n" C_DEF);
    	}else{
    		_limpaTela();
    		printf(C_RED C_BOLDon "[!] Opção inválida.\n" C_DEF);
    	}
    }while(opcao != 0);

	return 0;
}

//Uma função para fazer o percurso EmOrdem na Árvore de Busca Binária
void emordem(NO *raiz){
	if(raiz != NULL){
		emordem(raiz->esq);
		printf(C_MAG C_BOLDon "%d " C_DEF, raiz->info);
		emordem(raiz->dir);
	}
}

//Função para iniciar a árvore
void iniciaArvore(NO **raiz){
    *raiz = NULL;
}

//Uma função para inserir um novo nó com uma dada chave (info) na Árvore de Busca Binária
NO *insere(NO *no, int info){
	// Se a árvore estiver vazia, retorne um novo nó
    if (no == NULL) return novoNo(info);

    // Caso contrário, volte pela árvore 
    if (info < no->info)
        no->esq  = insere(no->esq, info);
    else if (info > no->info)
        no->dir = insere(no->dir, info);

    // retorna o ponteiro do nó (inalterado)
    return no;
}


//Uma função para tentar inserir uma quantidade N de nós com chaves(info) pseudoaleatórias na Árvore de Busca Binária
void insereAleatorio(NO **no){
    int i, siz;
    char aux[112];
    srand(time(NULL));
    _limpaTela();
    printf(C_RED "[?]" C_DEF C_WHI " Digite a quantidade de números pra gerar aleatóriamente(caso queira 100 digite um valor <= 0)\n" C_DEF C_BLU C_BOLDon "-> " C_BOLDoff C_DEF);
    scanf("%d", &siz);
    siz = siz <= 0 ? 100 : siz;
    for(i = 0; i < siz; i++)
        *no = insere(*no, (rand() % 1000));
}

//Uma função para limpar a tela quando chamada
void _limpaTela(){
	#ifdef WIN32
		system("cls");
	#else
		system("clear");
	#endif
}

//Função que retorna o "maior elemento da árvore (ou seja o mais da direita)
NO *MaiorNodoDir(NO **no){
    if((*no)->dir != NULL){
       return MaiorNodoDir(&(*no)->dir);
    }else{
       NO *aux = *no; 
       if((*no)->esq != NULL){
          *no = (*no)->esq;
        }else{
            *no = NULL;
            return aux;
        }
    }
}

//Função que retorna o menor elemento da árvore (ou seja o mais da esquerda)
NO *MenorNodoEsq(NO **no){
    if((*no)->esq != NULL){
       return MenorNodoEsq(&(*no)->esq);
    }else{
        NO *aux = *no; 
        if((*no)->dir != NULL){
          *no = (*no)->dir;
        }else{
          *no = NULL;
        }
        return aux;
    }
}

//Um função para criar um novo nó na Árvore de Busca Binária
NO *novoNo(int item){
	NO *temp = (NO *) malloc(sizeof(NO));
	temp->info = item;
	temp->esq = temp->dir = NULL;
	return temp;
}

//Pré Ordem
void preOrdem(NO *no){
    if(no != NULL){
        printf(C_MAG C_BOLDon "%d " C_DEF, no->info);
        preOrdem(no->esq);
        preOrdem(no->dir);
    }
}

//Pós Ordem
void posOrdem(NO *no){
    if(no != NULL){
        posOrdem(no->esq);
        posOrdem(no->dir);
        printf(C_MAG C_BOLDon "%d " C_DEF, no->info);
    }
}

//Remove o nodo desejado caso encontre.
void removeNodo(NO **raiz, int info){
    if(*raiz == NULL){
        _limpaTela();
        printf(C_RED C_BOLDon "[!] Informação não encontrada na árvore!\n" C_DEF);
        return;
    }
    if(info < (*raiz)->info)
        removeNodo(&(*raiz)->esq, info);
    else{
        if(info > (*raiz)->info)
          removeNodo(&(*raiz)->dir, info);
        else{
            NO *auxRemove = *raiz;
            if (((*raiz)->esq == NULL) && ((*raiz)->dir == NULL)){
                free(auxRemove);
                (*raiz) = NULL; 
            }
            else{
                if ((*raiz)->esq == NULL){
                    (*raiz) = (*raiz)->dir;
                    auxRemove->dir = NULL;
                    free(auxRemove); auxRemove = NULL;
                }
            else{
                if((*raiz)->dir == NULL){
                    (*raiz) = (*raiz)->esq;
                    auxRemove->esq = NULL;
                    free(auxRemove); auxRemove = NULL;
                }else{
                   auxRemove = MaiorNodoDir(&(*raiz)->esq);
                   auxRemove->esq = (*raiz)->esq; //auxRemove = MenorNodoEsq(&(*raiz)->dir); //Também funcionaria
                   auxRemove->dir = (*raiz)->dir;
                   (*raiz)->esq = (*raiz)->dir = NULL;
                   free((*raiz));  *raiz = auxRemove;  auxRemove = NULL;   
                   }
                }
            }
        }
    }
}