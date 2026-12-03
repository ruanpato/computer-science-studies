// What the programs that draw a scene have in common: the options for the picture, its name, its preview and
// the clock.
#ifndef CLI_H
#define CLI_H

#include "image.h"

enum { MAX_FRAMES = 1000, MAX_RUNS = 1000, MAX_SAMPLES = 8 };

typedef struct {
    const char *scene;  // the file to draw
    const char *output; // or NULL, for a name made from the one of the scene
    int width, height;
    int samples;     // on each side of a pixel
    int columns;     // of the preview; 0 for none
    bool colors;     // in the preview
    bool quiet;      // no numbers about the picture
    double orbit;    // how far the camera goes around its target, in degrees
    int frames;      // of a full turn; 0 for one picture
    int timing_runs; // 0 for no measure
} cli;

// The text about these options for the help of a program.
extern const char CLI_HELP[];

// The options before the command line is read: a picture of 640 by 400, and colours when the output is a
// terminal.
cli default_cli(void);

// Reads the option at `*at`, with its value, and moves `*at` to its last word. False when it is not one of
// these options; a value that is wrong ends the program with a message.
bool read_cli_option(cli *options, int count, char **words, int *at);

// The value of an option, which is the next word. The program ends when it is missing.
const char *option_value(int count, char **words, int *at);

// Ends the program, with status 2, after a message about the command line.
_Noreturn __attribute__((format(printf, 1, 2))) void wrong_usage(const char *format, ...);

// The name of the picture: the chosen one, or `folder`/<scene>.ppm. With `number` >= 0 it goes before the
// extension.
void picture_path(const cli *options, const char *folder, int number, char *path, size_t size);

// The seconds of a clock, to be subtracted from each other.
double seconds_now(void);

// The median, which changes the order of the list.
double median(double *values, int count);

#endif
