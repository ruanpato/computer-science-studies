#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct{
	char nome[50];
	char endereco[100];
	int matricula;
}estudante;

int main(){
	int qnt, i;
	estudante *v;
	printf("Type the length of vector: ");
	scanf("%d", &qnt);
	getchar();
	v = (estudante*) malloc(sizeof(estudante)*qnt);

	for(i = 0; i < qnt; i++){
		printf("Type the name of student:\n->");
		fgets((v+i)->nome, 50, stdin);
		(v+i)->nome[strlen((v+i)->nome)-1] = '\0';
		printf("Type the address of student:\n->");
		fgets((v+i)->endereco, 100, stdin);
		(v+i)->endereco[strlen((v+i)->endereco)-1] = '\0';
		printf("Type the id of student:\n->");
		scanf("%d", &(v+i)->matricula);
		getchar();
	}

	for(i = 0; i < qnt; i++){
		printf("|Position [%d].\nAdrress(pointer) [%p].\n|->Name: %s\n|->Student address: %s\n|-> Student id: %d\n", i, v+i, (v+i)->nome, (v+i)->endereco, (v+i)->matricula);
		
	}
	
	free(v);
	return 0;
}