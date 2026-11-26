# Builds every data structures program into build/ and runs the tests. A warning stops the build, except for
# the files listed in tests/known-warnings.txt.
#   make          build all
#   make test     build all, then run each program on its inputs in tests/ and compare (run-tests.sh)
#   make clean    remove build/
CFLAGS ?= -std=c11 -Wall -Wextra -Wpedantic
LDLIBS ?= -lm
KNOWN_WARNINGS := $(shell cat tests/known-warnings.txt 2>/dev/null)
werror = $(if $(filter $(1),$(KNOWN_WARNINGS)),,-Werror)

SINGLE := $(wildcard avl-tree/*.c binary-search/*.c binary-search-tree/*.c circular-linked-list/*.c \
            doubly-linked-list/*.c hashing/*.c pointers-and-dynamic-allocation/*.c singly-linked-list/*.c \
            sorting/*.c stack/*.c)
DOMINO := domino-game/main.c domino-game/domino.c domino-game/piece_list.c
PROGRAMS := $(patsubst %.c,build/%,$(SINGLE)) build/domino-game/domino

all: $(PROGRAMS) build/tests/fixed-time.so

build/%: %.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) $(call werror,$<) -o $@ $< $(LDLIBS)

build/domino-game/domino: $(DOMINO) domino-game/domino.h domino-game/piece_list.h
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) $(call werror,$(DOMINO)) -o $@ $(DOMINO) $(LDLIBS)

build/tests/fixed-time.so: tests/fixed-time.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -Werror -shared -fPIC -o $@ $<

test: all
	sh run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
