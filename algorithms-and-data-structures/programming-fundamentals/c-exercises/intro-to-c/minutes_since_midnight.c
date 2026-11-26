#include <stdio.h>
int main() {
    double time;
    scanf("%lf", &time);
    printf("%d minutes have passed since the start of the day\n",
           ((int)time) * 60 + (int)((time - (int)time) * 100));
    return 0;
}
