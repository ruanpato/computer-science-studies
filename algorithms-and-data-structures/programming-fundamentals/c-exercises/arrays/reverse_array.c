#include <stdio.h>
int main(){
	int i=0;
	printf("Digite o tamanho do vetor:\n");
	scanf("%d",&i);
	int vet[i],qnt=0;
	printf("Digite os valores\n");
	for(qnt=0;qnt<i;qnt++){
		scanf("%d",&vet[qnt]);
	}
	while(qnt--){
		printf("%d\n",vet[qnt]);
	}
	return 0;
}