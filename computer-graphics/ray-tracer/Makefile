# Builds the ray tracer into build/, with what it shares with the software rasteriser, and the tests into build/checked/.
#   make            build build/tracer
#   make pictures   draw every sample scene to build/pictures/
#   make test       build the tests too and run everything
#   make clean      remove build/
CFLAGS ?= -O2
# No contraction, so that the pictures have the same bytes on every machine: see the Makefile of the rasteriser.
WARNINGS := -std=c11 -ffp-contract=off -Wall -Wextra -Wpedantic -Werror
SANITIZE := -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all

SHARED := ../software-rasteriser/src
OWN := $(filter-out src/main.c,$(wildcard src/*.c))
LIBRARY := $(OWN) $(filter-out $(SHARED)/main.c,$(wildcard $(SHARED)/*.c))
HEADERS := $(wildcard src/*.h $(SHARED)/*.h ../software-rasteriser/tests/*.h)
INCLUDE := -Isrc -I$(SHARED)
TESTS := $(wildcard tests/*.c) ../software-rasteriser/tests/check.c

all: build/tracer

build/tracer: src/main.c $(LIBRARY) $(HEADERS)
	@mkdir -p build/pictures
	$(CC) $(WARNINGS) $(CFLAGS) $(INCLUDE) -o $@ src/main.c $(LIBRARY) -pthread -lm

build/checked/tracer: src/main.c $(LIBRARY) $(HEADERS)
	@mkdir -p build/checked
	$(CC) $(WARNINGS) $(SANITIZE) $(INCLUDE) -o $@ src/main.c $(LIBRARY) -pthread -lm

build/checked/unit_tests: $(TESTS) $(LIBRARY) $(HEADERS)
	@mkdir -p build/checked
	$(CC) $(WARNINGS) $(SANITIZE) $(INCLUDE) -I../software-rasteriser/tests -o $@ $(TESTS) $(LIBRARY) -pthread -lm

pictures: build/tracer
	@sh render.sh

test: all build/checked/tracer build/checked/unit_tests
	@sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all pictures test clean
