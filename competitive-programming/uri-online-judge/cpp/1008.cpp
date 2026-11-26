#include <iomanip>
#include <iostream>
// Salary
using namespace std;

int main() {
    int number, hours;
    double hourly_salary;
    cin >> number >> hours >> hourly_salary;
    std::cout << std::fixed << std::setprecision(2) << "NUMBER = " << number << "\nSALARY = U$ "
              << hourly_salary * hours << endl;

    return 0;
}
