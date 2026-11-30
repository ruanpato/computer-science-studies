# Builds the subsets program into build/ and runs the tests.
#   make         build build/subsets
#   make asan    build build/subsets-asan, with AddressSanitizer
#   make test    build both, then run tests/run-tests.sh
#   make clean   remove build/
CFLAGS ?= -std=gnu11 -Wall -Wextra -Wpedantic

all: build/subsets

build/subsets: subsets.c
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $<

asan: build/subsets-asan

build/subsets-asan: subsets.c
	@mkdir -p build
	$(CC) $(CFLAGS) -g -fsanitize=address -fno-omit-frame-pointer -o $@ $<

test: all asan
	sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all asan test clean
