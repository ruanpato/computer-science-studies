#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAX 8
#ifdef LINUX
    char cmd[6] = {'c','l','e','a','r'};
#elif WIN32
    char cmd[6] = {'c','l','s'};
#else
    char cmd[20] = {'c','l','e','a','r',' ','|','|',' ','c','l','s'};
#endif

typedef struct nodo{
    int value;
    struct nodo *next;
}tp_Nodo;


typedef struct hash{
    tp_Nodo *first;
}tp_Hash;

void display(tp_Hash *hashT[]);
void search(tp_Hash *hashT[]);
void start(tp_Hash *hashT[]);
void push(tp_Hash *hashT[]);

int main(){
    int i, n, op=-1;
    tp_Hash *hashT[MAX];
    start(hashT);

    do{
        printf("\nMENU:\n(1) Inserir um elemento\n(2) Procurar um elemento\n(3) Mostrar todos elementos\n(0) Sair\n->");
        scanf("%d",&op);
        if(op == 1){
            system(cmd);
            push(hashT);
        }else if(op == 2){
            system(cmd);
            search(hashT);
        }else if(op == 3){
            display(hashT);
        }else if(op == 0){
            system(cmd);
            printf("Saindo...\n");
        }else{
            printf("\n\n\nOpção inválida!\n\n");
        }

    }while(op != 0);
    for (i = 0; i < MAX; i++)
        free(hashT[i]);

    return 0;
}

void display(tp_Hash *hashT[]){
    int i;
    tp_Nodo *aux;
    for (i = 0; i != MAX; i++){
        if(hashT[i]->first != NULL){
            printf("Chave [%d] = ",i);
            for (aux = hashT[i]->first; aux != NULL; aux = aux->next){
                printf("%d\n",aux->value);
            }
            printf("\n");
        }else{
            printf("Chave [%d] não possui elementos\n", i);
        }
    }
}

void search(tp_Hash *hashT[]){
    int n, i;
    printf("Digite o valor do elemento que deseja buscar\n->");
    scanf("%d",&n); i = n % MAX;
    tp_Nodo *aux = hashT[i]->first;
    for(tp_Nodo *aux = hashT[i]->first; aux != NULL; aux = aux->next){
        if(aux->value == i){
            printf("O valor está em %d\n",i);
            return ;
        }
    }
    printf("\n\n\nO valor informado não existe neste conjunto de dados\n\n");   
}

void start(tp_Hash *hashT[]){
    int i;
    for(i = 0; i != MAX; i++)
        hashT[i] = (tp_Hash*)malloc(sizeof(tp_Hash));
}

void push(tp_Hash *hashT[]){
    int i;
    tp_Nodo *aux = NULL;
    tp_Nodo *novo = (tp_Nodo*)malloc(sizeof(tp_Nodo));
    printf("Digite o valor do elemento que deseja inserir\n->");
    scanf("%d",&novo->value);
    novo->next = NULL;
    i = novo->value % MAX;
    if(hashT[i]->first == NULL){
        hashT[i]->first = novo;
    }else{
        for(aux = hashT[i]->first; aux != NULL; aux = aux->next)
            printf("%d\n",aux->value);
    }
    printf("\n");
}
