// The rules of LunchTime. Nothing here reads the keyboard, looks at a clock or draws: a match is a record,
// and step_game() takes it one step ahead.
#ifndef RULES_H
#define RULES_H

#include <stdbool.h>

#define STEPS_PER_SECOND 30

// The classroom seen from above. x grows to the right and y grows down.
#define FIELD_WIDTH 480
#define FIELD_HEIGHT 360
#define DESKS 160 // the row of desks that keeps the player on the right side

#define STUDENTS 4
#define BOSS STUDENTS // the thrower that comes after the students
#define THROWERS (STUDENTS + 1)

#define PLAYER_LIFE 10
#define STUDENT_LIFE 5
#define BOSS_LIFE 10
#define ANGRY_LIFE 2 // a student with this life or less goes red

#define SHOT_STEPS 30 // from the player to the left wall, whatever the distance, and until the next shot
#define REST_STEPS 30 // between the end of a throw and the next one

#define POINTS_PER_HIT 10
#define POINTS_PER_LIFE 20
#define POINTS_PER_SECOND 2
#define LUNCH_BREAK 120 // in seconds; each one left when the boss falls gives points

enum course { EXACT_SCIENCES, HUMANITIES };
enum command { NOTHING, GO_UP, GO_DOWN, GO_LEFT, GO_RIGHT, STOP, FIRE };
enum outcome { IN_PROGRESS, WON, LOST };
enum event { NO_EVENT, PLAYER_HURT, STUDENT_HURT, STUDENT_FELL, BOSS_SHIELDED, BOSS_HURT };

struct point {
    int x, y;
};

struct size {
    int width, height;
};

// Something that crosses the field in a straight line, in a number of steps fixed at the start.
struct flight {
    bool flying;
    struct point from, to, at;
    int step, steps;
};

struct player {
    struct point at;
    enum command direction; // GO_UP to GO_RIGHT, or STOP
    int life;
};

// A student or the boss. The ball of a student who fell comes from the boss.
struct thrower {
    struct point at;
    int life;
    int rest; // steps until the next throw, when nothing is flying
    struct flight ball;
    bool from_boss; // who threw the ball that is flying
};

struct game {
    enum course course;
    struct player player;
    bool trigger; // the player asked for a shot since the last step
    struct flight shot;
    int reload; // steps until the player can shoot again
    struct thrower throwers[THROWERS];
    int steps;
    int hits; // shots that took life from somebody
    enum event event;
    int event_step; // when the last event happened
    enum outcome outcome;
};

extern const struct size PLAYER_SIZE, STUDENT_SIZE, BOSS_SIZE, PROJECTILE_SIZE;

struct game new_game(enum course course);

// Tells the player what to do. A direction holds until another one, a wall or STOP.
void command_game(struct game *game, enum command command);

// Takes the match one step ahead. A match that is over stays as it is.
void step_game(struct game *game);

int player_speed(enum course course); // in units of the field per step
int throw_steps(int thrower);         // how long the ball of each one flies
int throw_damage(int thrower);
int standing_students(const struct game *game);
bool is_boss_shielded(const struct game *game);
bool touches(struct point a, struct size size_a, struct point b, struct size size_b);
int hurt(int life, int damage); // the life that is left, never below 0
int score(const struct game *game);

#endif
