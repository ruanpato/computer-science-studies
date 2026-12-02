# Builds the simulator into build/ and runs its tests.
#   make          build the program and the one that measures the index
#   make test     build the tests too, with AddressSanitizer and UBSan, and run everything
#   make costs    measure the index for tables of up to 100,000 rows
#   make clean    remove build/
CFLAGS ?= -O2
WARNINGS := -std=c11 -D_XOPEN_SOURCE=700 -D_FILE_OFFSET_BITS=64 -Wall -Wextra -Wpedantic -Werror
CHECKED := $(WARNINGS) -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all

ENGINE := $(filter-out src/output.c,$(wildcard src/*.c))
HEADERS := $(wildcard src/*.h tests/*.h)

# The reference of the test of the tree: the B-tree of the data structures area, and the queue that it uses.
STRUCTURES := ../../algorithms-and-data-structures/data-structures
B_TREE := $(STRUCTURES)/b-tree/b_tree.c $(STRUCTURES)/queue-and-deque/queue.c \
          $(STRUCTURES)/queue-and-deque/circular_array.c

PROGRAMS := build/dbms build/index_costs
TESTS := $(patsubst tests/%.c,build/checked/%,$(wildcard tests/*_test.c))

all: $(PROGRAMS)

build/dbms: dbms.c src/output.c $(ENGINE) $(HEADERS)
	@mkdir -p build
	$(CC) $(WARNINGS) $(CFLAGS) -o $@ $(filter %.c,$^)

build/index_costs: index_costs.c $(ENGINE) $(HEADERS)
	@mkdir -p build
	$(CC) $(WARNINGS) $(CFLAGS) -o $@ $(filter %.c,$^)

build/checked/dbms: dbms.c src/output.c $(ENGINE) $(HEADERS)
	@mkdir -p build/checked
	$(CC) $(CHECKED) -o $@ $(filter %.c,$^)

build/checked/tree_test: $(B_TREE)
$(TESTS): build/checked/%: tests/%.c $(ENGINE) $(HEADERS)
	@mkdir -p build/checked
	$(CC) $(CHECKED) -o $@ $(filter %.c,$^)

test: all build/checked/dbms $(TESTS)
	@sh tests/run-tests.sh

costs: build/index_costs
	build/index_costs

clean:
	rm -rf build

.PHONY: all test costs clean
