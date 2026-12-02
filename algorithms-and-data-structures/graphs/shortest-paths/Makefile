# Builds the graph algorithms into build/ and runs their unit tests. A warning stops the build.
#   make          build the unit tests
#   make test     build and run them, with AddressSanitizer and UndefinedBehaviorSanitizer
#   make format   apply clang-format
#   make clean    remove build/
# The heap is the one of data-structures/heap, in C.
CXXFLAGS ?= -O2
CFLAGS ?= -O2
WARNINGS := -Wall -Wextra -Wpedantic -Werror
SANITIZE := -g -fsanitize=address,undefined -fno-sanitize-recover=all
HEAP := ../../data-structures/heap

LIBRARY := $(wildcard src/*.cpp)
TESTS := $(wildcard tests/*.cpp)
HEADERS := $(wildcard src/*.h tests/*.h) $(HEAP)/heap.h
TEST_OBJECTS := $(patsubst %.cpp,%.o,$(TESTS) $(LIBRARY)) heap.o

all: build/sanitized/unit_tests

build/sanitized/unit_tests: $(addprefix build/sanitized/,$(TEST_OBJECTS))
	$(CXX) $(CXXFLAGS) $(SANITIZE) -o $@ $^

build/sanitized/%.o: %.cpp $(HEADERS)
	@mkdir -p $(dir $@)
	$(CXX) -std=c++17 $(CXXFLAGS) $(WARNINGS) $(SANITIZE) -c -o $@ $<

build/sanitized/heap.o: $(HEAP)/heap.c $(HEADERS)
	@mkdir -p $(dir $@)
	$(CC) -std=c11 $(CFLAGS) $(WARNINGS) $(SANITIZE) -c -o $@ $<

test: all
	build/sanitized/unit_tests

format:
	clang-format -i src/*.cpp src/*.h tests/*.cpp tests/*.h

clean:
	rm -rf build

.PHONY: all test format clean
