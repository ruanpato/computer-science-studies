# Builds the rasteriser into build/, and the tests into build/checked/ with AddressSanitizer and UBSan.
#   make            build build/rasteriser
#   make pictures   draw every sample scene to build/pictures/
#   make test       build the tests too and run everything
#   make clean      remove build/
CFLAGS ?= -O2
# No contraction: a multiplication and an addition made into one instruction would round once and not twice, and then the
# pictures would have other bytes where the processor has that instruction.
WARNINGS := -std=c11 -ffp-contract=off -Wall -Wextra -Wpedantic -Werror
SANITIZE := -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all

LIBRARY := $(filter-out src/main.c,$(wildcard src/*.c))
HEADERS := $(wildcard src/*.h tests/*.h)

all: build/rasteriser

build/rasteriser: src/main.c $(LIBRARY) $(HEADERS)
	@mkdir -p build/pictures
	$(CC) $(WARNINGS) $(CFLAGS) -o $@ src/main.c $(LIBRARY) -lm

build/checked/rasteriser: src/main.c $(LIBRARY) $(HEADERS)
	@mkdir -p build/checked
	$(CC) $(WARNINGS) $(SANITIZE) -o $@ src/main.c $(LIBRARY) -lm

build/checked/unit_tests: $(wildcard tests/*.c) $(LIBRARY) $(HEADERS)
	@mkdir -p build/checked
	$(CC) $(WARNINGS) $(SANITIZE) -Isrc -o $@ $(wildcard tests/*.c) $(LIBRARY) -lm

pictures: build/rasteriser
	@sh render.sh

test: all build/checked/rasteriser build/checked/unit_tests
	@sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all pictures test clean
