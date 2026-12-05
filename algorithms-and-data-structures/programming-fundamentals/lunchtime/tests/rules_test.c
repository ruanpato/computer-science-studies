// The rules, without a screen: each test says in one sentence what it shows.
#include "../../tests/check.h"
#include "pilot.h"
#include "script.h"

#define FOREVER 100000

static bool same_point(struct point a, struct point b) {
    return a.x == b.x && a.y == b.y;
}

static bool same_game(const struct game *a, const struct game *b) {
    bool same = same_point(a->player.at, b->player.at) && a->player.life == b->player.life &&
                a->player.direction == b->player.direction && a->shot.flying == b->shot.flying &&
                same_point(a->shot.at, b->shot.at) && a->steps == b->steps && a->hits == b->hits &&
                a->outcome == b->outcome;
    for (int i = 0; i < THROWERS; i++) {
        const struct thrower *x = &a->throwers[i], *y = &b->throwers[i];
        same = same && x->life == y->life && x->rest == y->rest && x->ball.flying == y->ball.flying &&
               same_point(x->ball.at, y->ball.at) && x->from_boss == y->from_boss;
    }
    return same;
}

// A match with nobody throwing for a long time, to look at one rule.
static struct game quiet_game(enum course course) {
    struct game game = new_game(course);
    for (int i = 0; i < THROWERS; i++)
        game.throwers[i].rest = FOREVER;
    return game;
}

static void knock_down_students(struct game *game) {
    for (int i = 0; i < STUDENTS; i++)
        game->throwers[i].life = 0;
}

// The player takes 8 units per step in the sciences and 11 in the humanities, and one key is enough to keep
// going.
static void test_walking(void) {
    for (int course = 0; course < 2; course++) {
        struct game game = quiet_game(course);
        struct point start = game.player.at;
        int speed = course == EXACT_SCIENCES ? 8 : 11;
        play_keys(&game, "w1 4");
        CHECK(game.player.at.x == start.x && game.player.at.y == start.y - 5 * speed);
        play_keys(&game, "a1 2");
        CHECK(game.player.at.x == start.x - 3 * speed && game.player.at.y == start.y - 5 * speed);
        play_keys(&game, "s5 d3");
        CHECK(same_point(game.player.at, start));
        play_keys(&game, "w1 x1 10");
        CHECK(game.player.at.y == start.y - speed);
    }
}

// The walls and the row of desks stop the player, who stays stopped until another key.
static void test_walls(void) {
    struct game game = quiet_game(HUMANITIES);
    play_keys(&game, "w1 100");
    CHECK(game.player.at.y == PLAYER_SIZE.height / 2 && game.player.direction == STOP);
    play_keys(&game, "a1 100");
    CHECK(game.player.at.x == DESKS + PLAYER_SIZE.width / 2 && game.player.direction == STOP);
    play_keys(&game, "s1 100");
    CHECK(game.player.at.y == FIELD_HEIGHT - PLAYER_SIZE.height / 2);
    play_keys(&game, "d1 100");
    CHECK(game.player.at.x == FIELD_WIDTH - PLAYER_SIZE.width / 2);
}

// A shot takes one second to the left wall, leaves the field there, and only then comes the next one.
static void test_shot_out_of_the_field(void) {
    struct game game = quiet_game(EXACT_SCIENCES);
    play_keys(&game, "w10 xe1"); // y = 100, between the first two students
    CHECK(game.shot.flying && game.shot.from.y == 100);
    play_keys(&game, "e28");
    CHECK(game.shot.flying && game.shot.step == 29 && game.shot.at.x > 0);
    play_keys(&game, "e1");
    CHECK(!game.shot.flying && game.shot.at.x == 0);
    CHECK(game.hits == 0 && game.event == NO_EVENT);
    play_keys(&game, "e1");
    CHECK(game.shot.flying && game.shot.step == 1);
}

// A shot takes exactly one life and disappears; near or far, there is one shot per second.
static void test_one_shot_one_hit(void) {
    struct game game = quiet_game(EXACT_SCIENCES);
    play_keys(&game, "s5 xe1 29"); // y = 220, the line of the third student
    CHECK(game.throwers[2].life == STUDENT_LIFE - 1 && game.hits == 1 && !game.shot.flying);
    play_keys(&game, "a100 x1"); // as near as the desks let
    play_keys(&game, "e30");
    CHECK(game.hits == 2 && game.throwers[2].life == STUDENT_LIFE - 2);
    play_keys(&game, "e30");
    CHECK(game.hits == 3 && game.throwers[2].life == STUDENT_LIFE - 3);
}

// The boss loses nothing while a student stands, and loses life as soon as the last one falls.
static void test_shielded_boss(void) {
    struct game game = quiet_game(EXACT_SCIENCES);
    play_keys(&game, "e30"); // y = 180 passes between the second and the third student
    CHECK(game.event == BOSS_SHIELDED && game.throwers[BOSS].life == BOSS_LIFE && game.hits == 0);
    for (int i = 0; i < STUDENTS; i++) {
        game = quiet_game(EXACT_SCIENCES);
        knock_down_students(&game);
        game.throwers[i].life = 1;
        play_keys(&game, "e30");
        CHECK(is_boss_shielded(&game) && game.event == BOSS_SHIELDED);
        CHECK(game.throwers[BOSS].life == BOSS_LIFE && game.hits == 0);
    }
    knock_down_students(&game);
    play_keys(&game, "e30");
    CHECK(game.event == BOSS_HURT && game.throwers[BOSS].life == BOSS_LIFE - 1 && game.hits == 1);
}

// A shot goes over a student who has fallen.
static void test_fallen_student_is_not_a_target(void) {
    struct game game = quiet_game(EXACT_SCIENCES);
    knock_down_students(&game);
    play_keys(&game, "w4 xe1 29"); // y = 148, where the second student was and the boss is
    CHECK(game.throwers[1].life == 0 && game.throwers[BOSS].life == BOSS_LIFE - 1);
}

// Each thrower waits a second, throws at the place where the player is then, and misses a player who leaves
// it.
static void test_throws(void) {
    for (int i = 0; i < THROWERS; i++) {
        struct game game = quiet_game(EXACT_SCIENCES);
        game.throwers[i].rest = REST_STEPS;
        play_keys(&game, "29");
        CHECK(!game.throwers[i].ball.flying);
        play_keys(&game, "1");
        struct flight ball = game.throwers[i].ball;
        CHECK(ball.flying && same_point(ball.to, game.player.at));
        CHECK(same_point(ball.from, game.throwers[i].at) && ball.steps == throw_steps(i));
        play_keys(&game, "w10");
        CHECK(same_point(game.throwers[i].ball.to, ball.to));
        for (int step = 10; step < throw_steps(i); step++)
            play_keys(&game, "1");
        CHECK(!game.throwers[i].ball.flying && same_point(game.throwers[i].ball.at, ball.to));
        CHECK(game.player.life == PLAYER_LIFE && game.throwers[i].rest == REST_STEPS);
    }
}

// A paper ball takes 1 of life and the ball of the boss takes 2, once each, and a hit does not bring the next
// throw forward.
static void test_damage(void) {
    for (int i = 0; i < THROWERS; i++) {
        struct game game = quiet_game(HUMANITIES);
        game.throwers[i].rest = REST_STEPS;
        int cycle = REST_STEPS + throw_steps(i);
        for (int step = 0; step < 3 * cycle; step++)
            play_keys(&game, "1");
        CHECK(game.player.life == PLAYER_LIFE - 3 * (i == BOSS ? 2 : 1));
        CHECK(game.throwers[i].rest == REST_STEPS);
    }
}

// The ball of a student who fell comes from the boss, takes as long as before and still takes 1 of life.
static void test_boss_throws_for_the_fallen(void) {
    struct game game = quiet_game(EXACT_SCIENCES);
    game.throwers[0].life = 0;
    game.throwers[0].rest = 1;
    play_keys(&game, "1");
    const struct thrower *fallen = &game.throwers[0];
    CHECK(fallen->from_boss && same_point(fallen->ball.from, game.throwers[BOSS].at));
    CHECK(fallen->ball.steps == 45);
    play_keys(&game, "45");
    CHECK(game.player.life == PLAYER_LIFE - 1);
}

// No life goes below zero, not even when the damage is larger than what is left.
static void test_life_stops_at_zero(void) {
    CHECK(hurt(10, 1) == 9 && hurt(2, 2) == 0 && hurt(1, 2) == 0 && hurt(0, 1) == 0);
    struct game game = quiet_game(EXACT_SCIENCES);
    game.player.life = 1;
    game.throwers[BOSS].rest = 1;
    play_keys(&game, "61");
    CHECK(game.player.life == 0 && game.outcome == LOST);
}

// If the player and the boss fall in the same step, the player loses: lunch is for those who are standing.
// One step earlier or later, the first to fall decides.
static void test_fall_in_the_same_step(void) {
    struct game start = quiet_game(EXACT_SCIENCES);
    knock_down_students(&start);
    start.throwers[BOSS].life = 1;
    start.player.life = 1;
    struct game shot = start;
    while (shot.throwers[BOSS].life > 0)
        play_keys(&shot, "e1");
    struct game ball = start;
    ball.throwers[BOSS].rest = 1;
    while (ball.player.life > 0)
        play_keys(&ball, "1");
    for (int late = -1; late <= 1; late++) { // how many steps after the shot the ball of the boss arrives
        struct game game = start;
        game.throwers[BOSS].rest = FOREVER;
        play_keys(&game, "100"); // the shot is fired later than the ball is thrown
        game.throwers[BOSS].rest = 1;
        int wait = ball.steps - shot.steps - late;
        for (int i = 0; i < wait; i++)
            play_keys(&game, "1");
        while (game.outcome == IN_PROGRESS)
            play_keys(&game, "e1");
        CHECK(game.outcome == (late == 1 ? WON : LOST));
        CHECK((game.throwers[BOSS].life == 0) == (late >= 0));
        CHECK((game.player.life == 0) == (late <= 0));
    }
}

// Two rectangles that only share an edge do not touch.
static void test_touching(void) {
    struct point origin = {100, 100};
    CHECK(touches(origin, PLAYER_SIZE, (struct point){115, 100}, PROJECTILE_SIZE));
    CHECK(!touches(origin, PLAYER_SIZE, (struct point){116, 100}, PROJECTILE_SIZE));
    CHECK(!touches(origin, PLAYER_SIZE, (struct point){84, 100}, PROJECTILE_SIZE));
    CHECK(touches(origin, PLAYER_SIZE, (struct point){100, 123}, PROJECTILE_SIZE));
    CHECK(!touches(origin, PLAYER_SIZE, (struct point){100, 76}, PROJECTILE_SIZE));
}

// Going up and down with a finger on the trigger wins with both courses, always with the same score.
static void test_winning_keys(void) {
    struct game game = new_game(EXACT_SCIENCES);
    play_keys(&game, "we5");
    while (game.outcome == IN_PROGRESS)
        play_keys(&game, "se40 we40");
    CHECK(game.outcome == WON && game.steps == 1766 && game.player.life == 9 && game.hits == 30);
    CHECK(score(&game) == 30 * 10 + 9 * 20 + (120 - 58) * 2 && score(&game) == 604);

    game = new_game(HUMANITIES);
    play_keys(&game, "we18");
    while (game.outcome == IN_PROGRESS)
        play_keys(&game, "se40 we40");
    CHECK(game.outcome == WON && game.steps == 2336 && game.player.life == 6 && game.hits == 30);
    CHECK(score(&game) == 30 * 10 + 6 * 20 + (120 - 77) * 2 && score(&game) == 506);
}

// A player who stands still loses with both courses, and a match that is over does not change any more.
static void test_losing_keys(void) {
    for (int course = 0; course < 2; course++) {
        struct game game = new_game(course);
        play_keys(&game, "e300");
        CHECK(game.outcome == LOST && game.steps == 160 && game.player.life == 0);
        CHECK(game.hits == 0 && score(&game) == 0); // every shot stopped at the boss
        struct game later = game;
        play_keys(&later, "we50");
        later.player.direction = game.player.direction;
        CHECK(same_game(&later, &game));
    }
}

// After the lunch break there is no bonus for time, and never a negative one.
static void test_slow_victory(void) {
    struct game game = quiet_game(EXACT_SCIENCES);
    knock_down_students(&game);
    game.throwers[BOSS].life = 1;
    play_keys(&game, "4000 e30");
    CHECK(game.outcome == WON && score(&game) == 10 + PLAYER_LIFE * 20);
}

// The pilot wins with both courses, and playing the same match again gives the same match.
static void test_pilot(void) {
    for (int course = 0; course < 2; course++) {
        struct game game = new_game(course), again = new_game(course);
        while (game.outcome == IN_PROGRESS && game.steps < 10000) {
            command_game(&game, pilot(&game));
            command_game(&again, pilot(&again));
            step_game(&game);
            step_game(&again);
        }
        CHECK(game.outcome == WON && same_game(&game, &again));
    }
}

// A small generator of numbers, so that every run of the tests plays the same matches.
static unsigned next_number(unsigned *state) {
    *state = *state * 1103515245u + 12345u;
    return *state >> 16 & 0x7FFF;
}

static bool is_inside(struct point at) {
    return at.x >= DESKS + PLAYER_SIZE.width / 2 && at.x <= FIELD_WIDTH - PLAYER_SIZE.width / 2 &&
           at.y >= PLAYER_SIZE.height / 2 && at.y <= FIELD_HEIGHT - PLAYER_SIZE.height / 2;
}

// What has to be true after any step of any match.
static bool is_consistent(const struct game *before, const struct game *after) {
    int lost = 0, taken = before->player.life - after->player.life;
    for (int i = 0; i < THROWERS; i++) {
        int full = i == BOSS ? BOSS_LIFE : STUDENT_LIFE, life = after->throwers[i].life;
        if (life < 0 || life > before->throwers[i].life)
            return false;
        lost += full - life;
    }
    if (is_boss_shielded(before) && after->throwers[BOSS].life != BOSS_LIFE)
        return false;
    return lost == after->hits && after->hits - before->hits <= 1 && taken >= 0 && taken <= 6 &&
           after->player.life >= 0 && is_inside(after->player.at) &&
           (after->outcome == LOST) == (after->player.life == 0) &&
           (after->outcome == WON) == (after->player.life > 0 && after->throwers[BOSS].life == 0);
}

// In 200 matches played with random keys, the rules hold at every step.
static void test_random_keys(void) {
    unsigned state = 2016;
    int broken = 0, won = 0, lost = 0;
    for (int match = 0; match < 200; match++) {
        struct game game = new_game(match % 2);
        game.player.life = match % 4 < 2 ? PLAYER_LIFE : 1000; // the long matches reach the boss
        while (game.outcome == IN_PROGRESS && game.steps < 20000) {
            struct game before = game;
            if (next_number(&state) % 8 == 0)
                command_game(&game, (enum command)(next_number(&state) % (FIRE + 1)));
            command_game(&game, next_number(&state) % 2 ? FIRE : NOTHING);
            step_game(&game);
            broken += !is_consistent(&before, &game);
        }
        won += game.outcome == WON;
        lost += game.outcome == LOST;
    }
    CHECK(broken == 0);
    CHECK(won + lost == 200 && won > 50 && lost > 50);
}

int main(void) {
    test_walking();
    test_walls();
    test_shot_out_of_the_field();
    test_one_shot_one_hit();
    test_shielded_boss();
    test_fallen_student_is_not_a_target();
    test_throws();
    test_damage();
    test_boss_throws_for_the_fallen();
    test_life_stops_at_zero();
    test_fall_in_the_same_step();
    test_touching();
    test_winning_keys();
    test_losing_keys();
    test_slow_victory();
    test_pilot();
    test_random_keys();
    return report("rules");
}
