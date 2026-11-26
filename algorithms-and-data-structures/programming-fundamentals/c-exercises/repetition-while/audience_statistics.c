#include <stdio.h>
#define PEOPLE 200
int main(void) {
    int id = 0, age = 0, play_score = 0, tens = 0, i = 0, age_sum = 0, five_or_less = 0, oldest_age = 0,
        oldest_id = 0;
    char percent = '%';
    for (i = 0; i < PEOPLE; ++i) {
        scanf("%d %d %d", &age, &id, &play_score);
        if (play_score == 10)
            tens++;
        age_sum += age;
        if (play_score <= 5)
            five_or_less++;
        if (age > oldest_age) {
            oldest_age = age;
            oldest_id = id;
        }
    }
    printf("Scores of 10: %d\nAverage age of the audience, approximately: %d\nScores of 5 or less: %d%c\nID "
           "of the oldest person: %d\n",
           tens, age_sum / PEOPLE, five_or_less * (((PEOPLE * 100) / PEOPLE) / PEOPLE), percent, oldest_id);
    return 0;
}
