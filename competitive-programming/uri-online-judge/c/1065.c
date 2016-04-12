#include <stdio.h>
#include <stdlib.h>
/*Ruan Pato --- Exercicios do URI Online(www.urionlinejudge.com)
  1065 - Even Betweeen five Numbers --- 11/04/2016 --- 14:17*/
int main(void){
	int i,cont,qnt=5;
		while(qnt--){
			scanf("%d",&i);
			if(i%2==0)cont++;
		}printf("%d valores pares\n",cont);
	return 0;
}