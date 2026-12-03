# Builds the store into build/ and runs its tests.
#   make          build the program
#   make test     build the tests too, with AddressSanitizer and UBSan, and run everything
#   make clean    remove build/
CFLAGS ?= -O2

# The page header, the checksum, the order of the bytes and the errors are those of the DBMS simulator.
SIMULATOR := ../dbms-simulator
SHARED := $(SIMULATOR)/src/page.c $(SIMULATOR)/src/error.c
WARNINGS := -std=c11 -D_XOPEN_SOURCE=700 -D_FILE_OFFSET_BITS=64 -Wall -Wextra -Wpedantic -Werror \
            -Isrc -I$(SIMULATOR)/src -I$(SIMULATOR)/tests
CHECKED := $(WARNINGS) -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all

ENGINE := $(filter-out src/output.c,$(wildcard src/*.c)) $(SHARED)
HEADERS := $(wildcard src/*.h tests/*.h $(SIMULATOR)/src/*.h $(SIMULATOR)/tests/*.h)
TESTS := $(patsubst tests/%.c,build/checked/%,$(wildcard tests/*_test.c))

all: build/lsm

build/lsm: lsm.c src/output.c $(ENGINE) $(HEADERS)
	@mkdir -p build
	$(CC) $(WARNINGS) $(CFLAGS) -o $@ $(filter %.c,$^) -lm

build/checked/lsm: lsm.c src/output.c $(ENGINE) $(HEADERS)
	@mkdir -p build/checked
	$(CC) $(CHECKED) -o $@ $(filter %.c,$^) -lm

$(TESTS): build/checked/%: tests/%.c $(ENGINE) $(HEADERS)
	@mkdir -p build/checked
	$(CC) $(CHECKED) -o $@ $(filter %.c,$^) -lm

test: all build/checked/lsm $(TESTS)
	@sh tests/run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
