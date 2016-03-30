#include <stdio.h>
#include <stdlib.h>
	int main(){
		int a,b;
		scanf("%d %d",&a,&b);
			if (a==b){
				printf("Números iguais\n");
			}else if(a>b){
				printf("%d é o maior número\n",a);
			}else{
				printf("%d é o maior número\n",b);
			}
		return 0;
	}