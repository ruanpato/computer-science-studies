#include <stdio.h>
/*Ruan Pato --- Exercicios do URI Online(www.urionlinejudge.com)
  1064 - Positives and Average --- 11/04/2016 --- 16:58*/
int main(void){
	double a=0,b=0;
	int cont=0, Qnt=6;
	while(Qnt--){
		scanf("%lf",&a);
		if(a>0){
			b+=a;
			cont++;
		}
	}
	printf("%d valores positivos\n%.1lf\n",cont,b/cont);
	return 0;
}