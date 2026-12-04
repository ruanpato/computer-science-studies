# Builds the tsp command of travelling-salesman in build/, from its sources and with its options.
SOURCES := $(wildcard ../../travelling-salesman/src/*.cpp)
HEADERS := $(wildcard ../../travelling-salesman/src/*.hpp)
OBJECTS := $(SOURCES:../../travelling-salesman/src/%.cpp=build/%.o)
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra -Wpedantic -Werror

build/tsp: $(OBJECTS)
	$(CXX) $(CXXFLAGS) -pthread -o $@ $^

build/%.o: ../../travelling-salesman/src/%.cpp $(HEADERS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) -pthread -c -o $@ $<

.DELETE_ON_ERROR:
