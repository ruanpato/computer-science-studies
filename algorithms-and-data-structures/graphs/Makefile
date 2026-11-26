# Builds the graph programs into build/, with warnings on.
#   make          build both
#   make test     build both, then run each on its inputs in tests/ and compare (run-tests.sh)
#   make clean    remove build/
CXXFLAGS ?= -std=c++17 -Wall -Wextra -Wpedantic

PROGRAMS := build/graph-search/graph_search build/minimum-spanning-tree/minimum_spanning_tree

all: $(PROGRAMS)

build/%: %.cpp
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) -o $@ $<

test: all
	sh run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
