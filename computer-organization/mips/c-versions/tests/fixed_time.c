/* Replaces time() so that srand((unsigned)time(NULL)) always draws the same field: the clock reads 0. */
#include <time.h>

time_t time(time_t *t) {
    if (t != NULL) {
        *t = 0;
    }
    return 0;
}
