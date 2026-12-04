# Builds the two C++ programs of the graphs into build/, for the Python program to compare with, and runs the tests, which
# need the neo4j service.
#   make          build the C++ programs
#   make test     build them, and then run the unit tests, the recorded sessions and the demonstration
#   make record   write the expected output of the recorded sessions again, from what the program prints now
#   make clean    remove build/
CXXFLAGS ?= -O2
GRAPHS := ../../algorithms-and-data-structures/graphs
SHORTEST_PATHS := $(GRAPHS)/shortest-paths/src
FLOW := $(GRAPHS)/flow-and-colouring/src
HEAP := ../../algorithms-and-data-structures/data-structures/heap
SHARED := $(addprefix $(SHORTEST_PATHS)/,graph.cpp graph_file.cpp path.cpp console.cpp random_graph.cpp)
HEADERS := $(wildcard $(SHORTEST_PATHS)/*.h $(FLOW)/*.h) $(HEAP)/heap.h

all: build/shortest_paths build/flow_and_colouring

build/shortest_paths: $(wildcard $(SHORTEST_PATHS)/*.cpp) $(HEAP)/heap.c $(HEADERS)
	@mkdir -p build
	$(CC) -std=c11 -O2 -c -o build/heap.o $(HEAP)/heap.c
	$(CXX) -std=c++17 $(CXXFLAGS) -o $@ $(filter %.cpp,$^) build/heap.o

build/flow_and_colouring: $(wildcard $(FLOW)/*.cpp) $(SHARED) $(HEADERS)
	@mkdir -p build
	$(CXX) -std=c++17 $(CXXFLAGS) -I$(FLOW) -I$(SHORTEST_PATHS) -o $@ $(filter %.cpp,$^)

test: all
	python3 -m unittest discover -s tests
	sh tests/run_sessions.sh
	sh demo.sh > /dev/null && echo "demo: every step prints what it should."

record: all
	sh tests/run_sessions.sh --record

clean:
	rm -rf build

.PHONY: all test record clean
