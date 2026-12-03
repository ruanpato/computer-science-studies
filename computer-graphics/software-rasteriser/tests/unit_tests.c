#include "check.h"

void test_maths(void);
void test_files(void);
void test_coverage(void);
void test_pipeline(void);

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, BUFSIZ); // so that nothing is lost when a sanitizer stops the program
    test_maths();
    test_files();
    test_coverage();
    test_pipeline();
    return failures > 0;
}
