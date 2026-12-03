# Builds the tests into build/checked/ with AddressSanitizer and UBSan.
#   make            build the tests
#   make test       build and run them
#   make clean      remove build/
# No contraction: a multiplication and an addition made into one instruction would round once and not twice, and then the
# pictures would have other bytes where the processor has that instruction.
WARNINGS := -std=c11 -ffp-contract=off -Wall -Wextra -Wpedantic -Werror
SANITIZE := -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all

LIBRARY := $(wildcard src/*.c)
HEADERS := $(wildcard src/*.h tests/*.h)

all: build/checked/unit_tests

build/checked/unit_tests: $(wildcard tests/*.c) $(LIBRARY) $(HEADERS)
	@mkdir -p build/checked
	$(CC) $(WARNINGS) $(SANITIZE) -Isrc -o $@ $(wildcard tests/*.c) $(LIBRARY) -lm

test: all
	@build/checked/unit_tests

clean:
	rm -rf build

.PHONY: all test clean
