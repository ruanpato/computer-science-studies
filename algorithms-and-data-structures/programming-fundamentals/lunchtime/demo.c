#include "demo.h"
#include "scene.h"
#include <stdio.h>

#define LONGEST_MATCH (5 * 60 * STEPS_PER_SECOND)

static void show(const struct session *session, bool ascii, const char *caption) {
    static int number;
    struct scene scene = draw_session(session);
    char text[ROW_SIZE];
    printf("\n== %d. %s\n\n", ++number, caption);
    for (int row = 0; row < SCENE_ROWS; row++) {
        write_row(&scene, row, ascii, text);
        printf("%s\n", text);
    }
}

static void steps(struct session *session, int count) {
    for (int i = 0; i < count; i++)
        step_session(session);
}

static bool expect(bool condition, const char *what) {
    if (!condition)
        fprintf(stderr, "error: %s\n", what);
    return condition;
}

// The match that the pilot wins, with a screen at each turn of it.
static bool show_victory(struct session *session, bool ascii) {
    const struct game *game = &session->game;
    press_key(session, KEY_OF_WATCH);
    steps(session, STEPS_PER_SECOND);
    show(session, ascii,
         "The countdown. The pilot, a player made of code, has the sciences side of the queue.");
    steps(session, 2 * STEPS_PER_SECOND);
    int up = STUDENTS;
    bool shot_at_boss = false;
    while (session->phase == PLAYING && game->steps < LONGEST_MATCH) {
        step_session(session);
        if (game->steps == 50)
            show(session, ascii,
                 "Paper balls fly to where the player was; the player is already somewhere else.");
        if (standing_students(game) < up) {
            up = standing_students(game);
            if (up == STUDENTS - 1)
                show(session, ascii,
                     "The first student fell. From now on the boss throws in that student's place.");
            if (up == 0)
                show(session, ascii, "Nobody protects the boss any more, and every ball comes from there.");
        }
        if (!shot_at_boss && game->throwers[BOSS].life == BOSS_LIFE / 2) {
            shot_at_boss = true;
            show(session, ascii, "Half of the way to the beans.");
        }
    }
    show(session, ascii, "The boss fell. The score adds the hits, the life that was left and the time.");
    return expect(game->outcome == WON, "the pilot did not win") &&
           expect(game->hits == STUDENTS * STUDENT_LIFE + BOSS_LIFE,
                  "the hits do not add up to all the lives");
}

// The match of somebody who shoots once and stays there.
static bool show_defeat(struct session *session, bool ascii) {
    const struct game *game = &session->game;
    press_key(session, KEY_OF_CONFIRM);
    press_key(session, KEY_OF_RIGHT);
    show(session, ascii, "The other side of the queue: faster, with books for shots and another boss.");
    press_key(session, KEY_OF_CONFIRM);
    steps(session, COUNTDOWN * STEPS_PER_SECOND);
    press_key(session, KEY_OF_FIRE);
    while (game->event != BOSS_SHIELDED && game->steps < LONGEST_MATCH)
        step_session(session);
    show(session, ascii, "A shot between two students reaches the boss, who loses nothing while they stand.");
    if (!expect(game->throwers[BOSS].life == BOSS_LIFE, "the boss lost life behind the students"))
        return false;
    while (session->phase == PLAYING && game->steps < LONGEST_MATCH)
        step_session(session);
    show(session, ascii, "Standing still is the fastest way to miss lunch.");
    return expect(game->outcome == LOST, "a player who stands still did not lose");
}

int play_demo(bool ascii) {
    struct session session = new_session();
    printf("LunchTime, played by itself. The screens are in Portuguese, like the game; this text says what "
           "they show.\n");
    steps(&session, OPENING_STEPS);
    show(&session, ascii, "The second screen of the opening. Any key skips it.");
    press_key(&session, KEY_OF_CONFIRM);
    show(&session, ascii, "The choice: sciences, slower, or humanities, faster.");
    if (!show_victory(&session, ascii) || !show_defeat(&session, ascii))
        return 1;
    printf("\nThe demo is over. The README of the work says how to play.\n");
    return 0;
}
