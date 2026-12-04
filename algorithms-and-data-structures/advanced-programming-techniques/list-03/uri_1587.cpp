// Two Fenwick trees, one for each team, count how many of its players stand up to each millimetre of the
// pool. A player who gets the ball is offside when fewer than 2/11 of the opponents are closer to the goal
// the player attacks, and then the next goal does not count unless the ball leaves the pool first.
// O(n + p) to place n players in a pool of p positions, and O(log p) for an event.
#include <cstdio>
#include <vector>

using namespace std;

const int POOL = 2000000; // Team A defends the goal at 0 and team B the one at the other end

struct Team {
    vector<int> positions; // Of each player, from 0
    vector<int> tree;

    explicit Team(int size) : positions(size), tree(POOL + 2, 0) {
        for (int &position : positions) {
            scanf("%d", &position);
            tree[position + 1]++;
        }
        for (int i = 1; i <= POOL + 1; i++)
            if (i + (i & -i) <= POOL + 1)
                tree[i + (i & -i)] += tree[i];
    }

    void add(int position, int amount) {
        for (int i = position + 1; i <= POOL + 1; i += i & -i)
            tree[i] += amount;
    }

    int up_to(int position) const { // How many players stand from 0 to the position, which can be -1
        int total = 0;
        for (int i = position + 1; i > 0; i -= i & -i)
            total += tree[i];
        return total;
    }

    void move(int player, int position) {
        add(positions[player], -1);
        positions[player] = position;
        add(position, 1);
    }
};

int main() {
    int players, events;

    while (scanf("%d %d", &players, &events) == 2 && players != 0) {
        int size = players / 2;
        vector<Team> teams;
        teams.emplace_back(size);
        teams.emplace_back(size);

        int goals[2] = {0, 0};
        bool annulled = false;
        while (events--) {
            char event, letter;
            scanf(" %c", &event);
            if (event == 'S') {
                annulled = false;
                continue;
            }
            scanf(" %c", &letter);
            int team = letter - 'A', other = 1 - team;
            if (event == 'G') {
                if (!annulled)
                    goals[other]++;
                annulled = false;
                continue;
            }
            int player;
            scanf("%d", &player);
            player--;
            if (event == 'M') {
                int position;
                scanf("%d", &position);
                teams[team].move(player, position);
            } else { // The referee or another player hands the ball
                int position = teams[team].positions[player];
                int closer = team == 0 ? size - teams[1].up_to(position) : teams[0].up_to(position - 1);
                if (11 * closer < 2 * size)
                    annulled = true;
            }
        }
        printf("%d X %d\n", goals[0], goals[1]);
    }
    return 0;
}
