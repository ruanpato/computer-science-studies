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
	free(v3);
}

int main(void){
	int *auxV,i=0,aux=5,n1=0,n2=0,temp=1;
	
	int *v1 = (int*)calloc(aux,sizeof(int));
	do{
		if(i==aux){
			aux+=5;
			int *auxV = realloc(v1, aux * sizeof(int));
			if (auxV){
				v1 = auxV;
			}
		}
		printf("Digite um número diferente de 0 para continuar inserindo valores no primeiro vetor:\n");
		scanf("%d",&temp);
		if(temp==0)break;
		v1[i]=temp;
		i++;
		n1++;
	}while(v1[i-1]!=0);
	aux=5;i=0;
	
	int *v2 = (int*)calloc(aux,sizeof(int));
	do{
		if(i==aux){
			aux+=5;
			int *auxV = realloc(v2, aux * sizeof(int));
			if (auxV){
				v2 = auxV;
			}
		}
		printf("Digite um número diferente de 0 para continuar inserindo valores no segundo vetor:\n");
		scanf("%d",&temp);
		if(temp==0)break;
		v2[i]=temp;
		i++;
		n2++;
	}while(v2[i-1]!=0);
	uniao(v1,n1,v2,n2);
	free(v1);
	free(v2);
	return 0;
}