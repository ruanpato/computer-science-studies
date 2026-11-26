#include <iomanip>
#include <iostream>
// Fuel spent
using namespace std;

int main() {
    int time, speed;
    cin >> time >> speed;
    std::cout << std::fixed << std::setprecision(3) << ((float)speed * time) / 12 << endl;

    return 0;
}
