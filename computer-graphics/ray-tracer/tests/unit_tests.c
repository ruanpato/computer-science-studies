#include "check.h"

void test_rays(void);
void test_tree(void);
void test_light(void);
void test_pictures(void);

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, BUFSIZ); // so that nothing is lost when a sanitizer stops the program
    test_rays();
    test_tree();
    test_light();
    test_pictures();
    return failures > 0;
}
