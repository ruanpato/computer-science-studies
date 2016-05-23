#include <stdio.h>
int main(){
	int Qnt = 0, i, i2, aux, maior = 0;
	printf("Digite o tamanho da sequência:\n");
	scanf("%d", &Qnt);
	int a[Qnt+1];
	printf("Digite a sequência:\n");
	for(i = 0;i < Qnt;i++){
		scanf("%d", &a[i]);
	}
	for(i = 0;i < Qnt;i++){
		aux = 0;
		for(i2 = i;i2 < Qnt;i2++){
			aux += a[i2];
			if(maior < aux){
				maior = aux;
			}
		}
	}printf("A soma do segmento é: %d\n",maior);
	return 0;
}