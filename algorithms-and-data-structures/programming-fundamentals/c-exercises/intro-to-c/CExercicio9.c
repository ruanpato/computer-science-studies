#include <stdio.h>
int main(){
   double b, h;
   scanf("%lf %lf",&b, &h);
   printf("Perímetro: %.2lf, Área: %.2lf\n", b+b+h+h, b*h);
   return 0;
}
