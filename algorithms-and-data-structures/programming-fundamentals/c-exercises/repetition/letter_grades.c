#include <stdio.h>

int main(void) {
    double N1 = 0.0, N2 = 0.0, N3 = 0.0;
    int count = 75;
    long long int code;
    while (count--) {
        scanf("%lld %lf %lf %lf", &code, &N1, &N2, &N3);
        if ((N1 + N2 + N3) / 3 >= 0.0 && (N1 + N2 + N3) / 3 <= 4.9)
            printf("|Student number: %lld|\n|Grade : D|\n", code);
        else if ((N1 + N2 + N3) / 3 >= 5.0 && (N1 + N2 + N3) / 3 <= 6.9)
            printf("|Student number: %lld|\n|Grade : C|\n", code);
        else if ((N1 + N2 + N3) / 3 >= 7.0 && (N1 + N2 + N3) / 3 <= 8.9)
            printf("|Student number: %lld|\n|Grade : B|\n", code);
        else if ((N1 + N2 + N3) / 3 >= 9.0 && (N1 + N2 + N3) / 3 <= 10.0)
            printf("|Student number: %lld|\n|Grade : A|\n", code);
    }
    return 0;
}
