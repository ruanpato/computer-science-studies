#include <stdio.h>
int main(){
   double hora;
   scanf("%lf",&hora);
   printf("Se passaram %d minutos desde o inicio do dia\n", ((int)hora)*60 + (int)((hora - (int)hora) * 100));
   return 0;
}
