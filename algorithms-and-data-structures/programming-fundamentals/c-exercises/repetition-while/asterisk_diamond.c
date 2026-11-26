#include <stdio.h>

int main(void){
	int tamanho=0,Qnt=0,cont=0,aux;
	scanf("%d",&Qnt);tamanho=Qnt;
	while(tamanho--){
		cont=1;aux=Qnt-tamanho;
			while(cont<=tamanho){
				printf(" ");
				cont++;
			}
			while(aux--){
				printf("*");
			}printf("\n");
	}
	while(tamanho<Qnt){
		cont=Qnt-tamanho-2;aux=Qnt-cont;
		if(cont>0){
			while(aux--){
				printf(" ");
			}
			while(cont--){
				printf("*");
			}printf("\n");
		}
		tamanho++;
	}
	return 0;
}
