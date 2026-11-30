# Builds the C versions of the RISC-V programs and their unit tests in build/.
CC = gcc
CFLAGS = -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror
LIBRARY = io.c array.c arithmetic.c recursion.c
HEADERS = io.h array.h arithmetic.h recursion.h
PROGRAMS = minimum swap sort factorial fibonacci multiply times_table triangle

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
