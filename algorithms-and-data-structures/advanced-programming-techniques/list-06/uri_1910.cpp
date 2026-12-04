// Breadth-first search over the channels, where each button is an edge and the forbidden channels are marked
// as visited before it starts.
// O(c) for c channels.
#include <cstdio>
#include <queue>
#include <vector>

using namespace std;

const int CHANNELS = 100000;

int main() {
    int from, to, forbidden;

    while (scanf("%d %d %d", &from, &to, &forbidden) == 3 && (from || to || forbidden)) {
        vector<bool> visited(CHANNELS + 1, false);
        while (forbidden--) {
            int channel;
            scanf("%d", &channel);
            visited[channel] = true;
        }

        int answer = -1;
        queue<pair<int, int>> next; // Channel and presses
        visited[from] = true;
        next.push({from, 0});
        while (!next.empty()) {
            auto [channel, presses] = next.front();
            next.pop();
            if (channel == to) {
                answer = presses;
                break;
            }
            int half = channel % 2 == 0 ? channel / 2 : 0; // Channel 0 does not exist
            for (int other : {channel + 1, channel - 1, 2 * channel, 3 * channel, half}) {
                if (other >= 1 && other <= CHANNELS && !visited[other]) {
                    visited[other] = true;
                    next.push({other, presses + 1});
                }
            }
        }
        printf("%d\n", answer);
    }
    return 0;
}
