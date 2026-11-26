#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define TAM 50

//Conjunto dos naturais se refere aos números inteiros não negativos {0, 1, 2, 3, ...}.
//Conjunto dos naturais será referido por _N nos comentários deste código

typedef struct _produto{//criação de uma struct tipo produto
	int cod;
	char nome[TAM];
	float preco;
}tp_produto;

typedef struct _pilha{//criação de uma struct tipo pilha
	tp_produto *info;
	int topo;
}tp_pilha;

void _cria(tp_pilha *p, int tamanho);//Função que aloca o espaço para a pilha.
void _display(tp_pilha *stack);//Função que exibe todos elementos da pilha, se esses existam.
void _limpa();//Função que limpa a tela (dat UX).
void _pop(tp_pilha *stack);//Função que remove o elemento do topo da pilha, caso exista elemento para remover.
void _push(tp_pilha *stack, int qnt);//Função que adiciona um elemento a pilha, caso exista espaço na pilha(dentro do quantidade estipulada no início).

int main(){
	int opt = -1, qnt = -1;
	tp_pilha *stack;
	stack = (tp_pilha*) malloc(sizeof(tp_pilha)); //Aloca espaço para a estrutura pilha
	_limpa();
	printf("-Quantos produtos essa pilha terá:\n->");
	scanf("%d", &qnt);
	_limpa();
	_cria(stack, qnt);//Função que aloca o espaço para a quantidade de elementos solicitados
	do{
	printf("OPÇÕES DO MENU\n(1) Para inserir um produto na pilha.\n(2) Para excluir um elemento da pilha.\n(3) Para listar todos os campos dos elementos da pilha.\n(0) Para finalizar o programa\n->");
		scanf("%d", &opt);
		if(opt == 1)
			_push(stack, qnt);
		else if(opt == 2)
			_pop(stack);
		else if(opt == 3)
			_display(stack);
		else if(opt == 0)
			printf("\n\n-Saindo...\n\n");
		else{
			_limpa();
			printf("\n\n-Opção Inválida.\n\n");
		}
	}while(opt != 0);

	free(stack);
	
	return 0;
}

void _cria(tp_pilha *p, int tamanho){
	tp_produto *aux = (tp_produto*) malloc(tamanho*sizeof(tp_produto));//Aloca a quantidade de produtos que for solicitada.
	p->info = aux;//A lista recebe a quantidade que foi alocada.
	p->topo = -1;//Utilizando _N com base onde a pilha começa em 0, portanto -1 implica em pilha vazia.
	free(aux);
}

void _display(tp_pilha *stack){
	int i, j;
	_limpa();
	if(stack->topo > -1){
		printf("\n\n");
		for(i = stack->topo; i > -1; i--){//Como se está utilizando ainda o _N, só irá imprimir caso exista algum elemento para ser impresso ( >= 0).
			if(i == stack->topo)
				printf("-------------(Topo)-------------\n");

			printf("-Produto %d:\n-Código: %d\n-Nome: ",i, (stack->info + i)->cod);//A variável i serve para percorrer a pilha do topo até a base
			
			for(j = 0; j < strlen( (stack->info + i)->nome); j++)
				printf("%c",(stack->info + i)->nome[j]);
			
			printf("-Preço: %.2f\n", (stack->info + i)->preco);
			if(i > 0)
				printf("--------------------------------\n");
		}
		printf("-------------(base)-------------\n\n\n");
	}else
		printf("\n\n-Nada a exibir, pois a pilha está vazia.\n\n");
}

void _limpa(){//Função de "limpeza"
	#ifdef WIN32
		system("cls");
	#endif
		system("clear");
}

void _pop(tp_pilha *stack){
	_limpa();
	if(stack->topo >= 0){//Como foi utilizado o _N só existe elemento para remover caso topo seja >= 0.
		stack->topo--;
		printf("\n\n-Elemento do topo removido.\n\n");
	}else
		printf("\n\n-Não é possível remover, pois pilha está vazia.\n\n");
}

void _push(tp_pilha *stack, int qnt){
	_limpa();
	if(stack->topo+1 < qnt && qnt > 0){//Só se pode inserir caso o topo+1 seja menor que a quantidade inserida(neste caso topo + 1, pois caso o usuário peça a quantidade 1 ele iria permitir inserir duas vezes já que após a primeira inserção o topo seria 0).
		stack->topo++;
		printf("-Digite o código do produto:\n->");
		scanf("%d", &(stack->info + stack->topo)->cod);
		getchar();
		printf("-Digite o nome do produto(50 caracteres no máximo):\n->");
		fgets((stack->info + stack->topo)->nome, TAM, stdin);
		printf("-Digite o preço do produto:\n->");
		scanf("%f", &(stack->info + stack->topo)->preco);
		printf("\n\n");
	}
	else
		printf("\n\n-Não é possível adicionar, pois a pilha está cheia.\n\n");

}