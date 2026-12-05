#include "session.h"
#include "pilot.h"

static void enter(struct session *session, enum phase phase) {
    session->phase = phase;
    session->steps = 0;
}

struct session new_session(void) {
    return (struct session){.phase = OPENING, .game = new_game(EXACT_SCIENCES)};
}

int opening_screen(const struct session *session) {
    return session->steps / OPENING_STEPS;
}

int countdown_number(const struct session *session) {
    return COUNTDOWN - session->steps / STEPS_PER_SECOND;
}

static void start_match(struct session *session, enum course course, bool watching) {
    session->course = course;
    session->watching = watching;
    session->game = new_game(course);
    session->new_best = false;
    enter(session, READY);
}

static void press_in_choice(struct session *session, enum key key) {
    switch (key) {
    case KEY_OF_UP:
    case KEY_OF_DOWN:
    case KEY_OF_LEFT:
    case KEY_OF_RIGHT:
        session->course = session->course == EXACT_SCIENCES ? HUMANITIES : EXACT_SCIENCES;
        break;
    case KEY_OF_FIRST:
        start_match(session, EXACT_SCIENCES, false);
        break;
    case KEY_OF_SECOND:
        start_match(session, HUMANITIES, false);
        break;
    case KEY_OF_CONFIRM:
    case KEY_OF_WATCH:
        start_match(session, session->course, key == KEY_OF_WATCH);
        break;
    case KEY_OF_QUIT:
        enter(session, CLOSED);
        break;
    default:
        break;
    }
}

static void press_in_match(struct session *session, enum key key) {
    static const enum command commands[ANY_OTHER_KEY + 1] = {
        [KEY_OF_UP] = GO_UP,       [KEY_OF_DOWN] = GO_DOWN, [KEY_OF_LEFT] = GO_LEFT,
        [KEY_OF_RIGHT] = GO_RIGHT, [KEY_OF_STOP] = STOP,    [KEY_OF_FIRE] = FIRE,
    };
    if (key == KEY_OF_PAUSE)
        enter(session, PAUSED);
    else if (key == KEY_OF_QUIT)
        enter(session, CHOICE);
    else if (!session->watching)
        command_game(&session->game, commands[key]);
}

void press_key(struct session *session, enum key key) {
    switch (session->phase) {
    case OPENING:
        enter(session, key == KEY_OF_QUIT ? CLOSED : CHOICE);
        break;
    case CHOICE:
        press_in_choice(session, key);
        break;
    case READY:
        if (key == KEY_OF_QUIT)
            enter(session, CHOICE);
        break;
    case PLAYING:
        press_in_match(session, key);
        break;
    case PAUSED:
        enter(session, key == KEY_OF_QUIT ? CHOICE : PLAYING);
        break;
    case OVER:
        if (key == KEY_OF_QUIT)
            enter(session, CLOSED);
        else if (key == KEY_OF_CONFIRM)
            enter(session, CHOICE);
        break;
    case CLOSED:
        break;
    }
}

static void finish_match(struct session *session) {
    int points = score(&session->game);
    if (!session->watching && points > session->best[session->course]) {
        session->best[session->course] = points;
        session->new_best = true;
    }
    enter(session, OVER);
}

void step_session(struct session *session) {
    session->steps++;
    if (session->phase == OPENING && opening_screen(session) == OPENING_SCREENS) {
        enter(session, CHOICE);
    } else if (session->phase == READY && countdown_number(session) == 0) {
        enter(session, PLAYING);
    } else if (session->phase == PLAYING) {
        if (session->watching)
            command_game(&session->game, pilot(&session->game));
        step_game(&session->game);
        if (session->game.outcome != IN_PROGRESS)
            finish_match(session);
    }
}

void pause_session(struct session *session) {
    if (session->phase == PLAYING)
        enter(session, PAUSED);
}
