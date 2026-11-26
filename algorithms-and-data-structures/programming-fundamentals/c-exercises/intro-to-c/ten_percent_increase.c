#include <stdio.h>
int main(){
   double valor;
   scanf("%lf",&valor);
   printf("R$ %.2lf\n",valor+(valor*0.1));
   return 0;
}
