# Builds the C programs and their unit tests in build/. The routine that reads a number within a range is
# the one of the C versions of the RISC-V exercises.
CC = gcc
CFLAGS = -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror
LIBRARY = stirling.c output.c ../../riscv/c-versions/io.c
HEADERS = stirling.h output.h ../../riscv/c-versions/io.h
PROGRAMS = triangle words

all: $(PROGRAMS:%=build/%) build/unit_tests

build/unit_tests: tests/unit_tests.c $(LIBRARY) $(HEADERS) | build
	$(CC) $(CFLAGS) -o $@ $< $(LIBRARY)

build/%: programs/%.c $(LIBRARY) $(HEADERS) | build
	$(CC) $(CFLAGS) -o $@ $< $(LIBRARY)

build:
	mkdir -p build

clean:
	rm -rf build

.PHONY: all clean
