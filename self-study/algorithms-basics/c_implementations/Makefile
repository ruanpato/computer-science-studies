# Builds the subsets program into build/ and runs the tests.
#   make         build build/subconjuntos
#   make test    build, then run tests/run-tests.sh
#   make clean   remove build/
CFLAGS ?= -std=gnu11 -Wall -Wextra -Wpedantic

all: build/subconjuntos

build/subconjuntos: subconjuntos.c
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $<

test: all
	sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
