#include <stdio.h>
/*Ruan Pato --- Exercicios do URI Online(www.urionlinejudge.com)
  1145 - Logical sequence 2 --- 11/04/2016 --- 16:*/
int main(void){
	int QntNum,Last,i,Count=1;
	scanf("%d %d",&QntNum,&Last);
	for (i = 1; i < Last+1; i++){
		if(QntNum<Count){Count=1;printf("\n%d",i);}
		else{printf("%d",i);}
		if(i!=Last){printf(" ");}
		Count++;
	}
	printf("\n");
	return 0;
}