# Builds the RSA program into build/ and runs the tests.
#   make         build build/rsa
#   make test    build, then run tests/run-tests.sh
#   make clean   remove build/
CFLAGS ?= -std=gnu11 -Wall -Wextra -Wpedantic

all: build/rsa

build/rsa: rsa.c
	@mkdir -p build
	$(CC) $(CFLAGS) -o $@ $<

test: all
	sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
