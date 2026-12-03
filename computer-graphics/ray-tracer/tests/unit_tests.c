#include "check.h"

void test_rays(void);
void test_tree(void);

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, BUFSIZ); // so that nothing is lost when a sanitizer stops the program
    test_rays();
    test_tree();
    return failures > 0;
}
