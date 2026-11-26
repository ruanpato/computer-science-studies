#include <stdio.h>

int main(void){
	int Chico=150,Ze=110,anos=0;
	while(Chico>Ze){
		Chico+=2;Ze+=3;anos++;
	}printf("Serao necessarios %d anos para que o Ze seja maior que Chico\n",anos);
	return 0;
}
