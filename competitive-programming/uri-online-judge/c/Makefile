# Builds every C solution of this folder into build/ and checks the recorded outputs.
#   make          build all
#   make test     build all, then run every solution that has a recorded output (check-outputs.sh)
#   make clean    remove build/
CFLAGS ?= -std=c11 -Wall -Wextra -Wpedantic
LDLIBS ?= -lm

SOURCES := $(wildcard *.c)
PROGRAMS := $(patsubst %.c,build/%,$(SOURCES))

all: $(PROGRAMS)

build/%: %.c
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $< $(LDLIBS)

test: all
	sh check-outputs.sh

clean:
	rm -rf build

.PHONY: all test clean
