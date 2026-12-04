# Builds the C++ solutions of the lessons and lists into build/ and runs the tests. A warning stops the build,
# except for the files listed in tests/known-warnings.txt.
#   make          build every solution that compiles
#   make test     build them, run each case in tests/ and compare (run-tests.sh), then compare the solutions
#                 with brute force on random inputs (tests/stress.py)
#   make clean    remove build/
CXXFLAGS ?= -std=c++17 -Wall -Wextra -Wpedantic
KNOWN_WARNINGS := $(shell cat tests/known-warnings.txt 2>/dev/null)
werror = $(if $(filter $(1),$(KNOWN_WARNINGS)),,-Werror)

# Files that do not compile: unfinished stubs without a main or with a syntax error, and a draft.
BROKEN := lesson-09/uva_109.cpp list-07/uva_10147.cpp list-07/uva_10369.cpp list-07/uva_10600.cpp \
          list-07/uva_1174.cpp list-08/uri_1148.cpp list-08/uri_1423.cpp list-08/uri_1655.cpp \
          list-08/uri_1972.cpp list-09/uri_1362.cpp list-09/uri_1447.cpp list-09/uri_1490.cpp \
          list-09/uri_2914.cpp list-09/uva_11380.cpp list-12/uri_1406.cpp list-12/uri_1859.cpp

SOURCES := $(filter-out $(BROKEN),$(wildcard lesson-*/*.cpp list-*/*.cpp))
PROGRAMS := $(patsubst %.cpp,build/%,$(SOURCES))

all: $(PROGRAMS)

build/%: %.cpp
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) $(call werror,$<) -o $@ $<

test: all
	sh run-tests.sh
	python3 tests/stress.py

clean:
	rm -rf build

.PHONY: all test clean
