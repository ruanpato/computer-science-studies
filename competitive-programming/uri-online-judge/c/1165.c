#include <stdio.h>
#include <stdlib.h>
/*Ruan Pato --- Exercicios do URI Online(www.urionlinejudge.com)
  1165 - Prime Number --- 11/04/2016 - 15:38*/
int main(void){
	int prime, Qnt, pri=0, i;
	scanf("%d",&Qnt);
	while(Qnt--){
		scanf("%d",&prime);
		for (i = 1; i <= prime; i++){
			if(prime%i==0)pri++;
		}
		if(pri==2)printf("%d eh primo\n",prime);
		else printf("%d nao eh primo\n",prime);
		pri=0;i=1;
	}
	return 0;
}