// The session, the screens and the clock, without a terminal: each test says in one sentence what it shows.
#include "../../tests/check.h"
#include "frame_clock.h"
#include "scene.h"
#include <string.h>

static void steps(struct session *session, int count) {
    for (int i = 0; i < count; i++)
        step_session(session);
}

// A session whose match has just begun.
static struct session start(enum key course) {
    struct session session = new_session();
    press_key(&session, ANY_OTHER_KEY);
    press_key(&session, course);
    steps(&session, COUNTDOWN * STEPS_PER_SECOND);
    return session;
}

static bool shows(const struct session *session, const char *text) {
    struct scene scene = draw_session(session);
    char row[ROW_SIZE];
    for (int i = 0; i < SCENE_ROWS; i++) {
        write_row(&scene, i, false, row);
        if (strstr(row, text) != NULL)
            return true;
    }
    return false;
}

// ---------------------------------------------------------------- the session

// The opening has three screens of four seconds and gives way to the choice by itself; any key skips it.
static void test_opening(void) {
    struct session session = new_session();
    CHECK(shows(&session, "Ano-luz 12"));
    steps(&session, OPENING_STEPS);
    CHECK(opening_screen(&session) == 1 && shows(&session, "L U N C H T I M E"));
    steps(&session, OPENING_STEPS);
    CHECK(opening_screen(&session) == 2 && shows(&session, "Dizem que a fila"));
    steps(&session, OPENING_STEPS - 1);
    CHECK(session.phase == OPENING);
    steps(&session, 1);
    CHECK(session.phase == CHOICE);
    session = new_session();
    press_key(&session, KEY_OF_FIRE);
    CHECK(session.phase == CHOICE);
}

// The arrows and Enter, or the numbers, choose the course.
static void test_choice(void) {
    struct session session = new_session();
    press_key(&session, KEY_OF_CONFIRM);
    CHECK(shows(&session, "► 1. EXATAS"));
    press_key(&session, KEY_OF_RIGHT);
    CHECK(shows(&session, "► 2. HUMANAS"));
    steps(&session, 1000);
    CHECK(session.phase == CHOICE);
    press_key(&session, KEY_OF_CONFIRM);
    CHECK(session.phase == READY && session.game.course == HUMANITIES && !session.watching);
    session = start(KEY_OF_FIRST);
    CHECK(session.phase == PLAYING && session.game.course == EXACT_SCIENCES);
    session = start(KEY_OF_SECOND);
    CHECK(session.phase == PLAYING && session.game.course == HUMANITIES);
}

// The countdown says 3, 2 and 1, one second each, and the match begins only after it.
static void test_countdown(void) {
    struct session session = new_session();
    press_key(&session, ANY_OTHER_KEY);
    press_key(&session, KEY_OF_FIRST);
    CHECK(countdown_number(&session) == 3 && shows(&session, "│  3  │"));
    steps(&session, STEPS_PER_SECOND);
    CHECK(countdown_number(&session) == 2 && shows(&session, "│  2  │"));
    steps(&session, 2 * STEPS_PER_SECOND - 1);
    CHECK(session.phase == READY && countdown_number(&session) == 1 && session.game.steps == 0);
    steps(&session, 1);
    CHECK(session.phase == PLAYING && session.game.steps == 0);
}

// The pause stops everything, and any key continues from the same step.
static void test_pause(void) {
    struct session session = start(KEY_OF_FIRST);
    press_key(&session, KEY_OF_UP);
    steps(&session, 10);
    press_key(&session, KEY_OF_PAUSE);
    CHECK(session.phase == PAUSED && shows(&session, "PAUSA"));
    steps(&session, 1000);
    CHECK(session.game.steps == 10 && session.game.player.at.y == 100);
    press_key(&session, KEY_OF_DOWN); // this key only ends the pause
    steps(&session, 1);
    CHECK(session.phase == PLAYING && session.game.steps == 11 && session.game.player.at.y == 92);
    pause_session(&session);
    CHECK(session.phase == PAUSED);
    press_key(&session, KEY_OF_QUIT);
    CHECK(session.phase == CHOICE);
    pause_session(&session); // nothing to pause here
    CHECK(session.phase == CHOICE);
}

// Q leaves the match first and the game after that; from the opening and from the end it leaves the game.
static void test_quit(void) {
    struct session session = new_session();
    press_key(&session, KEY_OF_QUIT);
    CHECK(session.phase == CLOSED);
    session = start(KEY_OF_FIRST);
    press_key(&session, KEY_OF_QUIT);
    CHECK(session.phase == CHOICE);
    press_key(&session, KEY_OF_QUIT);
    CHECK(session.phase == CLOSED);
    session = start(KEY_OF_FIRST);
    steps(&session, 1000);
    CHECK(session.phase == OVER);
    press_key(&session, KEY_OF_QUIT);
    CHECK(session.phase == CLOSED);
}

// Plays the keys of the winning match of rules_test.c: up for 5 steps, then down and up, 40 steps each.
static void win(struct session *session) {
    press_key(session, KEY_OF_UP);
    for (int step = 0; session->phase == PLAYING; step++) {
        if (step >= 5 && (step - 5) % 40 == 0)
            press_key(session, (step - 5) / 40 % 2 == 0 ? KEY_OF_DOWN : KEY_OF_UP);
        press_key(session, KEY_OF_FIRE);
        step_session(session);
    }
}

// Keys from the opening to the end give the known score, and the best one of each course stays for the next
// match.
static void test_whole_session(void) {
    struct session session = start(KEY_OF_FIRST);
    win(&session);
    CHECK(session.phase == OVER && session.game.outcome == WON && score(&session.game) == 604);
    CHECK(session.new_best && session.best[EXACT_SCIENCES] == 604 && session.best[HUMANITIES] == 0);
    CHECK(shows(&session, "ALMOÇO GARANTIDO") && shows(&session, "Tempo: 0:58   Vida: 9   Acertos: 30"));
    CHECK(shows(&session, "Pontos: 604   (o melhor até agora)"));
    press_key(&session, KEY_OF_CONFIRM);
    CHECK(session.phase == CHOICE && shows(&session, "melhor: 604"));
    press_key(&session, KEY_OF_FIRST);
    steps(&session, 1000);
    CHECK(session.phase == OVER && shows(&session, "PERDEU O ALMOÇO"));
    CHECK(!session.new_best && session.best[EXACT_SCIENCES] == 604);
}

// The machine plays by itself, the keys of the match do nothing, and its score does not count as the best.
static void test_watching(void) {
    struct session session = new_session();
    press_key(&session, ANY_OTHER_KEY);
    press_key(&session, KEY_OF_WATCH);
    steps(&session, COUNTDOWN * STEPS_PER_SECOND);
    CHECK(session.watching && shows(&session, "a máquina joga"));
    while (session.phase == PLAYING) {
        press_key(&session, KEY_OF_RIGHT);
        step_session(&session);
    }
    CHECK(session.game.outcome == WON && session.best[EXACT_SCIENCES] == 0 && !session.new_best);
}

// ---------------------------------------------------------------- the screens

static enum tint tint_at(const struct session *session, int row, int column) {
    struct scene scene = draw_session(session);
    return scene.cells[row][column].tint;
}

// A student goes red with 2 of life and grey with none, and a defeat turns the whole classroom grey.
static void test_tints(void) {
    struct session session = start(KEY_OF_FIRST);
    int row = 3, column = 15; // the head of the first student
    CHECK(tint_at(&session, row, column) == PLAIN);
    session.game.throwers[0].life = 3;
    CHECK(tint_at(&session, row, column) == PLAIN);
    session.game.throwers[0].life = 2;
    CHECK(tint_at(&session, row, column) == RED);
    session.game.throwers[0].life = 0;
    CHECK(tint_at(&session, row + 1, column) == GREY && shows(&session, "caiu"));
    CHECK(tint_at(&session, 9, 54) == CYAN); // the player
    steps(&session, 1000);
    CHECK(session.game.outcome == LOST && tint_at(&session, 9, 54) == GREY);
}

// Each course has its shot and its boss, who throws something else than paper.
static void test_figures(void) {
    static const char *const shots[] = {"π", "≡"}, *const balls[] = {"☼", "¶"};
    static const char *const names[] = {"BÓSON", "PAUTA"};
    for (int course = 0; course < 2; course++) {
        struct session session = start(course == 0 ? KEY_OF_FIRST : KEY_OF_SECOND);
        CHECK(shows(&session, names[course]) && shows(&session, "com escolta"));
        CHECK(!shows(&session, shots[course]));
        press_key(&session, KEY_OF_FIRE);
        steps(&session, 5);
        CHECK(shows(&session, shots[course]) && !shows(&session, "○"));
        steps(&session, 35);
        CHECK(shows(&session, balls[course]) && shows(&session, "○"));
        for (int i = 0; i < STUDENTS; i++)
            session.game.throwers[i].life = 0;
        session.game.player.life = 1000;
        steps(&session, 200);
        CHECK(shows(&session, balls[course]) && !shows(&session, "○") && !shows(&session, "com escolta"));
    }
}

// Through whole sessions, the frame of the classroom is never broken, no text reaches the edge of the screen,
// and each character has a form in ASCII.
static void test_every_screen(void) {
    int unknown = 0, broken = 0, at_edge = 0, over = 0;
    for (int run = 0; run < 4; run++) {
        struct session session = new_session();
        for (int step = 0; step < 2000; step++) {
            struct scene scene = draw_session(&session);
            bool in_match = session.phase == PLAYING || session.phase == PAUSED;
            for (int row = 0; row < SCENE_ROWS; row++) {
                at_edge += scene.cells[row][SCENE_COLUMNS - 1].glyph != ' ';
                if (in_match && row >= 1 && row <= 18)
                    broken += scene.cells[row][0].glyph != 0x2502 || scene.cells[row][61].glyph != 0x2502;
                for (int column = 0; column < SCENE_COLUMNS; column++) {
                    char text[GLYPH_SIZE];
                    uint32_t glyph = scene.cells[row][column].glyph;
                    write_glyph(glyph, true, text);
                    unknown += strlen(text) != 1 || (*text == '?' && glyph != '?');
                }
            }
            if (session.phase == CHOICE && session.steps == 10)
                press_key(&session, run % 2 == 0 ? KEY_OF_LEFT : ANY_OTHER_KEY);
            if (session.phase == CHOICE && session.steps == 20)
                press_key(&session, run < 2 ? KEY_OF_WATCH : KEY_OF_CONFIRM);
            if (session.phase == PLAYING && step % 25 == 0)
                press_key(&session, (enum key)(step / 25 % 6)); // up, down, left, right, stop and fire
            if (session.phase == PLAYING && session.game.steps == 60)
                pause_session(&session);
            if (session.phase == PAUSED && session.steps == 5)
                press_key(&session, KEY_OF_FIRE);
            step_session(&session);
            over += session.phase == OVER && session.steps == 1;
        }
    }
    CHECK(unknown == 0);
    CHECK(broken == 0);
    CHECK(at_edge == 0);
    CHECK(over == 4);
}

// Text that does not fit is cut, and the ASCII form has no accents.
static void test_text(void) {
    struct session session = new_session();
    struct scene scene = draw_session(&session);
    char row[ROW_SIZE], glyph[GLYPH_SIZE];
    put_text(&scene, 0, 0, PLAIN, "Ação: π ≡ ☼ ¶ ○ █░");
    write_row(&scene, 0, true, row);
    CHECK(strcmp(row, "Acao: p # * % o #.") == 0);
    write_row(&scene, 0, false, row);
    CHECK(strcmp(row, "Ação: π ≡ ☼ ¶ ○ █░") == 0);
    put_text(&scene, 1, SCENE_COLUMNS - 3, PLAIN, "fila do refeitório");
    write_row(&scene, 1, false, row);
    CHECK(strlen(row) == SCENE_COLUMNS && strcmp(row + SCENE_COLUMNS - 3, "fil") == 0);
    put_text(&scene, SCENE_ROWS, 0, PLAIN, "outside");
    put_text(&scene, -1, 0, PLAIN, "outside");
    write_glyph(0x4E2D, true, glyph);
    CHECK(strcmp(glyph, "?") == 0);
}

// ---------------------------------------------------------------- the clock

// Whatever the rhythm of the calls, ten seconds have 300 steps.
static void test_clock(void) {
    for (int wait = 100; wait < 160000; wait = wait * 3 + 1) {
        long long now = 5000, end = now + 10000000;
        struct frame_clock clock = start_clock(now);
        int given = 0;
        for (; now < end; now += wait)
            given += due_steps(&clock, now);
        given += due_steps(&clock, end);
        CHECK(given == 300 && due_steps(&clock, end) == 0);
    }
}

// The wait until the next step ends exactly when that step is due.
static void test_next_step(void) {
    struct frame_clock clock = start_clock(0);
    long long now = 0;
    int wrong = 0;
    for (int i = 0; i < 1000; i++) {
        long long wait = time_to_next_step(&clock, now);
        wrong += wait <= 0 || wait > 33334;
        wrong += due_steps(&clock, now + wait - 1) != 0;
        now += wait;
        wrong += due_steps(&clock, now) != 1;
    }
    CHECK(wrong == 0 && now == 33333334);
}

// After a stop of a minute the game goes on from where it was, with a few steps and not with 1800.
static void test_long_stop(void) {
    struct frame_clock clock = start_clock(0);
    CHECK(due_steps(&clock, 60000000) == MOST_STEPS_AT_ONCE);
    CHECK(due_steps(&clock, 60000000) == 0);
    CHECK(due_steps(&clock, 60000000 + 33334) == 1);
}

int main(void) {
    test_opening();
    test_choice();
    test_countdown();
    test_pause();
    test_quit();
    test_whole_session();
    test_watching();
    test_tints();
    test_figures();
    test_every_screen();
    test_text();
    test_clock();
    test_next_step();
    test_long_stop();
    return report("screens");
}
