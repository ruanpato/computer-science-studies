# Builds the shell into build/ and runs its tests. A warning stops the build.
#   make              build build/conch
#   make test         build, then run tests/run-tests.sh
#   make clean        remove build/
CFLAGS ?= -std=c11 -O2 -Wall -Wextra -Wpedantic -Werror
SANITIZE := -g -fsanitize=address,undefined -fno-sanitize-recover=all

PARSER := parse.c expand.c support.c
PROGRAM := main.c run.c builtins.c jobs.c $(PARSER)
TESTS := tests/unit_tests.c $(PARSER)
HEADERS := $(wildcard *.h)

all: build/conch

build/conch: $(PROGRAM) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $(PROGRAM)

# The same program and the unit tests, with the checks of AddressSanitizer and UndefinedBehaviorSanitizer.
build/conch-checked: $(PROGRAM) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) $(SANITIZE) -o $@ $(PROGRAM)

build/unit_tests: $(TESTS) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) $(SANITIZE) -o $@ $(TESTS)

test: all build/conch-checked build/unit_tests
	sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
