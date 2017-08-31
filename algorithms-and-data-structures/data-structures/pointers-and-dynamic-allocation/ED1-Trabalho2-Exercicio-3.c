#include <stdio.h>
#include <stdlib.h>

/*3. Altere o programa do exercício 1, de forma que receba números inteiros do usuário
indefinidamente. O programa finaliza quando o usuário entrar com o número 0.
a) Aloque, inicialmente, memória para 5 inteiros;
b) Caso o usuário entrar com mais inteiros, faça a realocação, alocando espaço para mais 5
inteiros e assim sucessivamente;*/

int main(){
	int aux=5, i=0, *auxVetInt;
	int *vetInt = (int *)calloc(aux, sizeof(int));

	do{
		if(i==aux){
			aux+=5;
			int *auxVetInt = realloc(vetInt, aux * sizeof(int));
			if (auxVetInt){
				vetInt=auxVetInt;
			}
		}
		printf("Digite um número diferente de 0 para continuar digitando números:\n");
		scanf("%d",&vetInt[i]);
		i++;
	}while(vetInt[i-1]!=0);

	free(auxVetInt);
	free(vetInt);
	return 0;
}