#include <omp.h>
#include <stdio.h>

int main(void) {
    int threads = 0;
#pragma omp parallel
    {
#pragma omp single
        threads = omp_get_num_threads();
    }
    printf("hello from OpenMP with %d thread(s)\n", threads);
    return 0;
}
