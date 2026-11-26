#include <stdio.h>
int main(void){
	int Qnt;
	long long int fat,fatorial,tofactor=1;
	scanf("%d",&Qnt);
		while(Qnt--){
			scanf("%lld",&fatorial);
			fat=fatorial;tofactor=1;
				while(tofactor<fat){
					fatorial*=tofactor;
					tofactor++;
				}
			if(fatorial>4294967296 && fatorial>0){//2^32
				printf("---------------------------------------------------------");
				printf("\n|%lld!|Fatorial excede o limite de long int ou e negativo|\n",fat);
				printf("---------------------------------------------------------\n");	
			}else if(fatorial<=4294967296 && fatorial>0){
				printf("---------------------------------------------------------");
				printf("\n|%ll2d|%ld|\n",fat,fatorial);
				printf("---------------------------------------------------------\n");
			}
		}
	return 0;
}
