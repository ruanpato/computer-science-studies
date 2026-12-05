// Plays two short matches by itself and prints some of their screens, without a terminal and without waiting.
#ifndef DEMO_H
#define DEMO_H

#include <stdbool.h>

// Returns what main() should return: 1 when a match does not end as it should.
int play_demo(bool ascii);

#endif
