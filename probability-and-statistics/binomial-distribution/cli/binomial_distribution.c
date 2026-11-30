#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define EQ "=\n"
#define GT ">\n"
#define GE ">=\n"
#define LT "<\n"
#define LE "<=\n"
// ########    FONT COLOURS, FOREGROUND    ########//
#define ANSI_FOREGROUND_BLACK "\033[30m"
#define ANSI_FOREGROUND_RED "\033[31m"
#define ANSI_FOREGROUND_GREEN "\033[32m"
#define ANSI_FOREGROUND_YELLOW "\033[33m"
#define ANSI_FOREGROUND_BLUE "\033[34m"
#define ANSI_FOREGROUND_MAGENTA "\033[35m"
#define ANSI_FOREGROUND_CYAN "\033[36m"
#define ANSI_FOREGROUND_WHITE "\033[37m"

// ########    FONT COLOURS, BACKGROUND    ########//
#define ANSI_BACKGROUND_BLACK "\033[40m"
#define ANSI_BACKGROUND_RED "\033[41m"
#define ANSI_BACKGROUND_GREEN "\033[42m"
#define ANSI_BACKGROUND_YELLOW "\033[43m"
#define ANSI_BACKGROUND_BLUE "\033[44m"
#define ANSI_BACKGROUND_MAGENTA "\033[45m"
#define ANSI_BACKGROUND_CYAN "\033[46m"
#define ANSI_BACKGROUND_WHITE "\033[47m"

// ########    FONT EFFECTS    ########//
#define ANSI_EFFECT_RESET "\033[0m"
#define ANSI_EFFECT_BOLD "\033[1m"
#define ANSI_EFFECT_DIM "\033[2m"
#define ANSI_EFFECT_ITALIC "\033[3m"
#define ANSI_EFFECT_UNDERLINE "\033[4m"

long double binomial_distribution(long double n, long double x, long double p, long double q);
long long int factorial(long long int n);

int main() {
    long double n, x, p, q;
    long double bin_dis = 0;
    long double bin_dis_cumulative_le = 0, bin_dis_cumulative_lt = 0;
    long double bin_dis_cumulative_ge = 0, bin_dis_cumulative_gt = 0;
    int condition;
    printf("%s%sPlease enter the values:\n%s{n} Number of trials (e.g. 10) -> " ANSI_EFFECT_RESET,
           ANSI_EFFECT_BOLD, ANSI_FOREGROUND_GREEN, ANSI_FOREGROUND_BLUE);
    if (scanf("%Lf", &n) != 1 || isnan(n) || n > 20 || n < 1 || n != floorl(n)) {
        printf(ANSI_FOREGROUND_RED "The {n} Number of trials must be a whole number from 1 to 20, because a "
                                   "larger value exceeds the limit of long long int" ANSI_EFFECT_RESET "\n");
        exit(EXIT_FAILURE);
    }
    printf("%s%s{x} Number of successes desired (e.g. 5) -> " ANSI_EFFECT_RESET, ANSI_EFFECT_BOLD,
           ANSI_FOREGROUND_BLUE);
    if (scanf("%Lf", &x) != 1 || isnan(x) || x > n || x < 0 || x != floorl(x)) {
        printf(ANSI_FOREGROUND_RED
               "The {x} Number of successes desired must be a whole number from zero to {n}" ANSI_EFFECT_RESET
               "\n");
        exit(EXIT_FAILURE);
    }
    printf("%s%s{p} Probability of getting success in one trial (e.g. 0.5) -> " ANSI_EFFECT_RESET,
           ANSI_EFFECT_BOLD, ANSI_FOREGROUND_BLUE);
    if (scanf("%Lf", &p) != 1 || isnan(p) || p < 0.0 || p > 1.0) {
        printf(ANSI_FOREGROUND_RED "The {p} Probability of getting success in one trial must be in the "
                                   "interval [0,1]" ANSI_EFFECT_RESET "\n");
        exit(EXIT_FAILURE);
    }
    q = 1 - p;
    printf("%s%s{q} Probability of getting a failure in one trial -> %Lf\n" ANSI_EFFECT_RESET,
           ANSI_EFFECT_BOLD, ANSI_FOREGROUND_BLUE, q);
    printf("\n%s%sChoose a condition [0 for = | 1 for <= | 2 for >= | -1 for \'all\'] (e.g. 0) "
           "\n-> " ANSI_EFFECT_RESET,
           ANSI_EFFECT_BOLD, ANSI_FOREGROUND_BLUE);
    if (scanf("%d", &condition) != 1 || condition < -1 || condition > 2) {
        printf(ANSI_FOREGROUND_RED "The condition must be 0, 1, 2 or -1" ANSI_EFFECT_RESET "\n");
        exit(EXIT_FAILURE);
    }

    if (condition == -1) {
        // cumulative: x or fewer successes, then x or more
        for (long long int i = 0; i <= (long long int)x; i++) {
            bin_dis = binomial_distribution(n, (long double)i, p, q);
            bin_dis_cumulative_le += bin_dis;
            if (i != x) {
                bin_dis_cumulative_lt += bin_dis;
            }
        }
        for (long long int i = (long long int)x; i <= (long long int)n; i++) {
            bin_dis = binomial_distribution(n, (long double)i, p, q);
            bin_dis_cumulative_ge += bin_dis;
            if (i != x) {
                bin_dis_cumulative_gt += bin_dis;
            }
        }
        bin_dis = binomial_distribution(n, x, p, q);
    }

    if (condition == 0) {
        bin_dis = binomial_distribution(n, x, p, q);
    }
    if (condition == 1) {
        for (long long int i = 0; i <= (long long int)x; i++) {
            bin_dis += binomial_distribution(n, (long double)i, p, q);
        }
    }
    if (condition == 2) {
        for (long long int i = (long long int)x; i <= (long long int)n; i++) {
            bin_dis += binomial_distribution(n, (long double)i, p, q);
        }
    }

    if (condition != -1) {
        long double value = bin_dis * 100.0;
        printf("\n%s%sP(x%s%Lf) = %Lf = %.2Lf%%\n\n-------------------------\n", ANSI_EFFECT_BOLD,
               ANSI_FOREGROUND_GREEN,
               condition == 1   ? "<="
               : condition == 2 ? ">="
                                : "=",
               x, bin_dis, value);
        printf("- n: %Lf\n- x: %Lf\n- p: %Lf\n- q: %Lf\n" ANSI_EFFECT_RESET, n, x, p, q);
    }

    if (condition == -1) {
        long double value_bin_dis = bin_dis * 100.0;
        long double value_bin_dis_cumulative_le = bin_dis_cumulative_le * 100.0;
        long double value_bin_dis_cumulative_lt = bin_dis_cumulative_lt * 100.0;
        long double value_bin_dis_cumulative_ge = bin_dis_cumulative_ge * 100.0;
        long double value_bin_dis_cumulative_gt = bin_dis_cumulative_gt * 100.0;
        printf("\n%s%sP(x=%Lf) = %Lf = %.2Lf%%\n", ANSI_EFFECT_BOLD, ANSI_FOREGROUND_GREEN, x, bin_dis,
               value_bin_dis);
        printf("P(x<=%Lf) = %Lf = %.2Lf%%\n", x, bin_dis_cumulative_le, value_bin_dis_cumulative_le);
        printf("P(x<%Lf) = %Lf = %.2Lf%%\n", x, bin_dis_cumulative_lt, value_bin_dis_cumulative_lt);
        printf("P(x>=%Lf) = %Lf = %.2Lf%%\n", x, bin_dis_cumulative_ge, value_bin_dis_cumulative_ge);
        printf("P(x>%Lf) = %Lf = %.2Lf%%\n\n-------------------------\n", x, bin_dis_cumulative_gt,
               value_bin_dis_cumulative_gt);
        printf("- n: %Lf\n- x: %Lf\n- p: %Lf\n- q: %Lf\n" ANSI_EFFECT_RESET, n, x, p, q);
    }
    return 0;
}

long long int factorial(long long int n) {
    if (n <= 0) {
        return 1;
    } else {
        return n * factorial(n - 1);
    }
}

long double binomial_distribution(long double n, long double x, long double p, long double q) {
    return (factorial((long long int)n) / (factorial((long long int)(n - x)) * factorial((long long int)x))) *
           powl(p, x) * powl(q, (n - x));
}
