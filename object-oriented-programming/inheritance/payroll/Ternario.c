#include <stdio.h>

int main(){
	int media;
	scanf("%d",&media);
	media < 4 ? printf("Reprovado\n") : media >= 7 ? printf("Aprovado\n") : printf("Final\n");
	return 0;
}