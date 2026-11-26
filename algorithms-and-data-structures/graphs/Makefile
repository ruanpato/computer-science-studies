# Builds the graph programs into build/ and runs the tests. A warning stops the build, except for the files
# listed in tests/known-warnings.txt.
#   make          build both
#   make test     build both, then run each on its inputs in tests/ and compare (run-tests.sh)
#   make clean    remove build/
CXXFLAGS ?= -std=c++17 -Wall -Wextra -Wpedantic
KNOWN_WARNINGS := $(shell cat tests/known-warnings.txt 2>/dev/null)
werror = $(if $(filter $(1),$(KNOWN_WARNINGS)),,-Werror)

PROGRAMS := build/graph-search/graph_search build/minimum-spanning-tree/minimum_spanning_tree

all: $(PROGRAMS)

build/%: %.cpp
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) $(call werror,$<) -o $@ $<

test: all
	sh run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
