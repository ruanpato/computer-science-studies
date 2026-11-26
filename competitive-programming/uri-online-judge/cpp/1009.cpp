#include <iomanip>
#include <iostream>
// Salary with bonus
using namespace std;

int main() {
    char name[112];
    double fixed_salary, sales;
    cin >> name >> fixed_salary >> sales;
    std::cout << std::fixed << std::setprecision(2) << "TOTAL = R$ " << fixed_salary + (sales * 0.15) << endl;

    return 0;
}
