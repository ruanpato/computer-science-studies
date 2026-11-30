# Builds the binomial calculator in C and in Fortran into build/ and runs the tests.
#   make         build build/binomial-distribution and build/binomial-distribution-fortran
#   make test    build, then run tests/run-tests.sh
#   make clean   remove build/
CFLAGS ?= -std=gnu11 -Wall -Wextra -Wpedantic
LDLIBS = -lm
FC = gfortran
FFLAGS ?= -std=f2018 -Wall -Wextra -pedantic

all: build/binomial-distribution build/binomial-distribution-fortran

build/binomial-distribution: binomial_distribution.c
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $< $(LDLIBS)

build/binomial-distribution-fortran: binomial_distribution.f90
	@mkdir -p build
	$(FC) $(FFLAGS) -J build -o $@ $<

test: all
	sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
