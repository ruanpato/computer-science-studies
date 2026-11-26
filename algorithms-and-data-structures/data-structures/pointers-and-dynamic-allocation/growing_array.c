#include <stdio.h>
#include <stdlib.h>

int main(){
	int i = 0, auxI = 1, aux = 5, *v;
	v = (int*) malloc(sizeof(int)*5);

	do{
		if(i == aux){
			auxI = 1;
			aux += 5;
			v = (int*) realloc(v, aux * sizeof(int));
			printf("|-------------Realloc-------------|\n");
		}
		printf("---> %d [%d]Digite um valor diferente inteiro(0 caso queira sair).\n->", auxI, i);
		scanf("%d", (v+i));
		i++;
		auxI++;
	}while( *(v+i-1) != 0);

	for(aux = 0; aux < i-1	; aux++)
		printf("Posição[%d], Endereço[%p], Valor[%d].\n", aux, v+aux, *(v+aux));
	
	free(v);
	return 0;
}