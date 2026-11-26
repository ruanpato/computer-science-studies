# Builds the graph programs into build/, with warnings on.
#   make          build both
#   make clean    remove build/
CXXFLAGS ?= -std=c++17 -Wall -Wextra

PROGRAMS := build/graph-search/main build/minimum-spanning-tree/minimun_spanning_tree

all: $(PROGRAMS)

build/%: %.cpp
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) -o $@ $<

clean:
	rm -rf build

.PHONY: all clean
