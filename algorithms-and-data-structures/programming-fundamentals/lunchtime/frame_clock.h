// How many steps of the game fit in the time that passed. The time comes from outside, in microseconds, so
// that the tests can say what it is.
#ifndef FRAME_CLOCK_H
#define FRAME_CLOCK_H

#define MOST_STEPS_AT_ONCE 5

struct frame_clock {
    long long start; // when the first step began
    long long steps; // given since then, or forgotten
};

struct frame_clock start_clock(long long now);

// The steps that are due. After a long stop (the machine was busy, the program was suspended) it gives only
// MOST_STEPS_AT_ONCE and forgets the others, so that the game does not run ahead of the player.
int due_steps(struct frame_clock *clock, long long now);

// How long until the next step, 0 if it is due.
long long time_to_next_step(const struct frame_clock *clock, long long now);

#endif
