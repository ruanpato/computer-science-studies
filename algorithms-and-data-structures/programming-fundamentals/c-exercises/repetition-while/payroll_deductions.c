#include <stdio.h>
int main(void) {
    int code, dependants, hours, employee;
    double gross_salary;
    for (employee = 0; employee < 10; employee++) {
        scanf("%d %d %d", &code, &hours, &dependants);
        gross_salary = 12 * hours + 40 * dependants;
        printf("Code: %d:\n|INSS: R$%.2lf|\n|IR: R$%.2lf|\n|Net salary: R$%.2lf|\n", code,
               gross_salary * 0.085, gross_salary * 0.05,
               gross_salary - (gross_salary * 0.085) - (gross_salary * 0.05));
    }
    return 0;
}
