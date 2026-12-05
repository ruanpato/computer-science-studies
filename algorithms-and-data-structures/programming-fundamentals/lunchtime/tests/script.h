// Matches written as keys. "we5 s10 3" holds W and E for 5 steps, then S for 10, and then nothing for 3.
#ifndef SCRIPT_H
#define SCRIPT_H

#include "rules.h"
#include <ctype.h>
#include <stdlib.h>

static enum command command_of(char key) {
    switch (key) {
    case 'w':
        return GO_UP;
    case 's':
        return GO_DOWN;
    case 'a':
        return GO_LEFT;
    case 'd':
        return GO_RIGHT;
    case 'x':
        return STOP;
    case 'e':
        return FIRE;
    default:
        return NOTHING;
    }
}

static void play_keys(struct game *game, const char *script) {
    while (*script != '\0') {
        const char *keys = script;
        while (isalpha((unsigned char)*script))
            script++;
        int key_count = (int)(script - keys);
        char *end;
        long steps = strtol(script, &end, 10);
        for (long i = 0; i < steps; i++) {
            for (int k = 0; k < key_count; k++)
                command_game(game, command_of(keys[k]));
            step_game(game);
        }
        script = end + (*end == ' ');
    }
}

#endif
