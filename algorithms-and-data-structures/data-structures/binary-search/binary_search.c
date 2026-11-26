#include <stdio.h>
#include <stdlib.h>
/*Variables dictionary:
	v = vector of values;
	siz = size of vector;
	auxSiz = it's a auxiliar to insert values in vector;
	i = auxiliar variable;
	op = option of menu;
	val = value to search position;
	fir = first position;
	mid = middle position;
	las = last postion;
*/

void display(int *v, int siz);
int BSR(int *v, int val, int fir, int las);
void insertV(int *v, int las);

int main(){
	int *v, siz = 10, i, op = -1, val, fir = 0, las;
	v = (int*) calloc(sizeof(int),siz);//Allocate a vector

	for(las = 0; las < siz; las++){
				printf("Type a value to vector(remains %d)\n",siz-las);
				scanf("%d",v+las);
				insertV(v, las);
	}

	do{	
		printf("1) Search the position of a value.\n2) Show all values.\n0) Exit.\n");
		scanf("%d",&op);
		if(op == 1){
			printf("Type a value to search your position.\n");
			scanf("%d",&val);
			printf("The value %d is the %dº element of vector.\n", val, BSR(v, val, fir, las)+1);
		}else if(op == 2)
			display(v, siz);
		else if(op == 0)
			break;
		else
			printf("Invalid option!!!\n");
	}while(op != 0);

	return 0;
}

void display(int *v, int siz){
	int i;
	for (i = 0; i < siz; i++){
		printf("|%dº = %d|\n", i+1, *(v+i));
	}
}

int BSR(int *v, int val, int fir, int las){
	int mid = (fir + las)/2;
	if(val < *(v + mid))
		return BSR(v, val, fir, mid - 1);//Elemento possivelmente está a esquerda
	else if(val > *(v + mid))
		return BSR(v, val, mid + 1, las);//Elemento possivelmente está a direita
	else if(val == *(v+mid))
		return mid;//Elemento encontrado
	else
		return -1;//Elemento não encontrado
}

void insertV(int *v, int las){
	int i, j, act;
	las = las+1;

	for(i = 1; i < las; i++){
		act = *(v + i);

		for(j = i - 1; (j >= 0)  && (act < *(v+j)); j--)
			*(v + j + 1) = *(v + j);

		*(v + j + 1) = act;
	}

}
