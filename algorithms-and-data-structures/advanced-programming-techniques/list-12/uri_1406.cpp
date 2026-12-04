// Every set of artists that some song keeps. An artist kept by two songs or more only gets in the way,
// because no part of that name is in one song alone; so each artist stays in one song or in none. Once the
// set is chosen, the best string of each song depends only on the set and on whether the song is one of
// those, and each artist of the set takes the song where the sum is the lowest. O(n^2 l^4 + 2^a n l^2) for n
// songs, a artists and names of l letters: each of the l^2 parts of a name is looked for in every name once,
// and each set goes through the parts of every song.
#include <algorithm>
#include <iostream>
#include <map>
#include <string>
#include <vector>

using namespace std;

const int NONE = 10000; // Longer than all the strings of an answer

struct Part { // A piece of a name
    int length;
    int songs, artists; // The sets of the ones that have it
};

vector<Part> parts_of(const string &name, const vector<string> &songs, const vector<string> &artists) {
    vector<Part> parts;
    for (size_t start = 0; start < name.size(); start++) {
        for (size_t length = 1; start + length <= name.size(); length++) {
            const string piece = name.substr(start, length);
            Part part{(int)length, 0, 0};
            for (size_t i = 0; i < songs.size(); i++)
                part.songs |= (songs[i].find(piece) != string::npos) << i;
            for (size_t i = 0; i < artists.size(); i++)
                part.artists |= (artists[i].find(piece) != string::npos) << i;
            parts.push_back(part);
        }
    }
    return parts;
}

// The shortest part that no other song has in its title, and no artist of the set has
int shortest(const vector<Part> &parts, int song, int artists) {
    int best = NONE;
    for (const Part &part : parts)
        if ((part.songs & ~(1 << song)) == 0 && (part.artists & artists) == 0)
            best = min(best, part.length);
    return best;
}

int main() {
    int size;

    while (cin >> size && size != 0) {
        vector<string> songs(size), artists;
        vector<int> artist_of(size);
        for (int i = 0; i < size; i++) {
            string artist;
            cin >> songs[i] >> artist;
            artist_of[i] = find(artists.begin(), artists.end(), artist) - artists.begin();
            if (artist_of[i] == (int)artists.size())
                artists.push_back(artist);
        }
        vector<vector<Part>> of_song, of_artist;
        for (const string &song : songs)
            of_song.push_back(parts_of(song, songs, artists));
        for (const string &artist : artists)
            of_artist.push_back(parts_of(artist, songs, artists));

        int best = NONE;
        for (int kept = 0; kept < 1 << artists.size(); kept++) {
            vector<int> alone(size);
            for (int i = 0; i < size; i++)
                alone[i] = shortest(of_song[i], i, kept);
            int total = 0;
            for (int artist = 0; artist < (int)artists.size(); artist++) {
                int sum = 0, saved = -NONE;
                for (int i = 0; i < size; i++) {
                    if (artist_of[i] != artist)
                        continue;
                    sum += alone[i];
                    if (kept >> artist & 1) {
                        int others = kept & ~(1 << artist);
                        int with_artist =
                            min(shortest(of_song[i], i, others), shortest(of_artist[artist], i, others));
                        saved = max(saved, alone[i] - with_artist);
                    }
                }
                total += kept >> artist & 1 ? sum - saved : sum;
            }
            best = min(best, total);
        }
        cout << best << '\n';
    }
    return 0;
}
