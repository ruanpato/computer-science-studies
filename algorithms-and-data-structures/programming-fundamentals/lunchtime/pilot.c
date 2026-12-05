#include "pilot.h"
#include <limits.h>
#include <stdlib.h>

#define LOOK_AHEAD 24 // steps
#define AIM 16        // how far from the line of the target a shot still goes

// The line of the standing student who is nearest to the player, or the one of the boss.
static int target_line(const struct game *game) {
    int best = game->throwers[BOSS].at.y, distance = INT_MAX;
    for (int i = 0; i < STUDENTS; i++) {
        int y = game->throwers[i].at.y;
        if (game->throwers[i].life > 0 && abs(y - game->player.at.y) < distance) {
            best = y;
            distance = abs(y - game->player.at.y);
        }
    }
    return best;
}

// How bad the near future is when the player does this: life lost counts first, then how far from the line
// the player stays on the way.
static int cost(struct game game, enum command command, int line) {
    int life = game.player.life, nearest = FIELD_HEIGHT;
    command_game(&game, command);
    for (int i = 0; i < LOOK_AHEAD; i++) {
        step_game(&game);
        int distance = abs(game.player.at.y - line);
        nearest = distance < nearest ? distance : nearest;
    }
    return (life - game.player.life) * FIELD_HEIGHT + nearest;
}

enum command pilot(const struct game *game) {
    int line = target_line(game);
    if (game->reload <= 1 && abs(game->player.at.y - line) <= AIM)
        return FIRE;
    enum command best = STOP;
    int lowest = cost(*game, STOP, line);
    for (enum command command = GO_UP; command <= GO_RIGHT; command++) {
        int this_cost = cost(*game, command, line);
        if (this_cost < lowest) {
            best = command;
            lowest = this_cost;
        }
    }
    return best;
}
