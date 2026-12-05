# Builds the game into build/ and runs its tests. A warning stops the build.
#   make          build the game
#   make test     build and run the tests: the rules and the screens, with Valgrind and with the sanitizers, the demo, and
#                 the game in a pseudoterminal
#   make clean    remove build/
# NCURSES names the library: macOS has the wide characters in plain -lncurses.
CFLAGS ?= -std=c11 -O1 -g -Wall -Wextra -Wpedantic
NCURSES ?= $(if $(filter Darwin,$(shell uname -s)),-lncurses,-lncursesw)
SANITIZE := -fsanitize=address,undefined -fno-sanitize-recover=all
MEMCHECK := $(shell command -v valgrind > /dev/null 2>&1 && echo valgrind --quiet --leak-check=full --error-exitcode=99)

PURE := rules.c pilot.c session.c scene.c frame_clock.c
GAME := $(PURE) demo.c terminal.c main.c
HEADERS := $(wildcard *.h tests/*.h) ../tests/check.h

all: build/lunchtime

build/lunchtime: $(GAME) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) -Werror -o $@ $(GAME) $(NCURSES)

build/lunchtime-checked: $(GAME) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) $(SANITIZE) -Werror -o $@ $(GAME) $(NCURSES)

build/%_test: tests/%_test.c $(PURE) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) -I. -Werror -o $@ $< $(PURE)

build/%_test-checked: tests/%_test.c $(PURE) $(HEADERS)
	@mkdir -p build
	$(CC) $(CFLAGS) $(SANITIZE) -I. -Werror -o $@ $< $(PURE)

TESTS := $(patsubst tests/%.c,build/%,$(wildcard tests/*_test.c))

test: all build/lunchtime-checked $(TESTS) $(TESTS:=-checked)
	@for unit in $(TESTS); do $(MEMCHECK) $$unit || exit 1; done
	@for unit in $(TESTS:=-checked); do $$unit || exit 1; done
	sh tests/demo.sh
	python3 tests/terminal_test.py build/lunchtime-checked

clean:
	rm -rf build

.PHONY: all test clean
