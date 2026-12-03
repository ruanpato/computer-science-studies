# Builds the program into build/ and runs the tests. A warning stops the build.
#   make          build the program
#   make test     build it, and then run the unit tests, the recorded sessions and the demonstration, with
#                 AddressSanitizer and UndefinedBehaviorSanitizer too
#   make record   write the expected output of the recorded sessions again, from what the program prints now
#   make format   apply clang-format
#   make clean    remove build/
# The graph, its files, the paths and the tables are those of ../shortest-paths.
CXXFLAGS ?= -O2
WARNINGS := -Wall -Wextra -Wpedantic -Werror
SANITIZE := -g -fsanitize=address,undefined -fno-sanitize-recover=all
SHORTEST_PATHS := ../shortest-paths
INCLUDES := -Isrc -I$(SHORTEST_PATHS)/src -I$(SHORTEST_PATHS)/tests

vpath %.cpp src tests $(SHORTEST_PATHS)/src

LIBRARY := maximum_flow matching colouring graph graph_file path
PROGRAM := main comparison console $(LIBRARY)
TESTS := $(notdir $(basename $(wildcard tests/*.cpp))) random_graph $(LIBRARY)
HEADERS := $(wildcard src/*.h tests/*.h $(SHORTEST_PATHS)/src/*.h $(SHORTEST_PATHS)/tests/*.h)

all: build/flow_and_colouring

build/flow_and_colouring: $(PROGRAM:%=build/plain/%.o)
	$(CXX) $(CXXFLAGS) -o $@ $^

build/sanitized/flow_and_colouring: $(PROGRAM:%=build/sanitized/%.o)
	$(CXX) $(CXXFLAGS) $(SANITIZE) -o $@ $^

build/sanitized/unit_tests: $(TESTS:%=build/sanitized/%.o)
	$(CXX) $(CXXFLAGS) $(SANITIZE) -o $@ $^

build/plain/%.o: %.cpp $(HEADERS)
	@mkdir -p $(dir $@)
	$(CXX) -std=c++17 $(CXXFLAGS) $(WARNINGS) $(INCLUDES) -c -o $@ $<

build/sanitized/%.o: %.cpp $(HEADERS)
	@mkdir -p $(dir $@)
	$(CXX) -std=c++17 $(CXXFLAGS) $(WARNINGS) $(INCLUDES) $(SANITIZE) -c -o $@ $<

test: all build/sanitized/unit_tests build/sanitized/flow_and_colouring
	build/sanitized/unit_tests
	sh tests/run_sessions.sh build/flow_and_colouring
	sh tests/run_sessions.sh build/sanitized/flow_and_colouring
	sh demo.sh > /dev/null && echo "demo: every step prints what it should."

record: all
	sh tests/run_sessions.sh build/flow_and_colouring --record

format:
	clang-format -i src/*.cpp src/*.h tests/*.cpp

clean:
	rm -rf build

.PHONY: all test record format clean
