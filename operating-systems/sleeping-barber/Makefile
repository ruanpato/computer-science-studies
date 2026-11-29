# Builds the sleeping barber into build/ and runs the tests.
#   make        build the program
#   make test   build, then run tests/run-tests.sh
#   make clean  remove build/
CFLAGS ?= -std=gnu11 -Wall -Wextra -Wpedantic
LDLIBS := -lpthread

PROGRAMS := build/sleeping_barber

all: $(PROGRAMS)

build/%: %.c
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $< $(LDLIBS)

test: all
	sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
