#include <stdio.h>
#include <stdlib.h>

int main(){
	int tamVet,i;
	char *vet;

	scanf("%d",&tamVet);
	getchar();

	vet = (char*)malloc(tamVet*sizeof(int));

	for(i=0;i<tamVet;i++){
		scanf("%c",&vet[i]);
		getchar();
	}
	
	for(i=0;i<tamVet;i++){
		printf("Posição: %p, Valor: %c \n",&vet[i], vet[i]);
	}

	return 0;
}