# Builds the two dining philosophers programs into build/ and runs the tests.
#   make                           build every program
#   make build/philosopher         build philosopher.c only
#   make build/philosopher_states  build philosopher_states.c only
#   make build/philosopher-asan    build philosopher.c with AddressSanitizer
#   make test                      build, then run tests/run-tests.sh
#   make clean                     remove build/
CFLAGS ?= -std=gnu11 -Wall -Wextra -Wpedantic
LDLIBS := -lpthread

PROGRAMS := build/philosopher build/philosopher_states

all: $(PROGRAMS)

build/%: %.c
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $< $(LDLIBS)

build/philosopher-asan: philosopher.c
	@mkdir -p build
	$(CC) $(CFLAGS) -g -fsanitize=address,undefined -o $@ $< $(LDLIBS)

test: all
	sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
