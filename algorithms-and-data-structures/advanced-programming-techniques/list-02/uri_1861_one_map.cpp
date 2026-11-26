#include <iostream>
#include <iterator>
#include <map>
#include <stdio.h>
#include <string.h>
#include <string>

using namespace std;

typedef pair<int, int> ii; // Must come after using namespace std;
typedef pair<string, ii> sii;

int main() {
    char murderer[12], murdered[12];
    map<string, ii> people;             // String == Name, int == Murder count, int == 1 alive || 0 murdered.
    map<string, ii>::iterator it0, it1; // Iterators to walk the map.

    while (scanf("%s %s", murderer, murdered) != EOF) {
        it0 = people.find(murderer);
        it1 = people.find(murdered);
        if (it0 != people.end()) {       // If the murderer is in the list.
            people[murderer].first += 1; // Increases the murder count.
        } else {                         // If the murderer is not in the list
            people.insert(
                sii(murderer, make_pair(1, 1))); // Adds the murderer with one murder and the status alive
        }

        if (it1 != people.end()) {       // If the murdered is in the list
            people[murdered].second = 0; // Changes the status from 1 to 0, marking them as dead
        } else {                         // If the murdered is not in the list
            people.insert(sii(murdered, make_pair(0, 0))); // Adds the murdered to the list.
        }
    }

    printf("HALL OF MURDERERS\n");
    // Prints the hall of murderers
    for (it0 = people.begin(); it0 != people.end(); it0++)
        if (it0->second.second == 1) // Shows only the murderers who were not killed
            cout << it0->first << " " << it0->second.first << endl;

    return 0;
}