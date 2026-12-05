# Runs the tests of the rules. A warning stops the build.
#   make          build the tests
#   make test     build and run them, with Valgrind and with the sanitizers
#   make clean    remove build/
CFLAGS ?= -std=c11 -O1 -g -Wall -Wextra -Wpedantic
SANITIZE := -fsanitize=address,undefined -fno-sanitize-recover=all
MEMCHECK := $(shell command -v valgrind > /dev/null 2>&1 && echo valgrind --quiet --leak-check=full --error-exitcode=99)

PURE := rules.c pilot.c
HEADERS := $(wildcard *.h tests/*.h) ../tests/check.h

all: build/rules_test build/rules_test-checked

build/rules_test: tests/rules_test.c $(PURE) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) -I. -Werror -o $@ $< $(PURE)

build/rules_test-checked: tests/rules_test.c $(PURE) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) $(SANITIZE) -I. -Werror -o $@ $< $(PURE)

test: all
	$(MEMCHECK) build/rules_test
	build/rules_test-checked

clean:
	rm -rf build

.PHONY: all test clean
