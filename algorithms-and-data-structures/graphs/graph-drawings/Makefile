# Builds the program into build/ and runs the tests. A warning stops the build.
#   make          build the program
#   make test     build it, and then run the unit tests, the recorded sessions, the tests of the drawings, which need
#                 Graphviz, and the demonstration, with AddressSanitizer and UndefinedBehaviorSanitizer too
#   make record   write the expected output of the recorded sessions again, from what the program prints now
#   make format   apply clang-format
#   make clean    remove build/
# The graph, its files, the shortest paths and the tables are those of ../shortest-paths.
CXXFLAGS ?= -O2
CFLAGS ?= -O2
WARNINGS := -Wall -Wextra -Wpedantic -Werror
SANITIZE := -g -fsanitize=address,undefined -fno-sanitize-recover=all
SHORTEST_PATHS := ../shortest-paths
HEAP := ../../data-structures/heap
INCLUDES := -Isrc -I$(SHORTEST_PATHS)/src -I$(SHORTEST_PATHS)/tests

vpath %.cpp src tests $(SHORTEST_PATHS)/src
vpath %.c $(HEAP)

LIBRARY := search spanning_tree drawing runs graph graph_file path shortest_paths heap
PROGRAM := main console $(LIBRARY)
TESTS := $(notdir $(basename $(wildcard tests/*.cpp))) random_graph $(LIBRARY)
HEADERS := $(wildcard src/*.h tests/*.h $(SHORTEST_PATHS)/src/*.h $(SHORTEST_PATHS)/tests/*.h) $(HEAP)/heap.h

all: build/graph_drawings

build/graph_drawings: $(PROGRAM:%=build/plain/%.o)
	$(CXX) $(CXXFLAGS) -o $@ $^

build/sanitized/graph_drawings: $(PROGRAM:%=build/sanitized/%.o)
	$(CXX) $(CXXFLAGS) $(SANITIZE) -o $@ $^

build/sanitized/unit_tests: $(TESTS:%=build/sanitized/%.o)
	$(CXX) $(CXXFLAGS) $(SANITIZE) -o $@ $^

build/plain/%.o: %.cpp $(HEADERS)
	@mkdir -p $(dir $@)
	$(CXX) -std=c++17 $(CXXFLAGS) $(WARNINGS) $(INCLUDES) -c -o $@ $<

build/sanitized/%.o: %.cpp $(HEADERS)
	@mkdir -p $(dir $@)
	$(CXX) -std=c++17 $(CXXFLAGS) $(WARNINGS) $(INCLUDES) $(SANITIZE) -c -o $@ $<

build/plain/%.o: %.c $(HEADERS)
	@mkdir -p $(dir $@)
	$(CC) -std=c11 $(CFLAGS) $(WARNINGS) -c -o $@ $<

build/sanitized/%.o: %.c $(HEADERS)
	@mkdir -p $(dir $@)
	$(CC) -std=c11 $(CFLAGS) $(WARNINGS) $(SANITIZE) -c -o $@ $<

test: all build/sanitized/unit_tests build/sanitized/graph_drawings
	build/sanitized/unit_tests
	sh tests/run_sessions.sh build/graph_drawings
	sh tests/run_sessions.sh build/sanitized/graph_drawings
	python3 tests/drawings_test.py
	sh demo.sh > /dev/null && echo "demo: every step prints what it should."

record: all
	sh tests/run_sessions.sh build/graph_drawings --record

format:
	clang-format -i src/*.cpp src/*.h tests/*.cpp tests/*.h

clean:
	rm -rf build

.PHONY: all test record format clean
