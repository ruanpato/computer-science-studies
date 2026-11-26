#include <iostream>
#include <iterator>
#include <map>
#include <string>

using namespace std;
typedef map<string, int> msi; // This typedef must come after using namespace std;

int main() {
    string murderer, murdered; // Name of the murderer, name of the murdered
    msi murderers, victims;    // String == Name, int == Murder count.
    msi::iterator it;          // iterator

    while (cin >> murderer >> murdered) {
        murderers[murderer]++; // Adds the murderers to the tree of murderers.
        victims[murdered]++;   // Adds the murdered to the tree of the murdered.
    }

    cout << "HALL OF MURDERERS" << endl;
    // Prints the hall of murderers
    for (it = murderers.begin(); it != murderers.end(); it++) {
        if (!victims[it->first]) // Shows only the murderers who were not killed
            cout << it->first << " " << it->second << endl;
    }

    return 0;
}