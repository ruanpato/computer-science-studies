# Builds every data structures program into build/, with warnings on.
#   make          build all
#   make test     build all, then run each program once with a small input (run-each.sh)
#   make clean    remove build/
CFLAGS ?= -std=gnu11 -Wall -Wextra
LDLIBS ?= -lm

SINGLE := $(wildcard ArvoreAVL-EDII-Trabalho.c binary-search/*.c binary-search-tree/*.c circular-linked-list/*.c \
            doubly-linked-list/*.c hashing/*.c pointers-and-dynamic-allocation/*.c singly-linked-list/*.c \
            sorting/*.c stack/*.c)
PROGRAMS := $(patsubst %.c,build/%,$(SINGLE)) build/domino-game/domino

all: $(PROGRAMS)

build/%: %.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -o $@ $< $(LDLIBS)

build/domino-game/domino: domino-game/main.c domino-game/domino.c domino-game/lista.c domino-game/domino.h domino-game/lista.h
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -o $@ domino-game/main.c domino-game/domino.c domino-game/lista.c $(LDLIBS)

test: all
	sh run-each.sh

clean:
	rm -rf build

.PHONY: all test clean
