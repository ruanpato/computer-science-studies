#include <stdio.h>
#include <vector>
int main() {
    int count = 0, i, j, sum, largest = 0;
    printf("Type the length of the sequence:\n");
    scanf("%d", &count);
    std::vector<int> a(count + 1);
    printf("Type the sequence:\n");
    for (i = 0; i < count; i++) {
        scanf("%d", &a[i]);
    }
    for (i = 0; i < count; i++) {
        sum = 0;
        for (j = i; j < count; j++) {
            sum += a[j];
            if (largest < sum) {
                largest = sum;
            }
        }
    }
    printf("The sum of the segment is: %d\n", largest);
    return 0;
}