#include <stdio.h>
#include <stdlib.h>

int * uniao(int *v1, int n1, int *v2, int n2){
	int i,i2=0;
	int *v3 = (int*)calloc(n1+n2,sizeof(int));
	
	for (i = 0; i < n1; i++){
		*(v3+i) = *(v1+i); 
	}
	for (i = n1; i < n1+n2; i++){
		v3[i] = v2[i2];
		i2++;
	}
	printf("v3 = {");
	for (i = 0; i < n1+n2; i++){
		printf("%d",v3[i]);
		if (i<n1+n2-1)
			printf(",");
	}
	printf("}\n");
}

int main(void){
	int n1, n2,i;
	printf("Quantidade de elementos do vetor 1: ");
	scanf("%d",&n1);

	int *v1 = (int*)calloc(n1,sizeof(int));
	for (i = 0; i < n1; i++){
		printf("Digite o %dº valor do vetor 1: ",i+1);
		scanf("%d",v1+i);
	}

	printf("Quantidade de elementos do vetor 2: ");
	scanf("%d",&n2);

	int *v2 = (int*)calloc(n2,sizeof(int));
	for (i = 0; i < n2; i++){
		printf("Digite o %dº valor do vetor 2: ",i+1);
		scanf("%d",v2+i);
	}

	uniao(v1,n1,v2,n2);
	free(v1);
	free(v2);
	return 0;
}