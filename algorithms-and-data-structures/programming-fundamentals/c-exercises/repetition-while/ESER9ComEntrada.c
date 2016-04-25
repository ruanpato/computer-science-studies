#include <stdio.h>

int main(void){
	int tamanho=9,Qnt=9,cont=0,aux,N,NI;
	scanf("%d",&Qnt);tamanho=Qnt+1;
	while(tamanho--){
		if(tamanho>0){
		cont=1;aux=Qnt-tamanho;N=1;
			while(cont<tamanho){
				printf("  ");
				cont++;
			}
			while(aux--){
				printf("%d ",N);N++;
			}NI=N;
			while(NI>=1){
				printf("%d ",NI);NI--;
			}printf("\n");
		}
	}
	while(tamanho<Qnt){
		cont=Qnt-tamanho-2;aux=Qnt-cont;N=1;
		if(cont>0){
			while(aux--){
				printf("  ");
			}
			while(cont--){
				printf("%d ",N);N++;
			}printf("\n");
		}
		tamanho++;
	}
	return 0;
}
