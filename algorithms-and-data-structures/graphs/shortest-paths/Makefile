# Builds the program into build/ and runs the tests. A warning stops the build.
#   make          build the program
#   make test     build it, and then run the unit tests, the recorded sessions and the demonstration, with
#                 AddressSanitizer and UndefinedBehaviorSanitizer too
#   make record   write the expected output of the recorded sessions again, from what the program prints now
#   make format   apply clang-format
#   make clean    remove build/
# The heap is the one of data-structures/heap, in C.
CXXFLAGS ?= -O2
CFLAGS ?= -O2
WARNINGS := -Wall -Wextra -Wpedantic -Werror
SANITIZE := -g -fsanitize=address,undefined -fno-sanitize-recover=all
HEAP := ../../data-structures/heap

LIBRARY := $(filter-out src/main.cpp,$(wildcard src/*.cpp))
TESTS := $(wildcard tests/*.cpp)
HEADERS := $(wildcard src/*.h tests/*.h) $(HEAP)/heap.h
PROGRAM_OBJECTS := $(patsubst %.cpp,%.o,src/main.cpp $(LIBRARY)) heap.o
TEST_OBJECTS := $(patsubst %.cpp,%.o,$(TESTS) $(LIBRARY)) heap.o

all: build/shortest_paths

build/shortest_paths: $(addprefix build/plain/,$(PROGRAM_OBJECTS))
	$(CXX) $(CXXFLAGS) -o $@ $^

build/sanitized/shortest_paths: $(addprefix build/sanitized/,$(PROGRAM_OBJECTS))
	$(CXX) $(CXXFLAGS) $(SANITIZE) -o $@ $^

build/sanitized/unit_tests: $(addprefix build/sanitized/,$(TEST_OBJECTS))
	$(CXX) $(CXXFLAGS) $(SANITIZE) -o $@ $^

build/plain/%.o: %.cpp $(HEADERS)
	@mkdir -p $(dir $@)
	$(CXX) -std=c++17 $(CXXFLAGS) $(WARNINGS) -c -o $@ $<

build/sanitized/%.o: %.cpp $(HEADERS)
	@mkdir -p $(dir $@)
	$(CXX) -std=c++17 $(CXXFLAGS) $(WARNINGS) $(SANITIZE) -c -o $@ $<

build/plain/heap.o: $(HEAP)/heap.c $(HEADERS)
	@mkdir -p $(dir $@)
	$(CC) -std=c11 $(CFLAGS) $(WARNINGS) -c -o $@ $<

build/sanitized/heap.o: $(HEAP)/heap.c $(HEADERS)
	@mkdir -p $(dir $@)
	$(CC) -std=c11 $(CFLAGS) $(WARNINGS) $(SANITIZE) -c -o $@ $<

test: all build/sanitized/unit_tests build/sanitized/shortest_paths
	build/sanitized/unit_tests
	sh tests/run_sessions.sh build/shortest_paths
	sh tests/run_sessions.sh build/sanitized/shortest_paths
	build/shortest_paths times 1 2 40 > /dev/null && echo "times: the algorithms agree on every cost."
	sh demo.sh > /dev/null && echo "demo: every step prints what it should."

record: all
	sh tests/run_sessions.sh build/shortest_paths --record

format:
	clang-format -i src/*.cpp src/*.h tests/*.cpp tests/*.h

clean:
	rm -rf build

.PHONY: all test record format clean
