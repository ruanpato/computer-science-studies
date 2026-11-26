#include <stdio.h>
#define PI 3.14159265
int main(){
   double raio;
   scanf("%lf",&raio);
   printf("Perímetro: %.3lf, Área: %.3lf\n",(2*PI*raio),(PI*(raio*raio)) );
   return 0;
}
