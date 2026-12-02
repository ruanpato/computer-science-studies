# Builds the simulator into build/ and runs its tests. A warning stops the build.
#   make              build build/schedule
#   make test         build, then run tests/run-tests.sh
#   make clean        remove build/
CFLAGS ?= -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror
SANITIZE := -g -fsanitize=address,undefined -fno-sanitize-recover=all

LIBRARY := workload.c scheduler.c seeded_random.c support.c
PROGRAM := main.c report.c $(LIBRARY)
TESTS := tests/unit_tests.c tests/reference.c $(LIBRARY)
HEADERS := $(wildcard *.h tests/*.h)

all: build/schedule

build/schedule: $(PROGRAM) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $(PROGRAM)

build/unit_tests: $(TESTS) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $(TESTS)

# The same two programs with the checks of AddressSanitizer and UndefinedBehaviorSanitizer.
build/schedule-checked: $(PROGRAM) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) $(SANITIZE) -o $@ $(PROGRAM)

build/unit_tests-checked: $(TESTS) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) $(SANITIZE) -o $@ $(TESTS)

test: all build/unit_tests build/schedule-checked build/unit_tests-checked
	sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
