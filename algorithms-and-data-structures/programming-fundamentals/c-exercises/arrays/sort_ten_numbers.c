#include <stdio.h>
int main(){
	int vetor[12],i=10,j=0,aux=0;
	while(i--){
		scanf("%d",&vetor[i]);
	}
	for(i=0;i<10;i++){
		for(j=i+1;j<10;j++){
			if(vetor[j]>vetor[i]){
				aux=vetor[i];
				vetor[i]=vetor[j];
				vetor[j]=aux;
			}
		}
	}
	for(i=9;i>=0;i--){
		printf("%d\n",vetor[i]);
	}
	return 0;
}