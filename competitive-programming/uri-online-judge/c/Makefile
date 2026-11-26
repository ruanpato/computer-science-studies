# Builds every C solution of this folder into build/ and checks the recorded outputs. A warning stops the
# build, except for the files listed in known-warnings.txt.
#   make          build all
#   make test     build all, then run every solution that has a recorded output (check-outputs.sh)
#   make clean    remove build/
CFLAGS ?= -std=c11 -Wall -Wextra -Wpedantic
LDLIBS ?= -lm
KNOWN_WARNINGS := $(shell cat known-warnings.txt 2>/dev/null)
werror = $(if $(filter $(1),$(KNOWN_WARNINGS)),,-Werror)

SOURCES := $(wildcard *.c)
PROGRAMS := $(patsubst %.c,build/%,$(SOURCES))

all: $(PROGRAMS)

build/%: %.c
	@mkdir -p build
	$(CC) $(CFLAGS) $(call werror,$<) -o $@ $< $(LDLIBS)

test: all
	sh check-outputs.sh

clean:
	rm -rf build

.PHONY: all test clean
