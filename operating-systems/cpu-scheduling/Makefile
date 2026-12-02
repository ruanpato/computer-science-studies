# Builds the simulator, a library with its unit tests, into build/ and runs them. A warning stops the build.
#   make              build the unit tests
#   make test         build, then run tests/run-tests.sh
#   make clean        remove build/
CFLAGS ?= -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror
SANITIZE := -g -fsanitize=address,undefined -fno-sanitize-recover=all

LIBRARY := workload.c scheduler.c seeded_random.c support.c
TESTS := tests/unit_tests.c tests/reference.c $(LIBRARY)
HEADERS := $(wildcard *.h tests/*.h)

all: build/unit_tests

build/unit_tests: $(TESTS) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $(TESTS)

# The same program with the checks of AddressSanitizer and UndefinedBehaviorSanitizer.
build/unit_tests-checked: $(TESTS) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) $(SANITIZE) -o $@ $(TESTS)

test: all build/unit_tests-checked
	sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
