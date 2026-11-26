/* Loaded with LD_PRELOAD by run-tests.sh: time() always returns the same moment, so a program that seeds
 * rand() with the clock draws the same numbers on every run of the tests. */
#include <time.h>

time_t time(time_t *result) {
    const time_t fixed = 1000000000;
    if (result != NULL) {
        *result = fixed;
    }
    return fixed;
}
