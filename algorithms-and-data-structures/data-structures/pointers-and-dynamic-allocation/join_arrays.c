#include <stdio.h>
#include <stdlib.h>

int *uniao(int *v1, int n1, int*v2, int n2);

int main(){
	int *v1, n1 = 0, *v2 = 0, n2 = 0, aux = 4, *v3;
	v1 = (int*) malloc(aux * sizeof(int));
	do{
		if(n1 == aux){
			aux += 4;
			v1 = (int*) realloc(v1, aux * sizeof(int));
		}
		printf("--->Digite o %dº valor de v1(0 caso queira parar de digitar valores para v1).\n->", n1+1);
		scanf("%d", (v1+n1));
		n1++;	
	}while( *(v1+n1-1) != 0);
	aux = 6;
	v2 = (int*) malloc(aux * sizeof(int));
	do{
		if(n2 == aux){
			aux += 6;
			v2 = (int*) realloc(v2, aux * sizeof(int));
		}
		printf("--->Digite o %dº valor de v2(0 caso queira parar de digitar valores para v2).\n->", n2+1);
		scanf("%d", (v2+n2));
		n2++;	
	}while( *(v2+n2-1) != 0);
	n1--;n2--;

	v3 = uniao(v1, n1, v2, n2);

	for(aux = 0; aux < (n1+n2); aux++)
		printf("v3[%d] = %d\n", aux, *(v3+aux));

	free(v1);
	free(v2);
	free(v3);

	return 0;
}

int *uniao(int *v1, int n1, int*v2, int n2){
	int n3 = n1 + n2, *v3, i;
	v3 = (int *) malloc(n3 * sizeof(int));
	for(i = 0; i != n1; i++){
		*(v3+i) = *(v1+i);
	}
	for(i = 0; i != n2; i++){
		*(v3+n1+i) = *(v2+i);
	}

	return v3;
}