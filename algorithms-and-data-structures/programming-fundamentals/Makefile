# Builds every C and C++ program of the area into build/, with warnings on, and runs the tests.
#   make          build all
#   make test     build all, then run each program on its input in tests/ and compare (run-tests.sh)
#   make clean    remove build/
CFLAGS ?= -std=c11 -Wall -Wextra -Wpedantic
CXXFLAGS ?= -std=c++17 -Wall -Wextra -Wpedantic
LDLIBS ?= -lm

C_SOURCES := $(wildcard c-exercises/*/*.c list-00/*.c)
CXX_SOURCES := $(wildcard c-exercises/*/*.cpp)
PROGRAMS := $(patsubst %.c,build/%,$(C_SOURCES)) $(patsubst %.cpp,build/%,$(CXX_SOURCES))

all: $(PROGRAMS)

build/%: %.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -o $@ $< $(LDLIBS)

build/%: %.cpp
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) -o $@ $< $(LDLIBS)

test: all
	sh run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
