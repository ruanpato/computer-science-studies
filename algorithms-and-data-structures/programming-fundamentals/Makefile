# Builds every C and C++ program of the area into build/ and runs the tests. A warning stops the build, except
# for the files listed in tests/known-warnings.txt.
#   make          build all
#   make test     build all, then run each program on its input in tests/ and compare (run-tests.sh), and run
#                 the unit tests, the wrong inputs and the sessions of the inventory
#   make clean    remove build/
CFLAGS ?= -std=c11 -Wall -Wextra -Wpedantic
CXXFLAGS ?= -std=c++17 -Wall -Wextra -Wpedantic
LDLIBS ?= -lm
KNOWN_WARNINGS := $(shell cat tests/known-warnings.txt 2>/dev/null)
werror = $(if $(filter $(1),$(KNOWN_WARNINGS)),,-Werror)
MEMCHECK := $(shell command -v valgrind > /dev/null 2>&1 && echo valgrind --quiet --leak-check=full --error-exitcode=99)

C_SOURCES := $(wildcard c-exercises/*/*.c list-00/*.c)
CXX_SOURCES := $(wildcard c-exercises/*/*.cpp)
PROGRAMS := $(patsubst %.c,build/%,$(C_SOURCES)) $(patsubst %.cpp,build/%,$(CXX_SOURCES))
INVENTORY := inventory/inventory.c inventory/storage.c
UNIT_TESTS := $(patsubst %.c,build/%,$(wildcard tests/unit/*.c)) build/inventory/inventory_test

all: $(PROGRAMS) build/inventory/inventory

build/%: %.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) $(call werror,$<) -o $@ $< $(LDLIBS)

build/%: %.cpp
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) $(call werror,$<) -o $@ $< $(LDLIBS)

# These two lists share a header, and their unit tests include their programs.
$(patsubst %.c,build/%,$(wildcard c-exercises/functions/*.c c-exercises/structs/*.c)): c-exercises/input.h
$(patsubst %.c,build/%,$(wildcard tests/unit/*.c)): tests/check.h $(wildcard c-exercises/*.h c-exercises/functions/*.c c-exercises/structs/*.c)

build/inventory/inventory: inventory/main.c $(INVENTORY) $(wildcard inventory/*.h)
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -Werror -o $@ inventory/main.c $(INVENTORY)

build/inventory/inventory_test: inventory/tests/inventory_test.c tests/check.h $(INVENTORY) $(wildcard inventory/*.h)
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -Werror -o $@ inventory/tests/inventory_test.c $(INVENTORY)

test: all $(UNIT_TESTS)
	sh run-tests.sh
	@for unit in $(UNIT_TESTS); do $(MEMCHECK) $$unit || exit 1; done
	sh tests/wrong-inputs.sh
	sh inventory/tests/sessions.sh

clean:
	rm -rf build

.PHONY: all test clean
