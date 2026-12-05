// What is around a match: the opening, the choice of the course, the countdown, the pause and the end. Like
// the rules, it has no screen and no clock: it receives keys and steps.
#ifndef SESSION_H
#define SESSION_H

#include "rules.h"

#define OPENING_SCREENS 3
#define OPENING_STEPS (4 * STEPS_PER_SECOND) // each screen
#define COUNTDOWN 3                          // seconds

enum phase { OPENING, CHOICE, READY, PLAYING, PAUSED, OVER, CLOSED };

enum key {
    KEY_OF_UP,
    KEY_OF_DOWN,
    KEY_OF_LEFT,
    KEY_OF_RIGHT,
    KEY_OF_STOP,
    KEY_OF_FIRE,
    KEY_OF_PAUSE,
    KEY_OF_CONFIRM,
    KEY_OF_WATCH,
    KEY_OF_FIRST,
    KEY_OF_SECOND,
    KEY_OF_QUIT,
    ANY_OTHER_KEY
};

struct session {
    enum phase phase;
    int steps; // in this phase
    enum course course;
    bool watching; // the pilot plays, and not the person
    struct game game;
    int best[2]; // the highest score of a person with each course since the program started
    bool new_best;
};

struct session new_session(void);
void press_key(struct session *session, enum key key);
void step_session(struct session *session);
void pause_session(struct session *session); // does nothing when there is no match going on

int opening_screen(const struct session *session);   // 0 to OPENING_SCREENS - 1
int countdown_number(const struct session *session); // COUNTDOWN to 1

#endif
