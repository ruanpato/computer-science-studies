#include <iostream>
#include <queue>
#include <tuple>
#include <vector>

using namespace std;

typedef long long int lli;
typedef tuple<double, lli, lli, lli> tllll;
priority_queue<tllll, vector<tllll>, greater<tllll>>
    pq; // days over fine for the priority, arrival day, days of training, fine per day of waiting

int main() {
    tllll item;
    lli t, f, total = 0, day = 1, training_left = 0;

    while (cin >> t >> f) {
        pq.push(make_tuple(((double)t / (double)f), day, t, f));
        if (training_left == 0) {
            item = pq.top();
            pq.pop(); // Takes the top of the priority queue into a tuple and removes it from the queue
            total += ((day - get<1>(item)) * get<3>(item)); // Increases the total fine

            training_left = get<2>(item); // Updates the days of waiting
        }
        day++;
        training_left--;
    }

    while (!pq.empty()) {
        if (training_left == 0) {
            item = pq.top();
            pq.pop(); // Takes the top of the priority queue into a tuple and removes it from the queue
            total += ((day - get<1>(item)) * get<3>(item)); // Increases the total fine

            training_left = get<2>(item); // Updates the days of waiting
        }
        day++;
        training_left--;
    }

    cout << total << endl;
    return 0;
}