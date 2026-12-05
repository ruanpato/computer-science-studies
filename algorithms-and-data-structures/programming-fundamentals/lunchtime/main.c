// The options of the command line.
#define _XOPEN_SOURCE 700 // nl_langinfo()
#include "demo.h"
#include "terminal.h"
#include <langinfo.h>
#include <locale.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void print_help(void) {
    printf("LunchTime: get past four students and the boss to have lunch.\n"
           "\n"
           "Usage: lunchtime [options]\n"
           "  --demo        play by itself and print some screens, without a terminal\n"
           "  --ascii       draw only with ASCII characters; also when the locale is not UTF-8\n"
           "  --no-color    no colours; also with the NO_COLOR variable\n"
           "  --help        this text\n"
           "\n"
           "Keys of a match:\n"
           "  arrows, WASD  walk that way until another key, a wall or the space bar\n"
           "  space         stop\n"
           "  E, H          shoot to the left, once a second\n"
           "  P             pause\n"
           "  Q             leave the match, and then the game\n"
           "\n"
           "The game is in Portuguese and needs a window of 80 columns by 24 rows.\n");
}

int main(int argc, char *argv[]) {
    const char *no_colour = getenv("NO_COLOR");
    struct look look = {.colour = no_colour == NULL || *no_colour == '\0'};
    bool demo = false;
    setlocale(LC_CTYPE, "");
    look.ascii = strcmp(nl_langinfo(CODESET), "UTF-8") != 0;
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--demo") == 0) {
            demo = true;
        } else if (strcmp(argv[i], "--ascii") == 0) {
            look.ascii = true;
        } else if (strcmp(argv[i], "--no-color") == 0) {
            look.colour = false;
        } else if (strcmp(argv[i], "--help") == 0 || strcmp(argv[i], "-h") == 0) {
            print_help();
            return 0;
        } else {
            fprintf(stderr, "lunchtime: there is no option '%s'. --help shows the ones there are.\n",
                    argv[i]);
            return 2;
        }
    }
    return demo ? play_demo(look.ascii) : play_in_terminal(look);
}
