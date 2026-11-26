# Builds every program of the five exercise lists into build/, with warnings on.
#   make          build all
#   make test     build all, then run each program once with a small input (run-each.sh)
#   make clean    remove build/
CFLAGS ?= -std=gnu11 -Wall -Wextra
CXXFLAGS ?= -std=c++17 -Wall -Wextra
LDLIBS ?= -lm

C_SOURCES := $(wildcard intro-to-c/*.c selection/*.c repetition/*.c repetition-while/*.c arrays/*.c)
CXX_SOURCES := $(wildcard arrays/*.cpp)
PROGRAMS := $(patsubst %.c,build/%,$(C_SOURCES)) $(patsubst %.cpp,build/%,$(CXX_SOURCES))

all: $(PROGRAMS)

build/%: %.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -o $@ $< $(LDLIBS)

build/%: %.cpp
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) -o $@ $< $(LDLIBS)

test: all
	sh run-each.sh

clean:
	rm -rf build

.PHONY: all test clean
