#include "check.h"

int failures;
static int failures_before;

void check(bool held, const char *file, int line, const char *text) {
    if (!held && ++failures <= 20) {
        printf("FAILED  %s:%d: %s\n", file, line, text);
    }
}

void check_near(double value, double expected, double tolerance, const char *file, int line,
                const char *text) {
    if (!(fabs(value - expected) <= tolerance) && ++failures <= 20) {
        printf("FAILED  %s:%d: %s is %.17g and not %.17g\n", file, line, text, value, expected);
    }
}

void check_vector(vec3 value, vec3 expected, double tolerance, const char *file, int line, const char *text) {
    if (!(length(subtract(value, expected)) <= tolerance) && ++failures <= 20) {
        printf("FAILED  %s:%d: %s is (%.12g, %.12g, %.12g) and not (%.12g, %.12g, %.12g)\n", file, line, text,
               value.x, value.y, value.z, expected.x, expected.y, expected.z);
    }
}

void passed(const char *sentence) {
    printf("%s  %s\n", failures == failures_before ? "ok    " : "FAILED", sentence);
    failures_before = failures;
}

static uint32_t state = 141;

// The generator xorshift32 of Marsaglia.
static uint32_t next_random(void) {
    state ^= state << 13;
    state ^= state >> 17;
    state ^= state << 5;
    return state;
}

int random_between(int least, int most) {
    return least + (int)(next_random() % (uint32_t)(most - least + 1));
}

double random_share(void) {
    return next_random() / 4294967296.0;
}

const char *write_file(int slot, const char *name, const char *text) {
    static char paths[2][128];
    snprintf(paths[slot], sizeof paths[slot], "build/checked/%s", name);
    FILE *out = fopen(paths[slot], "wb");
    if (out == NULL) {
        printf("%s cannot be written: run the tests from the folder of the work\n", paths[slot]);
        exit(1);
    }
    fputs(text, out);
    fclose(out);
    return paths[slot];
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, BUFSIZ); // so that nothing is lost when a sanitizer stops the program
    test_maths();
    test_files();
    test_coverage();
    test_pipeline();
    return failures > 0;
}
