// Keeps five bands in an array of records, in order of preference, and answers questions about them: which
// band is in a position, which ones play a genre, and whether a name is in the list.
#include "../input.h"
#define BANDS 5

struct band {
    char name[31];
    char genre[21];
    long members;
};

bool read_bands(struct band bands[], int count);
void print_band(const struct band bands[], int index);
int print_genre(const struct band bands[], int count, const char *genre);
int find_band(const struct band bands[], int count, const char *name);
bool same_text(const char *a, const char *b);
bool answer_questions(const struct band bands[], int count);

int main(void) {
    struct band bands[BANDS];
    if (!read_bands(bands, BANDS))
        return 1;
    for (int i = 0; i < BANDS; i++)
        print_band(bands, i);
    return answer_questions(bands, BANDS) ? 0 : 1;
}

bool read_bands(struct band bands[], int count) {
    printf("Type %d bands, from the favourite one down.\n", count);
    for (int i = 0; i < count; i++)
        if (!read_text("Name:", bands[i].name, sizeof bands[i].name) ||
            !read_text("Genre:", bands[i].genre, sizeof bands[i].genre) ||
            !read_number("Members:", 1, 1000, &bands[i].members))
            return false;
    return true;
}

void print_band(const struct band bands[], int index) {
    printf("%d. %-30s %-20s %4ld\n", index + 1, bands[index].name, bands[index].genre, bands[index].members);
}

// Prints the bands of the genre and returns how many there are.
int print_genre(const struct band bands[], int count, const char *genre) {
    int found = 0;
    for (int i = 0; i < count; i++)
        if (same_text(bands[i].genre, genre)) {
            print_band(bands, i);
            found++;
        }
    return found;
}

// Returns the index of the band, or -1 when there is none with that name.
int find_band(const struct band bands[], int count, const char *name) {
    for (int i = 0; i < count; i++)
        if (same_text(bands[i].name, name))
            return i;
    return -1;
}

// Compares without telling upper case from lower case.
bool same_text(const char *a, const char *b) {
    while (*a != '\0' && tolower((unsigned char)*a) == tolower((unsigned char)*b)) {
        a++;
        b++;
    }
    return tolower((unsigned char)*a) == tolower((unsigned char)*b);
}

// Asks for a position, a genre and a name, once each.
bool answer_questions(const struct band bands[], int count) {
    long position;
    char genre[21], name[31];
    if (!read_number("Which position do you want to see?", 1, count, &position))
        return false;
    print_band(bands, (int)position - 1);
    if (!read_text("Which genre do you want to see?", genre, sizeof genre))
        return false;
    printf("Bands that play %s: %d\n", genre, print_genre(bands, count, genre));
    if (!read_text("Which band are you looking for?", name, sizeof name))
        return false;
    int index = find_band(bands, count, name);
    if (index >= 0)
        printf("%s is number %d in the list\n", bands[index].name, index + 1);
    else
        printf("%s is not in the list\n", name);
    return true;
}
