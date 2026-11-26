#include <iostream>
// The greatest
using namespace std;

int larger(int a, int b) {
    int result;
    result = (a + b + abs(a - b)) / 2;
    return result;
}

int main() {
    int a, b, c;
    cin >> a >> b >> c;
    cout << larger(a, larger(b, c)) << " eh o maior" << endl;

    return 0;
}
