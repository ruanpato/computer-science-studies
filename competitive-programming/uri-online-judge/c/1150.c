#include <stdio.h>
#include <stdlib.h>
/*Ruan Pato --- Exercicios do URI Online(www.urionlinejudge.com)
  1150 - Exceeding Z --- 11/04/2016 --- 15:10*/
int main(void){
	int x,z,cont=1;

	scanf("%d %d",&x,&z);
	
	const int x2 = x;
	
	while(x >= z){
		scanf("%d",&z);
	}
	
	while(x < z){
			x = x + x2 + cont;
			cont++;
	}
	
	printf("%d\n",cont);
	
	return 0;
}