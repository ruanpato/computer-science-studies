# Builds the C++ solutions of the lessons and lists into build/ and runs the tests.
#   make          build every solution that compiles
#   make test     build them, then run each case in tests/ and compare (run-tests.sh)
#   make clean    remove build/
CXXFLAGS ?= -std=gnu++17 -Wall -Wextra

# Files that do not compile: unfinished stubs without a main or with a syntax error, and two drafts.
BROKEN := lesson-01/uri1633.cpp lesson-09/uva109.cpp $(wildcard list-07/*.cpp) \
          list-08/1148uri.cpp list-08/1423uri.cpp list-08/1655uri.cpp list-08/1972uri.cpp \
          $(wildcard list-09/*.cpp) list-12/1406uri.cpp list-12/1859uri.cpp

SOURCES := $(filter-out $(BROKEN),$(wildcard lesson-*/*.cpp list-*/*.cpp))
PROGRAMS := $(patsubst %.cpp,build/%,$(SOURCES))

all: $(PROGRAMS)

build/%: %.cpp
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) -o $@ $<

test: all
	sh run-tests.sh

clean:
	rm -rf build

.PHONY: all test clean
