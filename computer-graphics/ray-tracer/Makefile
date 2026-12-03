# Builds the tests into build/checked/ with AddressSanitizer and UBSan, and with what they share with the software rasteriser.
#   make            build the tests
#   make test       build and run them
#   make clean      remove build/
# No contraction, so that the pictures have the same bytes on every machine: see the Makefile of the rasteriser.
WARNINGS := -std=c11 -ffp-contract=off -Wall -Wextra -Wpedantic -Werror
SANITIZE := -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all

SHARED := ../software-rasteriser/src
LIBRARY := $(wildcard src/*.c) $(filter-out $(SHARED)/main.c,$(wildcard $(SHARED)/*.c))
HEADERS := $(wildcard src/*.h $(SHARED)/*.h ../software-rasteriser/tests/*.h)
INCLUDE := -Isrc -I$(SHARED)
TESTS := $(wildcard tests/*.c) ../software-rasteriser/tests/check.c

all: build/checked/unit_tests

build/checked/unit_tests: $(TESTS) $(LIBRARY) $(HEADERS)
	@mkdir -p build/checked
	$(CC) $(WARNINGS) $(SANITIZE) $(INCLUDE) -I../software-rasteriser/tests -o $@ $(TESTS) $(LIBRARY) -pthread -lm

test: all
	@build/checked/unit_tests

clean:
	rm -rf build

.PHONY: all test clean
