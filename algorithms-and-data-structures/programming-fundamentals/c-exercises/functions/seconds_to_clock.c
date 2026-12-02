// Turns a number of seconds into hours, minutes and seconds. A function returns one value; split_seconds()
// gives three back through pointers.
#include "../input.h"

void split_seconds(long total, long *hours, long *minutes, long *seconds);
long join_seconds(long hours, long minutes, long seconds);

int main(void) {
    long total, hours, minutes, seconds;
    if (!read_number("How many seconds did the nap last?", 0, 1000000, &total))
        return 1;
    split_seconds(total, &hours, &minutes, &seconds);
    printf("%ld s is %ld:%02ld:%02ld\n", total, hours, minutes, seconds);
    printf("Back to seconds: %ld\n", join_seconds(hours, minutes, seconds));
    return 0;
}

void split_seconds(long total, long *hours, long *minutes, long *seconds) {
    *hours = total / 3600;
    *minutes = total % 3600 / 60;
    *seconds = total % 60;
}

long join_seconds(long hours, long minutes, long seconds) {
    return hours * 3600 + minutes * 60 + seconds;
}
