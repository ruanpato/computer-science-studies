#include <stdio.h>

int main(void){
	double valores,tot;int media=0;
	while(scanf("%lf",&valores), valores>=0){
		tot+=valores;media++;
	}printf("Media aritimetica: %.2lf\n",tot/media);
	return 0;
}
