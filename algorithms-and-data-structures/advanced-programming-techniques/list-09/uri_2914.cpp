// Fenwick tree over the largest prime divisors, with the questions answered in order of N: once the numbers
// from 2 to N are in the tree, the ones that count are those whose largest prime divisor is at most K.
// O(m log m + q log q) for numbers up to m and q questions; the sieve is O(m log log m).
#include <algorithm>
#include <cstdio>
#include <vector>

using namespace std;

const int LIMIT = 100000;

int main() {
    vector<int> largest(LIMIT + 1, 0); // The largest prime divisor of each number
    for (int p = 2; p <= LIMIT; p++)
        if (largest[p] == 0)
            for (int multiple = p; multiple <= LIMIT; multiple += p)
                largest[multiple] = p;

    struct Question {
        int limit, prime, place;
    };
    int size;
    scanf("%d", &size);
    vector<Question> questions(size);
    for (int i = 0; i < size; i++) {
        scanf("%d %d", &questions[i].limit, &questions[i].prime);
        questions[i].place = i;
    }
    sort(questions.begin(), questions.end(),
         [](const Question &a, const Question &b) { return a.limit < b.limit; });

    vector<int> tree(LIMIT + 1, 0), answer(size);
    int number = 1;
    for (const Question &question : questions) {
        while (number < question.limit)
            for (int i = largest[++number]; i <= LIMIT; i += i & -i)
                tree[i]++;
        for (int i = question.prime; i > 0; i -= i & -i)
            answer[question.place] += tree[i];
    }
    for (int count : answer)
        printf("%d\n", count);
    return 0;
}
