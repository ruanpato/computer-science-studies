#include <stdio.h>
#include <stdlib.h>

int main(){
	int qnt, i;
	char *v;
	printf("Type the length of vector: ");
	scanf("%d\n", &qnt);
	v = (char*) malloc(sizeof(char)*qnt);

	for (i = 0; i < qnt; i++){
		scanf("%c", (v+i));
		getchar();
	}

	for (i = 0; i < qnt; i++)
		printf("Posição[%d], Endereço[%p], Valor[%c].\n", i, v+i, *(v+i));
	
	free(v);
	return 0;
}