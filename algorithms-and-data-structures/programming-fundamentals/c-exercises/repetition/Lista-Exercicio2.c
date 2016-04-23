#include <stdio.h>
int main(void){
	int a=92,inicio,limit,prim;
	while(a<1478){
		for(inicio=1,limit=a,prim=0;inicio<limit;inicio++){
			if(a%inicio==0){
				prim++;
			}
		}
		if(prim==2){
				printf("%d\n",a);
			}
		a++;
	}
	return 0;
}
