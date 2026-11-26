#include <stdio.h>
int main(){
   double numero;
   scanf("%lf",&numero);
   printf("Número: %.2lf,Antecessor: %.2lf, Sucessor: %.2lf\n",numero,numero-1,numero+1);
   return 0;
}
