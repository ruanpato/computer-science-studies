# Builds the tests into build/checked/ with AddressSanitizer and UndefinedBehaviorSanitizer.
#   make          build the tests
#   make test     check the format, build the tests and run them
#   make clean    remove build/
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra -Wpedantic -Werror
CHECKS := -g -fsanitize=address,undefined -fno-sanitize-recover=all

LIBRARY := $(filter-out src/main.cpp,$(wildcard src/*.cpp))
TESTS := $(wildcard tests/*.cpp)
CHECKED := $(LIBRARY:src/%.cpp=build/checked/%.o) $(TESTS:tests/%.cpp=build/checked/tests-%.o)

all: build/checked/tests

build/checked/tests: $(CHECKED)
	$(CXX) $(CXXFLAGS) $(CHECKS) -pthread -o $@ $^

build/checked/%.o: src/%.cpp
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) $(CHECKS) -pthread -MMD -MP -c -o $@ $<

build/checked/tests-%.o: tests/%.cpp
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) $(CHECKS) -Isrc -pthread -MMD -MP -c -o $@ $<

format:
	clang-format --dry-run --Werror src/*.cpp src/*.hpp tests/*.cpp tests/*.hpp

test: format build/checked/tests
	build/checked/tests

clean:
	rm -rf build

-include $(CHECKED:.o=.d)

.PHONY: all format test clean
.DELETE_ON_ERROR:
