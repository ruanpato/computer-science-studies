#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct{	
		char nome[50];	
		char endereco[100];	
		int matricula;	
	} estudante;

int main(){
	int tamVet,i;
	estudante *vet;

	scanf("%d",&tamVet);
	getchar();

	vet = (estudante*)malloc(tamVet*sizeof(int));

	for(i=0;i<tamVet;i++){

		fgets(vet[i].nome,50,stdin);

		fgets(vet[i].endereco,100,stdin);

		scanf("%d",&vet[i].matricula);
		getchar();
	}
	
	for(i=0;i<tamVet;i++){
		printf("Posição: %p\n|Valores:\n-->Nome: %s-->Endereco: %s-->Matricula: %d\n\n",&vet[i], vet[i].nome, vet[i].endereco, vet[i].matricula);
	}

	return 0;
}