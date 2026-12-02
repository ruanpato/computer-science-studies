# Builds the simulator into build/ and runs its tests. A warning stops the build. The random numbers and the options
# of the command line come from the CPU scheduling simulator.
#   make              build build/paging
#   make test         build, then run tests/run-tests.sh
#   make clean        remove build/
CFLAGS ?= -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror
SANITIZE := -g -fsanitize=address,undefined -fno-sanitize-recover=all

SHARED := ../cpu-scheduling/seeded_random.c ../cpu-scheduling/support.c
LIBRARY := references.c memory.c $(SHARED)
PROGRAM := main.c report.c $(LIBRARY)
TESTS := tests/unit_tests.c tests/reference.c $(LIBRARY)
HEADERS := $(wildcard *.h tests/*.h) $(SHARED:.c=.h)

all: build/paging

build/paging: $(PROGRAM) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $(PROGRAM)

build/unit_tests: $(TESTS) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $(TESTS)

# The same two programs with the checks of AddressSanitizer and UndefinedBehaviorSanitizer.
build/paging-checked: $(PROGRAM) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) $(SANITIZE) -o $@ $(PROGRAM)

build/unit_tests-checked: $(TESTS) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) $(SANITIZE) -o $@ $(TESTS)

test: all build/unit_tests build/paging-checked build/unit_tests-checked
	sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
