#include <stdio.h>
#include <stdlib.h>

int main(){
	int aux=5,i=0;

	int *vetInt = (int *)calloc(aux, sizeof(int));
	int *auxVetInt;

	do{
		if(i==aux){
			aux+=5;
			int *auxVetInt = realloc(vetInt, aux * sizeof(int));
			if (auxVetInt){
				vetInt=auxVetInt;
			}
		}

		scanf("%d",&vetInt[i]);
		i++;
	}while(vetInt[i-1]!=0);

	return 0;
}