// The tower of Hanoi with pancakes: moves a pile from plate A to plate C, one pancake at a time, using plate
// B and never putting a pancake on a smaller one.
#include "../input.h"

long move_pile(int size, char from, char to, char spare);
long moves_needed(int size);

int main(void) {
    long size;
    if (!read_number("How many pancakes are in the pile?", 1, 10, &size))
        return 1;
    long moves = move_pile((int)size, 'A', 'C', 'B');
    printf("Moves: %ld, and the fewest possible is %ld\n", moves, moves_needed((int)size));
    return 0;
}

// Moves the pile and returns how many moves it took. Pancake 1 is the smallest one.
long move_pile(int size, char from, char to, char spare) {
    if (size == 0)
        return 0;
    long before = move_pile(size - 1, from, spare, to);
    printf("pancake %d: %c -> %c\n", size, from, to);
    return before + 1 + move_pile(size - 1, spare, to, from);
}

// Each pancake moves the pile above it twice: 2 * moves_needed(size - 1) + 1, which is 2^size - 1.
long moves_needed(int size) {
    return size == 0 ? 0 : 2 * moves_needed(size - 1) + 1;
}
