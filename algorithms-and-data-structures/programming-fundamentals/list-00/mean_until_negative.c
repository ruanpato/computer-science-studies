#include <stdio.h>

int main() {
    int sum, value;
    double count;
    for (count = 0, sum = 0; 1; count = count + 1) {
        scanf("%d", &value);
        if (value < 0)
            break;
        sum += value;
    }
    printf("%lf\n", (sum / count));

    return 0;
}