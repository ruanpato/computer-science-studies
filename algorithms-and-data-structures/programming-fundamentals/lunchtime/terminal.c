#define _XOPEN_SOURCE 700 // sigaction(), clock_gettime(), poll() and SIGWINCH
#include "terminal.h"
#include "frame_clock.h"
#include "scene.h"
#include <curses.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <term.h>
#include <time.h>
#include <unistd.h>

static const int ENDING_SIGNALS[] = {SIGINT, SIGTERM, SIGHUP, SIGQUIT};
#define ENDING_SIGNAL_COUNT (sizeof ENDING_SIGNALS / sizeof ENDING_SIGNALS[0])

static volatile sig_atomic_t caught_signal;

static void catch_signal(int signal) {
    caught_signal = signal;
}

// The loop looks at caught_signal, leaves in the normal way and puts the terminal back.
static void watch_signals(void) {
    struct sigaction action = {.sa_handler = catch_signal};
    sigemptyset(&action.sa_mask);
    for (size_t i = 0; i < ENDING_SIGNAL_COUNT; i++)
        sigaction(ENDING_SIGNALS[i], &action, NULL);
}

static long long now(void) {
    struct timespec time;
    clock_gettime(CLOCK_MONOTONIC, &time);
    return time.tv_sec * 1000000LL + time.tv_nsec / 1000;
}

// ---------------------------------------------------------------- opening the terminal

// Says what is wrong with the terminal and what to do, or returns true.
static bool is_terminal_usable(void) {
    const char *name = getenv("TERM");
    int status;
    if (!isatty(STDIN_FILENO) || !isatty(STDOUT_FILENO)) {
        fprintf(stderr, "lunchtime: the game needs a terminal for the keyboard and for the screen.\n"
                        "Run it without pipes, or use --demo, which only prints.\n");
        return false;
    }
    if (name == NULL || *name == '\0') {
        fprintf(stderr, "lunchtime: the TERM variable is empty, so the type of the terminal is not known.\n"
                        "Try TERM=xterm-256color, or --demo, which only prints.\n");
        return false;
    }
    if (setupterm(NULL, STDOUT_FILENO, &status) != OK || tigetstr("cup") == NULL ||
        tigetstr("cup") == (char *)-1) {
        fprintf(stderr,
                "lunchtime: a terminal of the type '%s' cannot be drawn on.\n"
                "Try TERM=xterm-256color, or --demo, which only prints.\n",
                name);
        return false;
    }
    return true;
}

static void start_colours(void) {
    static const short colours[TINTS] = {
        [RED] = COLOR_RED, [GREEN] = COLOR_GREEN, [YELLOW] = COLOR_YELLOW, [CYAN] = COLOR_CYAN};
    start_color();
    use_default_colors();
    for (short tint = RED; tint < TINTS; tint++)
        init_pair(tint, colours[tint], -1);
}

static void open_screen(void) {
    cbreak();
    noecho();
    nonl(); // Enter is '\r'
    keypad(stdscr, TRUE);
    nodelay(stdscr, TRUE);
    set_escdelay(25);
    curs_set(0);
}

// ---------------------------------------------------------------- drawing

static attr_t attributes(enum tint tint, bool colour) {
    if (tint == PLAIN)
        return A_NORMAL;
    if (tint == STRONG)
        return A_BOLD;
    if (tint == GREY)
        return A_DIM;
    return colour ? A_BOLD | (attr_t)COLOR_PAIR(tint) : A_BOLD;
}

static bool is_screen_too_small(void) {
    return LINES < SCENE_ROWS || COLS < SCENE_COLUMNS;
}

static void draw_too_small(void) {
    char texts[3][64];
    snprintf(texts[0], sizeof texts[0], "Janela pequena: %dx%d", COLS, LINES);
    snprintf(texts[1], sizeof texts[1], "Aumente para %dx%d", SCENE_COLUMNS, SCENE_ROWS);
    snprintf(texts[2], sizeof texts[2], "ou Q para sair.");
    for (int i = 0; i < 3 && i < LINES; i++)
        mvaddnstr(i, 0, texts[i], COLS);
}

static void draw(const struct session *session, struct look look) {
    erase();
    if (is_screen_too_small()) {
        draw_too_small();
    } else {
        struct scene scene = draw_session(session);
        int top = (LINES - SCENE_ROWS) / 2, left = (COLS - SCENE_COLUMNS) / 2;
        for (int row = 0; row < SCENE_ROWS; row++)
            for (int column = 0; column < SCENE_COLUMNS; column++) {
                struct cell cell = scene.cells[row][column];
                if (cell.glyph == ' ')
                    continue;
                char text[GLYPH_SIZE];
                write_glyph(cell.glyph, look.ascii, text);
                attrset(attributes(cell.tint, look.colour));
                mvaddstr(top + row, left + column, text);
            }
        attrset(A_NORMAL);
    }
    refresh();
}

// ---------------------------------------------------------------- the keyboard and the loop

static enum key translate(int key) {
    switch (key) {
    case KEY_UP:
    case 'w':
    case 'W':
        return KEY_OF_UP;
    case KEY_DOWN:
    case 's':
    case 'S':
        return KEY_OF_DOWN;
    case KEY_LEFT:
    case 'a':
    case 'A':
        return KEY_OF_LEFT;
    case KEY_RIGHT:
    case 'd':
    case 'D':
        return KEY_OF_RIGHT;
    case ' ':
        return KEY_OF_STOP;
    case 'e':
    case 'E':
    case 'h':
    case 'H':
        return KEY_OF_FIRE;
    case 'p':
    case 'P':
        return KEY_OF_PAUSE;
    case '\r':
    case '\n':
    case KEY_ENTER:
        return KEY_OF_CONFIRM;
    case 'v':
    case 'V':
        return KEY_OF_WATCH;
    case '1':
        return KEY_OF_FIRST;
    case '2':
        return KEY_OF_SECOND;
    case 'q':
    case 'Q':
        return KEY_OF_QUIT;
    default:
        return ANY_OTHER_KEY;
    }
}

// Passes on every key that is waiting. With a window that is too small, only Q counts.
static void read_keys(struct session *session) {
    for (int key = getch(); key != ERR; key = getch()) {
        if (key == KEY_RESIZE)
            clear();
        else if (!is_screen_too_small())
            press_key(session, translate(key));
        else if (translate(key) == KEY_OF_QUIT)
            session->phase = CLOSED;
    }
    if (is_screen_too_small())
        pause_session(session);
}

// Waits for a key or for the time of the next step. Returns false when there is no keyboard any more.
static bool wait_for_key(long long microseconds) {
    struct pollfd keyboard = {.fd = STDIN_FILENO, .events = POLLIN};
    int ready = poll(&keyboard, 1, (int)((microseconds + 999) / 1000));
    return ready <= 0 || (keyboard.revents & POLLIN);
}

static void play(struct look look) {
    struct session session = new_session();
    struct frame_clock clock = start_clock(now());
    bool keyboard = true;
    while (session.phase != CLOSED && keyboard && caught_signal == 0) {
        read_keys(&session);
        for (int steps = due_steps(&clock, now()); steps > 0; steps--)
            if (!is_screen_too_small())
                step_session(&session);
        draw(&session, look);
        keyboard = wait_for_key(time_to_next_step(&clock, now()));
    }
}

int play_in_terminal(struct look look) {
    if (!is_terminal_usable())
        return 2;
    SCREEN *screen = newterm(NULL, stdout, stdin);
    if (screen == NULL) {
        fprintf(stderr, "lunchtime: the terminal did not open.\n");
        return 2;
    }
    watch_signals();
    open_screen();
    look.colour = look.colour && has_colors();
    if (look.colour)
        start_colours();
    play(look);
    endwin();
    delscreen(screen);
    if (caught_signal != 0) {
        signal(caught_signal, SIG_DFL);
        raise(caught_signal);
    }
    return 0;
}
