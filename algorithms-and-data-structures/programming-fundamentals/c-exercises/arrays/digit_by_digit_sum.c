#include <stdio.h>
int main(){
	int Qnt=0,a[112],b[112],c[1123],i=0;
	scanf("%d",&Qnt);
	for(i=0;i<Qnt;i++){
		scanf("%d",&a[i]);
	}
	for(i=0;i<Qnt;i++){
		scanf("%d",&b[i]);
		if(a[i]+b[i]>=10){
			c[i+1]=a[i]+b[i]-10;
			c[i]+=1;
		}else{
			c[i+1]=a[i]+b[i];
		}
	}
	for(i=0;i<Qnt+1;i++){
		printf("%d ",c[i]);
	}printf("\n");
	return 0;
}