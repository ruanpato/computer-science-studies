#include "rules.h"
#include <stdlib.h>

const struct size PLAYER_SIZE = {24, 40}, STUDENT_SIZE = {24, 40}, BOSS_SIZE = {40, 60},
                  PROJECTILE_SIZE = {8, 8};

static const struct point SEATS[THROWERS] = {{120, 60}, {120, 140}, {120, 220}, {120, 300}, {36, 180}};

// ---------------------------------------------------------------- numbers

int player_speed(enum course course) {
    return course == EXACT_SCIENCES ? 8 : 11;
}

int throw_steps(int thrower) {
    static const int steps[THROWERS] = {45, 50, 51, 40, 60}; // 1.5, 1.67, 1.7, 1.33 and 2 seconds
    return steps[thrower];
}

int throw_damage(int thrower) {
    return thrower == BOSS ? 2 : 1;
}

int hurt(int life, int damage) {
    return life > damage ? life - damage : 0;
}

static int clamp(int value, int low, int high) {
    return value < low ? low : value > high ? high : value;
}

int score(const struct game *game) {
    int points = game->hits * POINTS_PER_HIT;
    if (game->outcome == WON) {
        int seconds_left = LUNCH_BREAK - game->steps / STEPS_PER_SECOND;
        points += game->player.life * POINTS_PER_LIFE;
        points += seconds_left > 0 ? seconds_left * POINTS_PER_SECOND : 0;
    }
    return points;
}

// ---------------------------------------------------------------- questions

int standing_students(const struct game *game) {
    int count = 0;
    for (int i = 0; i < STUDENTS; i++)
        count += game->throwers[i].life > 0;
    return count;
}

bool is_boss_shielded(const struct game *game) {
    return standing_students(game) > 0;
}

// Two rectangles, given by their centres, touch when they are close on both axes.
bool touches(struct point a, struct size size_a, struct point b, struct size size_b) {
    return 2 * abs(a.x - b.x) < size_a.width + size_b.width &&
           2 * abs(a.y - b.y) < size_a.height + size_b.height;
}

// ---------------------------------------------------------------- flights

static struct flight launch(struct point from, struct point to, int steps) {
    return (struct flight){.flying = true, .from = from, .to = to, .at = from, .steps = steps};
}

static void fly(struct flight *flight) {
    flight->step++;
    flight->at.x = flight->from.x + (flight->to.x - flight->from.x) * flight->step / flight->steps;
    flight->at.y = flight->from.y + (flight->to.y - flight->from.y) * flight->step / flight->steps;
}

static void tell(struct game *game, enum event event) {
    game->event = event;
    game->event_step = game->steps;
}

// ---------------------------------------------------------------- the player

struct game new_game(enum course course) {
    struct game game = {.course = course};
    game.player = (struct player){.at = {432, 180}, .direction = STOP, .life = PLAYER_LIFE};
    for (int i = 0; i < THROWERS; i++)
        game.throwers[i] = (struct thrower){
            .at = SEATS[i], .life = i == BOSS ? BOSS_LIFE : STUDENT_LIFE, .rest = REST_STEPS};
    return game;
}

void command_game(struct game *game, enum command command) {
    if (command == FIRE)
        game->trigger = true;
    else if (command != NOTHING)
        game->player.direction = command;
}

static void walk(struct player *player, int speed) {
    struct point next = player->at;
    switch (player->direction) {
    case GO_UP:
        next.y -= speed;
        break;
    case GO_DOWN:
        next.y += speed;
        break;
    case GO_LEFT:
        next.x -= speed;
        break;
    case GO_RIGHT:
        next.x += speed;
        break;
    default:
        return;
    }
    player->at.x = clamp(next.x, DESKS + PLAYER_SIZE.width / 2, FIELD_WIDTH - PLAYER_SIZE.width / 2);
    player->at.y = clamp(next.y, PLAYER_SIZE.height / 2, FIELD_HEIGHT - PLAYER_SIZE.height / 2);
    if (player->at.x != next.x || player->at.y != next.y)
        player->direction = STOP; // a wall
}

static void pull_trigger(struct game *game) {
    if (game->reload > 0)
        game->reload--;
    if (game->trigger && game->reload == 0) {
        struct point hand = {game->player.at.x - PLAYER_SIZE.width / 2, game->player.at.y};
        game->shot = launch(hand, (struct point){0, hand.y}, SHOT_STEPS);
        game->reload = SHOT_STEPS;
    }
    game->trigger = false;
}

// What the shot reached: a student who is still up, the boss, or nobody (-1).
static int find_target(const struct game *game) {
    for (int i = 0; i < STUDENTS; i++)
        if (game->throwers[i].life > 0 &&
            touches(game->shot.at, PROJECTILE_SIZE, game->throwers[i].at, STUDENT_SIZE))
            return i;
    return touches(game->shot.at, PROJECTILE_SIZE, game->throwers[BOSS].at, BOSS_SIZE) ? BOSS : -1;
}

static void move_shot(struct game *game) {
    if (!game->shot.flying)
        return;
    fly(&game->shot);
    int target = find_target(game);
    if (target == -1) {
        game->shot.flying = game->shot.step < game->shot.steps;
        return;
    }
    game->shot.flying = false;
    if (target == BOSS && is_boss_shielded(game)) {
        tell(game, BOSS_SHIELDED);
        return;
    }
    struct thrower *victim = &game->throwers[target];
    victim->life = hurt(victim->life, 1);
    game->hits++;
    tell(game, target == BOSS ? BOSS_HURT : victim->life == 0 ? STUDENT_FELL : STUDENT_HURT);
}

// ---------------------------------------------------------------- the students and the boss

// The ball goes to the place where the player is now.
static void throw_ball(struct game *game, int i) {
    struct thrower *thrower = &game->throwers[i];
    thrower->from_boss = thrower->life == 0 || i == BOSS;
    struct point hand = game->throwers[thrower->from_boss ? BOSS : i].at;
    thrower->ball = launch(hand, game->player.at, throw_steps(i));
}

static void move_thrower(struct game *game, int i) {
    struct thrower *thrower = &game->throwers[i];
    struct flight *ball = &thrower->ball;
    if (!ball->flying) {
        if (--thrower->rest == 0)
            throw_ball(game, i);
        return;
    }
    fly(ball);
    bool hit = touches(ball->at, PROJECTILE_SIZE, game->player.at, PLAYER_SIZE);
    if (hit) {
        game->player.life = hurt(game->player.life, throw_damage(i));
        tell(game, PLAYER_HURT);
    }
    if (hit || ball->step == ball->steps) {
        ball->flying = false;
        thrower->rest = REST_STEPS + ball->steps - ball->step; // a hit does not bring the next throw forward
    }
}

// ---------------------------------------------------------------- the match

// The player has to be standing to have lunch: if both fall in the same step, the player loses.
static enum outcome decide(const struct game *game) {
    if (game->player.life == 0)
        return LOST;
    return game->throwers[BOSS].life == 0 ? WON : IN_PROGRESS;
}

void step_game(struct game *game) {
    if (game->outcome != IN_PROGRESS)
        return;
    game->steps++;
    walk(&game->player, player_speed(game->course));
    pull_trigger(game);
    move_shot(game);
    for (int i = 0; i < THROWERS; i++)
        move_thrower(game, i);
    game->outcome = decide(game);
}
