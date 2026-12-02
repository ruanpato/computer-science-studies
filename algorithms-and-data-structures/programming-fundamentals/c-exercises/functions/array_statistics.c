// Finds the smallest, the largest and the mean of the values of an array. A function receives the address of
// the first element of an array, so it also needs the length; const says that it only reads the elements.
#include "../input.h"
#define MAXIMUM_NAPS 100

bool read_array(long values[], int length);
void statistics(const long values[], int length, long *smallest, long *largest, double *mean);
int count_above(const long values[], int length, double limit);

int main(void) {
    long naps[MAXIMUM_NAPS], length, shortest, longest;
    double mean;
    if (!read_number("How many naps did the cat take?", 1, MAXIMUM_NAPS, &length) ||
        !read_array(naps, (int)length))
        return 1;
    statistics(naps, (int)length, &shortest, &longest, &mean);
    printf("Shortest nap: %ld min\n", shortest);
    printf("Longest nap: %ld min\n", longest);
    printf("Mean: %.2f min\n", mean);
    printf("Naps above the mean: %d\n", count_above(naps, (int)length, mean));
    return 0;
}

bool read_array(long values[], int length) {
    for (int i = 0; i < length; i++)
        if (!read_number("Minutes:", 1, 1440, &values[i]))
            return false;
    return true;
}

void statistics(const long values[], int length, long *smallest, long *largest, double *mean) {
    long sum = 0;
    *smallest = *largest = values[0];
    for (int i = 0; i < length; i++) {
        if (values[i] < *smallest)
            *smallest = values[i];
        if (values[i] > *largest)
            *largest = values[i];
        sum += values[i];
    }
    *mean = (double)sum / length;
}

int count_above(const long values[], int length, double limit) {
    int count = 0;
    for (int i = 0; i < length; i++)
        if (values[i] > limit)
            count++;
    return count;
}
