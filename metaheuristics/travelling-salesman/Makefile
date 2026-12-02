# Builds tsp into build/, and the tests into build/checked/ with AddressSanitizer and UndefinedBehaviorSanitizer.
#   make          build the program
#   make test     check the format, build the tests and run them, and play the demonstration
#   make clean    remove build/
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra -Wpedantic -Werror
CHECKS := -g -fsanitize=address,undefined -fno-sanitize-recover=all

LIBRARY := $(filter-out src/main.cpp,$(wildcard src/*.cpp))
OBJECTS := $(LIBRARY:src/%.cpp=build/%.o)
TESTS := $(wildcard tests/*.cpp)
CHECKED := $(LIBRARY:src/%.cpp=build/checked/%.o) $(TESTS:tests/%.cpp=build/checked/tests-%.o)

# The instances of TSPLIB go to build/tsplib/ when tools/fetch_dataset.py has fetched them.
TSPLIB := $(wildcard ../../data/tsplib-symmetric/ALL_tsp.tar.gz)
TSPLIB_SHA256 := 0b0b9a2958ea0ac7c854bf2589b37b76b38b27bca04815d86489e4d76fa3ac61

all: build/tsp $(TSPLIB:%=build/tsplib/unpacked)

build/tsplib/unpacked: $(TSPLIB)
	@echo "$(TSPLIB_SHA256)  $<" | sha256sum -c - > /dev/null
	@rm -rf build/tsplib && mkdir -p build/tsplib
	tar -xzmf $< -C build/tsplib
	gzip -d build/tsplib/*.gz
	@touch $@

build/tsp: $(OBJECTS) build/main.o
	$(CXX) $(CXXFLAGS) -pthread -o $@ $^

build/%.o: src/%.cpp
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) -pthread -MMD -MP -c -o $@ $<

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

test: format all build/checked/tests
	build/checked/tests
	@build/tsp demo > build/demo.txt || { cat build/demo.txt; exit 1; }
	@tail -n 1 build/demo.txt

clean:
	rm -rf build

-include $(OBJECTS:.o=.d) build/main.d $(CHECKED:.o=.d)

.PHONY: all format test clean
.DELETE_ON_ERROR:
