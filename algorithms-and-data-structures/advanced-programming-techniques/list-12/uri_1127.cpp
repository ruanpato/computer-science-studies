// Knuth, Morris and Pratt's search over the steps between neighbouring sounds, modulo 12: the same melody in
// another key has the same steps. An excerpt of one sound has no step and is always there.
// O(m + t) for a song of m sounds and an excerpt of t.
#include <cstdio>
#include <vector>

using namespace std;

vector<int> read_steps(int size) {
    const int semitone[] = {0, 2, 3, 5, 7, 8, 10}; // Of the letters from A to G
    vector<int> steps;
    for (int i = 0, previous = 0; i < size; i++) {
        char name[3];
        scanf("%2s", name);
        int sound = semitone[name[0] - 'A'] + (name[1] == '#') - (name[1] == 'b');
        if (i > 0)
            steps.push_back((sound - previous + 24) % 12);
        previous = sound;
    }
    return steps;
}

int main() {
    int song_size, excerpt_size;

    while (scanf("%d %d", &song_size, &excerpt_size) == 2 && song_size != 0) {
        const vector<int> song = read_steps(song_size), excerpt = read_steps(excerpt_size);

        // The longest beginning of the excerpt that is also an end of its first i + 1 steps, and not all of
        // them
        vector<size_t> border(excerpt.size(), 0);
        for (size_t i = 1, matched = 0; i < excerpt.size(); i++) {
            while (matched > 0 && excerpt[i] != excerpt[matched])
                matched = border[matched - 1];
            matched += excerpt[i] == excerpt[matched];
            border[i] = matched;
        }

        bool found = excerpt.empty();
        for (size_t i = 0, matched = 0; i < song.size() && !found; i++) {
            while (matched > 0 && song[i] != excerpt[matched])
                matched = border[matched - 1];
            matched += song[i] == excerpt[matched];
            found = matched == excerpt.size();
        }
        puts(found ? "S" : "N");
    }
    return 0;
}
