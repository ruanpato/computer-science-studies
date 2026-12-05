#include "frame_clock.h"
#include "rules.h"

#define SECOND 1000000LL

struct frame_clock start_clock(long long now) {
    return (struct frame_clock){.start = now};
}

int due_steps(struct frame_clock *clock, long long now) {
    long long due = (now - clock->start) * STEPS_PER_SECOND / SECOND - clock->steps;
    if (due <= 0)
        return 0;
    clock->steps += due;
    return due < MOST_STEPS_AT_ONCE ? (int)due : MOST_STEPS_AT_ONCE;
}

long long time_to_next_step(const struct frame_clock *clock, long long now) {
    // Rounded up: a step never begins before its time.
    long long next = clock->start + ((clock->steps + 1) * SECOND + STEPS_PER_SECOND - 1) / STEPS_PER_SECOND;
    return next > now ? next - now : 0;
}
