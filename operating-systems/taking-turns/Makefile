# Builds the two programs that take turns into build/ and runs the tests.
#   make                                       build every program
#   make build/increment_with_mutex_semaphore  build increment_with_mutex_semaphore.c only
#   make build/increment_with_mutex_variables  build increment_with_mutex_variables.c only
#   make test                                  build, then run tests/run-tests.sh
#   make clean                                 remove build/
CFLAGS ?= -std=gnu11 -Wall -Wextra -Wpedantic
LDLIBS := -lpthread

PROGRAMS := build/increment_with_mutex_semaphore build/increment_with_mutex_variables

all: $(PROGRAMS)

build/%: %.c
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $< $(LDLIBS)

test: all
	sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
