# Builds the binomial calculator in C into build/ and runs the tests.
#   make         build build/binomial-distribution
#   make test    build, then run tests/run-tests.sh
#   make clean   remove build/
CFLAGS ?= -std=gnu11 -Wall -Wextra -Wpedantic
LDLIBS = -lm

all: build/binomial-distribution

build/binomial-distribution: binomial_distribution.c
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $< $(LDLIBS)

test: all
	sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
