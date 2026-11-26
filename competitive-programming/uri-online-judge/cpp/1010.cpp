#include <iomanip>
#include <iostream>
// Simple calculate
using namespace std;

int main() {
    int code1, code2, quantity1, quantity2;
    double price1, price2;
    cin >> code1 >> quantity1 >> price1 >> code2 >> quantity2 >> price2;
    std::cout << std::fixed << std::setprecision(2) << "VALOR A PAGAR: R$ "
              << quantity1 * price1 + quantity2 * price2 << endl;

    return 0;
}
